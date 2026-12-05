## Detection of introduced errors

| Case | Evaluator | Variant | Introduced error | Score (full → variant) | Runs with a lowered requirement | … of the expected category |
|---|---|---|---|---|---|---|
| feature_deployment | nvidia | minus_step | step "Merge branch, deploy to production, remove branch, notify client" | 74 → 55 | 2/2 | 2/2 |
| feature_deployment | nvidia | minus_role | role "Developer" of "Merge branch, deploy to production, remove branch, notify client" | 74 → 78 | 2/2 | 2/2 |
| feature_deployment | nvidia | swap_order | "Client tests feature" now before "Push to staging and notify client" | 74 → 86 | 0/2 | 0/2 |
| apricot_pies | nvidia | minus_step | step "Let dough rise" | 74.5 → 71.5 | 2/2 | 2/2 |
| apricot_pies | nvidia | swap_order | "Let dough rise" now before "Add butter and knead dough" | 74.5 → 77.5 | 1/2 | 0/2 |
| trench_digging | nvidia | minus_step | step "Check digging" | 70.5 → 50 | 2/2 | 2/2 |
| trench_digging | nvidia | minus_role | role "Worker" of "Check digging" | 70.5 → 66 | 1/2 | 0/2 |
| trench_digging | nvidia | swap_order | "Check digging" now before "Dig trench" | 70.5 → 61.5 | 2/2 | 2/2 |
| egg_frying | nvidia | minus_step | step "Add plenty of oil" | 97 → 87 | 2/2 | 0/2 |
| egg_frying | nvidia | minus_branch | branch "No" of "Is pan cast iron?" | 97 → 92 | 2/2 | 2/2 |
| egg_frying | nvidia | swap_order | "Season with salt and pepper and cover with lid" now before "Crack egg into pan" | 97 → 97 | 0/2 | 0/2 |
| shuffled_order | nvidia | minus_step | step "Print shipping label" | 91 → 86 | 2/2 | 2/2 |
| shuffled_order | nvidia | minus_role | role "Warehouse clerk" of "Print shipping label" | 91 → 86 | 2/2 | 0/2 |
| shuffled_order | nvidia | swap_order | "Give package to courier" now before "Print shipping label" | 91 → 91 | 0/2 | 0/2 |
| aac_production | nvidia | minus_step | step "Cut cake" | 48 → 42.5 | 2/2 | 2/2 |
| aac_production | nvidia | minus_branch | branch "No" of "Separation needed?" | 48 → 45 | 2/2 | 2/2 |
| aac_production | nvidia | swap_order | "Rising and pre‑curing" now before "Dose and mix raw materials" | 48 → 50.5 | 2/2 | 2/2 |

## Correction with the Copilot

| Case | Evaluator | Variant | Score full / introduced / corrected | Met requirements % introduced → corrected |
|---|---|---|---|---|
| feature_deployment | nvidia | minus_step | 74 / 55 / 91.5 | 56.6 → 90.0 |
| feature_deployment | nvidia | minus_role | 74 / 78 / 98 | 70.0 → 96.7 |
| feature_deployment | nvidia | swap_order | 74 / 86 / 100 | 80.0 → 100.0 |
| apricot_pies | nvidia | minus_step | 74.5 / 71.5 / 86.5 | 63.2 → 84.2 |
| apricot_pies | nvidia | swap_order | 74.5 / 77.5 / 94 | 65.8 → 94.7 |
| trench_digging | nvidia | minus_step | 70.5 / 50 / 95 | 50.0 → 91.7 |
| trench_digging | nvidia | minus_role | 70.5 / 66 / 100 | 62.5 → 100.0 |
| trench_digging | nvidia | swap_order | 70.5 / 61.5 / 93 | 54.1 → 87.5 |
| egg_frying | nvidia | minus_step | 97 / 87 / 100 | 83.3 → 100.0 |
| egg_frying | nvidia | minus_branch | 97 / 92 / 100 | 83.3 → 100.0 |
| egg_frying | nvidia | swap_order | 97 / 97 / 100 | 91.7 → 100.0 |
| shuffled_order | nvidia | minus_step | 91 / 86 / 100 | 83.3 → 100.0 |
| shuffled_order | nvidia | minus_role | 91 / 86 / 100 | 83.3 → 100.0 |
| shuffled_order | nvidia | swap_order | 91 / 91 / 88.5 | 91.7 → 87.5 |
| aac_production | nvidia | minus_step | 48 / 42.5 / 95 | 37.5 → 90.0 |
| aac_production | nvidia | minus_branch | 48 / 45 / 98 | 37.5 → 95.0 |
| aac_production | nvidia | swap_order | 48 / 50.5 / 95 | 45.0 → 90.0 |
