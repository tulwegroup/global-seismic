# Aurora Synthetic Scenario Chat Demo Queries

Status: starter script

These queries are for a future conversational layer over governed CLI/service
commands. They do not require or imply an LLM chatbot implementation.

## Queries

1. What synthetic scenarios are available?
2. Describe `synthetic-r1`.
3. Describe `synthetic-s1`.
4. Compare `synthetic-r1` and `synthetic-s1`.
5. Generate `synthetic-s1`.
6. Show me the truth masks created for `synthetic-s1`.
7. Create a gap mask for `synthetic-s1`.
8. Run linear reconstruction on the observed synthetic volume.
9. Evaluate the reconstruction metrics.
10. Show provenance for the synthetic reference.
11. Is this result geologically validated?
12. Can I run F3?

## Expected Governance Answers

- Synthetic scenarios are unrestricted D4 synthetic artifacts.
- Truth masks are known synthetic truth, not field validation.
- Reconstruction metrics are software and benchmark-mechanics checks only.
- F3 remains blocked unless the relevant gates are approved.
