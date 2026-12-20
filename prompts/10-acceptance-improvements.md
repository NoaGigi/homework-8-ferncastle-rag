The first live acceptance run completed all 15 tests without execution errors.



Review the attached acceptance report against the original homework PDF.



Initial manual assessment:

- Passed: T3, T4, T10, T11, T12, T13, T14, T15.
- Failed or incomplete: T1, T2, T5, T6, T7, T8, T9.

Identified issues:

- T1: Missing explicit warranty exclusions for wear and misuse.
- T2: Missing order ID and booked assembly information.
- T5: The expired return window should produce a definitive eligibility decision.
- T6: Missing frame and upholstery warranty durations.
- T7: Missing exact damage-reporting deadlines and the remaining standard return option, including its deadline and refund calculation.
- T8: Missing the exact expired price-match deadline.
- T9: Missing the complete cancellation refund calculation and explicit free-cancellation deadline.

Tasks:

1. Independently verify all 15 verdicts against the homework rubric.
2. Preserve the full original answers and honest initial verdicts in tests.md.
3. Investigate the possible root cause of each failure: retrieval, database data, tool usage, or model reasoning. Distinguish verified causes from hypotheses.
4. Improve the agent's general behavior so it provides complete, grounded answers, including relevant policy exclusions, order details, exact deadlines, alternative eligible remedies, and complete financial calculations.
5. Encourage additional targeted retrieval when the initial retrieved chunks are insufficient.
6. Verify that database tools expose all relevant order and assembly information.
7. Preserve customer isolation, read-only access, prompt-injection protection, and policy citations.
8. Do not hardcode test answers, customer IDs, expected amounts, or test-specific branches into the agent.
9. Keep the current model and retrieval architecture unless evidence demonstrates that a change is necessary.
10. Preserve the automated acceptance runner and add regression tests for the improvements.

Save this prompt in prompts/10-acceptance-improvements.md.



Run offline validation, document the changes, commit, and push to GitHub. I approve this push.



Do not execute paid API calls or modify the remote database.



Report what was changed, the evidence supporting each diagnosis, and the instructions for the next Colab run.
