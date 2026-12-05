"""Detection and correction experiment for "Match with description" (IQ3-H4).

For every case in cases.json the script takes the cached generated diagram (results/diagrams/, see
evaluation_stability.py) and builds variants with one known, introduced error:
  minus_step    a task in the middle of the flow is removed and its neighbours are connected,
  minus_role    the role of a task is removed,
  wrong_role    a task gets the role of another participant of the diagram,
  minus_branch  one outgoing edge of a decision is removed (only an edge whose target stays reachable),
  swap_order    two consecutive tasks swap places.
Each variant is evaluated REPEATS times. Then the missing and partly met requirements of the first evaluation are sent
to /edit-model as one correction instruction (built like buildFixPrompt in StatsReport.jsx), and the corrected diagram
is evaluated REPEATS times again.

Outputs in results/detection/: runs.jsonl (all responses), summary.md (detection and correction tables).
The backend must be running. Example: python experiments/error_detection.py --evaluators nvidia --repeats 2
"""
import argparse
import copy
import json
import statistics
import sys
import time
from collections import defaultdict
from pathlib import Path

from evaluation_stability import CONTROL_TYPES, flow_order, load_diagram, post, remove_middle_step

HERE = Path(__file__).resolve().parent
EXPECTED_CATEGORY = {"minus_step": "step", "minus_role": "actor", "wrong_role": "actor", "minus_branch": "decision",
                     "swap_order": "order"}
FIX_ACTIONS = {"missing": "Add (missing from the diagram)", "partial": "Complete (only partly in the diagram)"}
STATUS_VALUE = {"met": 1.0, "partial": 0.5, "missing": 0.0}


def degrees(model: dict) -> tuple:
    ins, outs = defaultdict(int), defaultdict(int)
    for e in model["edges"]:
        outs[e["source"]] += 1
        ins[e["target"]] += 1
    return ins, outs


def plain_tasks(model: dict) -> list:
    """Tasks in flow order that are neither control nodes nor decisions."""
    types = {n["id"]: n.get("type") for n in model["nodes"]}
    _, outs = degrees(model)
    return [i for i in flow_order(model) if types.get(i) not in CONTROL_TYPES and types.get(i) != "gateway"
            and outs[i] == 1]


def node(model: dict, node_id: str) -> dict:
    return next(n for n in model["nodes"] if n["id"] == node_id)


def remove_role(model: dict) -> tuple:
    tasks = [i for i in plain_tasks(model) if node(model, i).get("actor")]
    if not tasks:
        return None, None
    victim = tasks[len(tasks) // 2]
    variant = copy.deepcopy(model)
    target = node(variant, victim)
    target["actor"] = None
    return variant, f"role \"{node(model, victim)['actor']}\" of \"{target['label']}\""


def wrong_role(model: dict) -> tuple:
    """Gives a task the role of another participant that already exists in the diagram."""
    tasks = [i for i in plain_tasks(model) if node(model, i).get("actor")]
    if not tasks:
        return None, None
    victim = tasks[len(tasks) // 2]
    own = node(model, victim)["actor"]
    others = sorted({str(n.get("actor")).strip() for n in model["nodes"] if n.get("actor")} - {str(own).strip()})
    if not others:
        return None, None
    variant = copy.deepcopy(model)
    target = node(variant, victim)
    target["actor"] = others[0]
    return variant, f"role \"{own}\" of \"{target['label']}\" replaced by \"{others[0]}\""


def reachable(model: dict, start_ids: list) -> set:
    outgoing = defaultdict(list)
    for e in model["edges"]:
        outgoing[e["source"]].append(e["target"])
    seen, stack = set(), list(start_ids)
    while stack:
        current = stack.pop()
        if current not in seen:
            seen.add(current)
            stack.extend(outgoing[current])
    return seen


def remove_branch(model: dict) -> tuple:
    """Removes one branch of a decision, but only if every node stays reachable, so that no step is lost with it."""
    _, outs = degrees(model)
    types = {n["id"]: n.get("type") for n in model["nodes"]}
    targets = {e["target"] for e in model["edges"]}
    starts = [n["id"] for n in model["nodes"] if n["id"] not in targets]
    all_reachable = reachable(model, starts)
    for decision in flow_order(model):
        if types.get(decision) in CONTROL_TYPES or outs[decision] < 2:
            continue
        for edge in [e for e in model["edges"] if e["source"] == decision]:
            variant = copy.deepcopy(model)
            variant["edges"] = [e for e in variant["edges"] if e["id"] != edge["id"]]
            if reachable(variant, starts) >= all_reachable:
                branch = edge.get("label") or node(model, edge["target"])["label"]
                return variant, f"branch \"{branch}\" of \"{node(model, decision)['label']}\""
    return None, None


def swap_order(model: dict) -> tuple:
    """Swaps the content of two consecutive plain tasks (A -> B becomes B -> A)."""
    ins, _ = degrees(model)
    tasks = plain_tasks(model)
    following = {e["source"]: e["target"] for e in model["edges"]}
    pairs = [(a, following[a]) for a in tasks if following.get(a) in tasks and ins[following[a]] == 1]
    if not pairs:
        return None, None
    a_id, b_id = pairs[len(pairs) // 2]
    variant = copy.deepcopy(model)
    a, b = node(variant, a_id), node(variant, b_id)
    for key in ("label", "actor", "duration_minutes", "cost_euros"):
        a[key], b[key] = b.get(key), a.get(key)
    return variant, f"\"{a['label']}\" now before \"{b['label']}\""


def build_fix_prompt(requirements: list) -> str:
    """Same text as buildFixPrompt in frontend/src/StatsReport.jsx, for the missing and partly met requirements."""
    lines = ["Revise the diagram so it matches the original process description better.", "",
             "Address these requirements from the description:"]
    for i, r in enumerate(requirements, 1):
        note = f" (evaluator note: {r['evidence']})" if r.get("evidence") else ""
        lines.append(f"{i}. {FIX_ACTIONS[r['status']]}: {r['text']}{note}")
    lines += ["", "Keep the rest of the diagram unchanged."]
    return "\n".join(lines)


def met_share(result: dict) -> float:
    reqs = [r for r in result.get("requirements", []) if not r.get("ignored")]
    return round(100 * sum(r["status"] == "met" for r in reqs) / len(reqs), 1) if reqs else 0.0


def worsened(reference: dict, result: dict) -> list:
    """Requirements whose status is lower than in the reference evaluation of the correct diagram."""
    before = {r["id"]: r["status"] for r in reference.get("requirements", [])}
    return [r for r in result.get("requirements", [])
            if r["id"] in before and STATUS_VALUE[r["status"]] < STATUS_VALUE[before[r["id"]]]]


def mean(values: list):
    return round(statistics.mean(values), 1) if values else ""


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--api", default="http://127.0.0.1:8000")
    parser.add_argument("--cases", default=str(HERE / "cases.json"))
    parser.add_argument("--only", default="", help="comma-separated case ids (default: all)")
    parser.add_argument("--evaluators", default="nvidia", help="comma-separated: nvidia, gemini")
    parser.add_argument("--repeats", type=int, default=2)
    parser.add_argument("--delay", type=float, default=2.0)
    parser.add_argument("--min-nodes", type=int, default=4)
    parser.add_argument("--max-nodes", type=int, default=14)
    parser.add_argument("--no-correction", action="store_true")
    parser.add_argument("--out", default="results/detection")
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    cases = json.loads(Path(args.cases).read_text(encoding="utf-8"))
    if args.only:
        wanted = set(args.only.split(","))
        cases = [c for c in cases if c["id"] in wanted]
    evaluators = [e.strip() for e in args.evaluators.split(",") if e.strip()]
    out = HERE / args.out
    out.mkdir(parents=True, exist_ok=True)
    builders = {"minus_step": lambda m: remove_middle_step(m), "minus_role": remove_role, "wrong_role": wrong_role,
                "minus_branch": remove_branch, "swap_order": swap_order}

    def evaluate(description: str, model: dict, evaluator: str) -> dict:
        time.sleep(args.delay)
        return post(args.api, "/evaluate-model", {"description": description, "model": model,
                                                  "evaluator": evaluator, "fixed_requirements": True}, timeout=900)

    rows = []
    with open(out / "runs.jsonl", "w", encoding="utf-8") as log:
        def record(row: dict, result: dict = None):
            log.write(json.dumps({**row, "response": result}, ensure_ascii=False) + "\n")
            log.flush()
            rows.append(row)

        for case in cases:
            full = load_diagram(args.api, case, args.min_nodes, args.max_nodes, False)
            description = case["description"]
            variants = {"full": (full, "")}
            for name, build in builders.items():
                model, change = build(full)
                if model:
                    variants[name] = (model, change if name != "minus_step" else f"step \"{change}\"")
                else:
                    print(f"[{case['id']}] {name}: not applicable to this diagram")
            for evaluator in evaluators:
                reference = None
                for name, (model, change) in variants.items():
                    first = None
                    for run in range(1, args.repeats + 1):
                        row = {"case": case["id"], "evaluator": evaluator, "variant": name, "stage": "introduced",
                               "run": run, "change": change}
                        try:
                            result = evaluate(description, model, evaluator)
                        except Exception as exc:
                            record({**row, "error": str(exc)[:300]})
                            print(f"[{case['id']}] {name} {evaluator} run {run}: ERROR {str(exc)[:120]}")
                            continue
                        first = first or result
                        if name == "full":
                            reference = reference or result
                        lowered = worsened(reference, result) if reference and name != "full" else []
                        row.update({"score": result["accuracy_percent"], "met_share": met_share(result),
                                    "worsened": len(lowered),
                                    "worsened_categories": sorted({r["category"] for r in lowered}),
                                    "expected_hit": EXPECTED_CATEGORY.get(name) in {r["category"] for r in lowered}})
                        record(row, result)
                        print(f"[{case['id']}] {name:12} {evaluator} run {run}: score {row['score']:3}  "
                              f"worsened {row['worsened']} {row['worsened_categories']}")
                    if name == "full" or args.no_correction or not first:
                        continue
                    to_fix = [r for r in first.get("requirements", [])
                              if r["status"] in FIX_ACTIONS and not r.get("ignored")]
                    if not to_fix:
                        continue
                    try:
                        corrected = post(args.api, "/edit-model", {"instruction": build_fix_prompt(to_fix),
                                                                   "current_model": model}, timeout=600)
                    except Exception as exc:
                        print(f"[{case['id']}] {name} correction: ERROR {str(exc)[:120]}")
                        continue
                    if any("AI error" in str(n.get("label", "")) for n in corrected.get("nodes", [])):
                        print(f"[{case['id']}] {name} correction: placeholder diagram returned")
                        continue
                    for run in range(1, args.repeats + 1):
                        row = {"case": case["id"], "evaluator": evaluator, "variant": name, "stage": "corrected",
                               "run": run, "change": change, "fixed_requirements": len(to_fix)}
                        try:
                            result = evaluate(description, corrected, evaluator)
                        except Exception as exc:
                            record({**row, "error": str(exc)[:300]})
                            continue
                        row.update({"score": result["accuracy_percent"], "met_share": met_share(result)})
                        record(row, {**result, "corrected_model": corrected})
                        print(f"[{case['id']}] {name:12} {evaluator} corrected run {run}: score {row['score']:3}")

    groups = defaultdict(list)
    for r in rows:
        if "score" in r:
            groups[(r["case"], r["evaluator"], r["variant"], r["stage"])].append(r)

    def score(case_id, evaluator, variant, stage="introduced", key="score"):
        return mean([r[key] for r in groups.get((case_id, evaluator, variant, stage), [])])

    lines = ["## Detection of introduced errors", "",
             "| Case | Evaluator | Variant | Introduced error | Score (full → variant) | Runs with a lowered requirement | "
             "… of the expected category |",
             "|---|---|---|---|---|---|---|"]
    fix = ["", "## Correction with the Copilot", "",
           "| Case | Evaluator | Variant | Score full / introduced / corrected | Met requirements % introduced → corrected |",
           "|---|---|---|---|---|"]
    seen = set()
    for (case_id, evaluator, variant, stage), items in groups.items():
        if variant == "full" or (case_id, evaluator, variant) in seen:
            continue
        seen.add((case_id, evaluator, variant))
        introduced = groups.get((case_id, evaluator, variant, "introduced"), [])
        hits = sum(r.get("expected_hit", False) for r in introduced)
        detected = sum(r.get("worsened", 0) > 0 for r in introduced)
        lines.append(f"| {case_id} | {evaluator} | {variant} | {introduced[0]['change'] if introduced else ''} | "
                     f"{score(case_id, evaluator, 'full')} → {score(case_id, evaluator, variant)} | "
                     f"{detected}/{len(introduced)} | {hits}/{len(introduced)} |")
        if (case_id, evaluator, variant, "corrected") in groups:
            fix.append(f"| {case_id} | {evaluator} | {variant} | {score(case_id, evaluator, 'full')} / "
                       f"{score(case_id, evaluator, variant)} / {score(case_id, evaluator, variant, 'corrected')} | "
                       f"{score(case_id, evaluator, variant, key='met_share')} → "
                       f"{score(case_id, evaluator, variant, 'corrected', 'met_share')} |")
    text = "\n".join(lines + fix) + "\n"
    (out / "summary.md").write_text(text, encoding="utf-8")
    print("\n" + text + f"\nResults written to {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
