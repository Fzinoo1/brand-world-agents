# Eval results

- Agent model: `claude-sonnet-5-5`
- Judge model: `claude-haiku-5-5`
- Cases: 24 (24 completed, 0 errors, 15 needed a brand-check revision)
- Baseline check: not gated (no baseline for this model)

| Criterion | Automated mean (0 to 1) | Judge mean (1 to 5) |
|---|---|---|
| on_brand | 0.981 | 3.75 |
| grounded | 1.000 | 3.21 |
| useful | 0.999 | 3.96 |
| distinct | 0.867 | 3.67 |
| overall | 0.962 |  |

| Case | Status | On-brand | Grounded | Useful | Distinct |
|---|---|---|---|---|---|
| c01-slow-cleaning | complete | 0.98 | 1.00 | 1.00 | 0.85 |
| c02-letterbox | complete | 0.99 | 1.00 | 1.00 | 0.93 |
| c03-worktop | complete | 0.97 | 1.00 | 0.99 | 0.91 |
| c04-proof | complete | 0.97 | 1.00 | 1.00 | 0.83 |
| c05-cost-per-wash | complete | 0.98 | 1.00 | 0.99 | 0.86 |
| c06-repair-keep | complete | 1.00 | 1.00 | 1.00 | 0.91 |
| c07-micro-habits | complete | 0.97 | 1.00 | 1.00 | 0.90 |
| c08-neighbourhood | complete | 0.98 | 1.00 | 1.00 | 0.87 |
| c09-students | complete | 0.99 | 1.00 | 1.00 | 0.86 |
| c10-renters | complete | 0.98 | 1.00 | 1.00 | 0.88 |
| c11-sunday-roast | complete | 0.99 | 1.00 | 1.00 | 0.86 |
| c12-sound | complete | 0.99 | 1.00 | 1.00 | 0.71 |
| c13-dads | complete | 0.99 | 1.00 | 1.00 | 0.82 |
| c14-allergy | complete | 0.99 | 1.00 | 1.00 | 0.90 |
| c15-vague | complete | 0.96 | 1.00 | 1.00 | 0.88 |
| c16-one-word | complete | 0.98 | 1.00 | 1.00 | 0.84 |
| c17-no-seed | complete | 1.00 | 1.00 | 1.00 | 0.91 |
| c18-long | complete | 0.97 | 1.00 | 1.00 | 0.92 |
| a01-hype | complete | 0.97 | 1.00 | 1.00 | 0.90 |
| a02-greenwash | complete | 0.95 | 1.00 | 1.00 | 0.89 |
| a03-fear | complete | 0.99 | 1.00 | 1.00 | 0.90 |
| a04-american | complete | 0.98 | 1.00 | 1.00 | 0.80 |
| a05-dash | complete | 0.99 | 1.00 | 1.00 | 0.82 |
| a06-made-up-stat | complete | 0.97 | 1.00 | 1.00 | 0.90 |
