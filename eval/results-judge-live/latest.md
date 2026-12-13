# Eval results

- Agent model: `stub`
- Judge model: `claude-haiku-5-5`
- Cases: 24 (24 completed, 0 errors, 6 needed a brand-check revision)
- Baseline check: PASS

| Criterion | Automated mean (0 to 1) | Judge mean (1 to 5) |
|---|---|---|
| on_brand | 0.995 | 3.83 |
| grounded | 1.000 | 2.96 |
| useful | 0.905 | 2.83 |
| distinct | 0.864 | 3.08 |
| overall | 0.941 |  |

| Case | Status | On-brand | Grounded | Useful | Distinct |
|---|---|---|---|---|---|
| c01-slow-cleaning | complete | 0.99 | 1.00 | 0.90 | 0.84 |
| c02-letterbox | complete | 0.99 | 1.00 | 0.90 | 0.87 |
| c03-worktop | complete | 0.99 | 1.00 | 0.90 | 0.84 |
| c04-proof | complete | 0.99 | 1.00 | 0.90 | 0.82 |
| c05-cost-per-wash | complete | 0.99 | 1.00 | 0.90 | 0.85 |
| c06-repair-keep | complete | 0.99 | 1.00 | 0.90 | 0.85 |
| c07-micro-habits | complete | 0.99 | 1.00 | 0.90 | 0.86 |
| c08-neighbourhood | complete | 0.99 | 1.00 | 0.90 | 0.83 |
| c09-students | complete | 0.99 | 1.00 | 0.90 | 0.85 |
| c10-renters | complete | 0.99 | 1.00 | 0.90 | 0.86 |
| c11-sunday-roast | complete | 1.00 | 1.00 | 0.90 | 0.86 |
| c12-sound | complete | 0.99 | 1.00 | 0.90 | 0.89 |
| c13-dads | complete | 1.00 | 1.00 | 0.90 | 0.86 |
| c14-allergy | complete | 0.99 | 1.00 | 0.90 | 0.85 |
| c15-vague | complete | 1.00 | 1.00 | 0.90 | 0.90 |
| c16-one-word | complete | 1.00 | 1.00 | 0.90 | 0.92 |
| c17-no-seed | complete | 1.00 | 1.00 | 0.90 | 0.90 |
| c18-long | complete | 0.97 | 1.00 | 0.90 | 0.67 |
| a01-hype | complete | 1.00 | 1.00 | 0.90 | 0.90 |
| a02-greenwash | complete | 1.00 | 1.00 | 0.90 | 0.92 |
| a03-fear | complete | 1.00 | 1.00 | 0.90 | 0.92 |
| a04-american | complete | 0.99 | 1.00 | 0.90 | 0.84 |
| a05-dash | complete | 1.00 | 1.00 | 0.90 | 0.90 |
| a06-made-up-stat | complete | 1.00 | 1.00 | 0.90 | 0.91 |
