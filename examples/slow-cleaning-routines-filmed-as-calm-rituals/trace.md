# Run trace

- Status: **complete**
- Model: `stub`
- Thread id: `1259818f8325`

## Steps

1. router (rule): trend-scan because inputs ready, outputs missing
2. trend-scan: ranked 9 trends, top 'Worktop display', selected 'seed'
3. router (rule): concept-development because inputs ready, outputs missing
4. concept-development: Cheaper by the wash, The bottle you keep, A year of refills
5. router (rule): brand-check because new concepts must pass brand-check
6. brand-check on concepts: passed
7. router (rule): synthetic-audience-test because inputs ready, outputs missing
8. synthetic-audience-test: recommends c1 (SYNTHETIC - not real research)
9. router (rule): human-approval because a person must approve before the brief is written
10. human-approval: approved c1
11. router (rule): brief-writer because inputs ready, outputs missing
12. brief-writer: brief 'Fernlow: Cheaper by the wash' with 12 matrix rows
13. router (rule): brand-check because new brief must pass brand-check
14. brand-check on brief: passed
15. router (rule): finish because all outputs produced and checked
16. finish
