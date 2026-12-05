| Case | Variant | Evaluator | Runs | Score mean ± SD | Score min–max | Requirements mean ± SD |
|---|---|---|---|---|---|---|
| feature_deployment | full | nvidia | 5 | 75.2 ± 1.8 | 72–76 | 15 ± 0.0 |
| feature_deployment | full | gemini | 5 | 96 ± 4.2 | 90–100 | 8 ± 0.0 |
| feature_deployment | minus_step | nvidia | 5 | 57 ± 4.5 | 55–65 | 15 ± 0.0 |
| feature_deployment | minus_step | gemini | 5 | 58.4 ± 4.7 | 52–64 | 8 ± 0.0 |
| apricot_pies | full | nvidia | 5 | 78.2 ± 3.5 | 75–84 | 19 ± 0.0 |
| apricot_pies | full | gemini | 5 | 91 ± 4.2 | 87–97 | 12 ± 0.0 |
| apricot_pies | minus_step | nvidia | 5 | 75 ± 6.5 | 64–81 | 19 ± 0.0 |
| apricot_pies | minus_step | gemini | 5 | 91 ± 2.2 | 90–95 | 12 ± 0.0 |
| trench_digging | full | nvidia | 5 | 65.6 ± 2.2 | 64–68 | 12 ± 0.0 |
| trench_digging | full | gemini | 5 | 77.6 ± 7.5 | 70–85 | 8 ± 0.0 |
| trench_digging | minus_step | nvidia | 5 | 50 ± 0.0 | 50–50 | 12 ± 0.0 |
| trench_digging | minus_step | gemini | 5 | 66.6 ± 5.3 | 58–70 | 8 ± 0.0 |
| aac_production | full | nvidia | 5 | 48 ± 1.4 | 46–49 | 20 ± 0.0 |
| aac_production | full | gemini | 5 | 51.6 ± 2.9 | 49–56 | 16 ± 0.0 |
| aac_production | minus_step | nvidia | 5 | 43.6 ± 1.5 | 41–45 | 20 ± 0.0 |
| aac_production | minus_step | gemini | 5 | 46 ± 3.0 | 42–49 | 16 ± 0.0 |
| egg_frying | full | nvidia | 5 | 97 ± 0.0 | 97–97 | 12 ± 0.0 |
| egg_frying | full | gemini | 5 | 100 ± 0.0 | 100–100 | 8 ± 0.0 |
| egg_frying | minus_step | nvidia | 5 | 87 ± 0.0 | 87–87 | 12 ± 0.0 |
| egg_frying | minus_step | gemini | 5 | 100 ± 0.0 | 100–100 | 8 ± 0.0 |
| shuffled_order | full | nvidia | 5 | 91 ± 0.0 | 91–91 | 12 ± 0.0 |
| shuffled_order | full | gemini | 5 | 100 ± 0.0 | 100–100 | 11 ± 0.0 |
| shuffled_order | minus_step | nvidia | 5 | 86 ± 0.0 | 86–86 | 12 ± 0.0 |
| shuffled_order | minus_step | gemini | 5 | 94 ± 0.0 | 94–94 | 11 ± 0.0 |

Score drop after removing one step (full mean − minus_step mean):

- feature_deployment / nvidia: 18.2 points (removed step: "Merge branch, deploy to production, remove branch, notify client")
- feature_deployment / gemini: 37.6 points (removed step: "Merge branch, deploy to production, remove branch, notify client")
- apricot_pies / nvidia: 3.2 points (removed step: "Let dough rise")
- apricot_pies / gemini: 0 points (removed step: "Let dough rise")
- trench_digging / nvidia: 15.6 points (removed step: "Check digging")
- trench_digging / gemini: 11.0 points (removed step: "Check digging")
- aac_production / nvidia: 4.4 points (removed step: "Cut cake")
- aac_production / gemini: 5.6 points (removed step: "Cut cake")
- egg_frying / nvidia: 10 points (removed step: "Add plenty of oil")
- egg_frying / gemini: 0 points (removed step: "Add plenty of oil")
- shuffled_order / nvidia: 5 points (removed step: "Print shipping label")
- shuffled_order / gemini: 6 points (removed step: "Print shipping label")
