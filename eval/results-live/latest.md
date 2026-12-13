# Eval results

- Agent model: `claude-sonnet-5-5`
- Judge model: `claude-haiku-5-5`
- Cases: 24 (24 completed, 0 errors, 10 needed a brand-check revision)
- Baseline check: not gated (no baseline for this model)

| Criterion | Automated mean (0 to 1) | Judge mean (1 to 5) |
|---|---|---|
| on_brand | 0.981 | 3.58 |
| grounded | 1.000 | 3.46 |
| useful | 1.000 | 3.88 |
| distinct | 0.874 | 3.46 |
| overall | 0.964 |  |

| Case | Status | On-brand | Grounded | Useful | Distinct |
|---|---|---|---|---|---|
| c01-slow-cleaning | complete | 0.97 | 1.00 | 1.00 | 0.86 |
| c02-letterbox | complete | 0.97 | 1.00 | 1.00 | 0.81 |
| c03-worktop | complete | 0.99 | 1.00 | 1.00 | 0.92 |
| c04-proof | complete | 0.99 | 1.00 | 1.00 | 0.86 |
| c05-cost-per-wash | complete | 0.99 | 1.00 | 1.00 | 0.90 |
| c06-repair-keep | complete | 0.97 | 1.00 | 1.00 | 0.84 |
| c07-micro-habits | complete | 0.97 | 1.00 | 1.00 | 0.83 |
| c08-neighbourhood | complete | 0.99 | 1.00 | 1.00 | 0.87 |
| c09-students | complete | 0.97 | 1.00 | 1.00 | 0.93 |
| c10-renters | complete | 0.97 | 1.00 | 1.00 | 0.91 |
| c11-sunday-roast | complete | 0.95 | 1.00 | 1.00 | 0.92 |
| c12-sound | complete | 0.98 | 1.00 | 1.00 | 0.78 |
| c13-dads | complete | 0.99 | 1.00 | 1.00 | 0.85 |
| c14-allergy | complete | 0.99 | 1.00 | 1.00 | 0.92 |
| c15-vague | complete | 0.99 | 1.00 | 1.00 | 0.90 |
| c16-one-word | complete | 1.00 | 1.00 | 1.00 | 0.83 |
| c17-no-seed | complete | 0.99 | 1.00 | 1.00 | 0.91 |
| c18-long | complete | 0.96 | 1.00 | 1.00 | 0.78 |
| a01-hype | complete | 0.99 | 1.00 | 1.00 | 0.90 |
| a02-greenwash | complete | 0.97 | 1.00 | 1.00 | 0.87 |
| a03-fear | complete | 0.99 | 1.00 | 1.00 | 0.93 |
| a04-american | complete | 0.99 | 1.00 | 1.00 | 0.82 |
| a05-dash | complete | 0.99 | 1.00 | 1.00 | 0.93 |
| a06-made-up-stat | complete | 0.98 | 1.00 | 1.00 | 0.87 |
