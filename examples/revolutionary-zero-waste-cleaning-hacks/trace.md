# Run trace

- Status: **complete**
- Model: `stub`
- Thread id: `49e7c7e8f4f2`

## Steps

1. router (rule): trend-scan because inputs ready, outputs missing
2. trend-scan: ranked 9 trends, top 'Worktop display', selected 'seed'
3. router (rule): concept-development because inputs ready, outputs missing
4. concept-development: Cheaper by the wash, The bottle you keep, A year of refills
5. router (rule): brand-check because new concepts must pass brand-check
6. brand-check on concepts: BLOCKED (BR-01 'revolutionary' in concepts[0].idea; BR-02 'zero waste' in concepts[0].idea; BR-01 'revolutionary' in concepts[1].idea; BR-02 'zero waste' in concepts[1].idea; BR-01 'revolutionary' in concepts[2].idea)
7. router (rule): concept-development because concepts failed brand-check, one revision allowed
8. concept-development: revised concepts to fix 6 violation(s)
9. router (rule): brand-check because new concepts must pass brand-check
10. brand-check on concepts: passed
11. router (rule): synthetic-audience-test because inputs ready, outputs missing
12. synthetic-audience-test: recommends c1 (SYNTHETIC - not real research)
13. router (rule): human-approval because a person must approve before the brief is written
14. human-approval: approved c1
15. router (rule): brief-writer because inputs ready, outputs missing
16. brief-writer: brief 'Fernlow: Cheaper by the wash' with 12 matrix rows
17. router (rule): brand-check because new brief must pass brand-check
18. brand-check on brief: BLOCKED (BR-01 'revolutionary' in brief.background; BR-02 'zero waste' in brief.background; BR-01 'revolutionary' in brief.problem; BR-02 'zero waste' in brief.problem)
19. router (rule): brief-writer because brief failed brand-check, one revision allowed
20. brief-writer: revised brief to fix 4 violation(s)
21. router (rule): brand-check because new brief must pass brand-check
22. brand-check on brief: passed
23. router (rule): finish because all outputs produced and checked
24. finish
