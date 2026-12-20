I approve the recommended improvements from the round-four LangSmith diagnostic report.

Implement the following changes based on the confirmed trace evidence.

### 1. Evidence-based validation

- Distinguish blocking errors from optional improvements.
- Require explicit supporting evidence before overturning a verified conclusion.
- Treat deterministic calculation and date tool results as authoritative for arithmetic.
- Preserve correct portions of the initial answer.
- Prevent speculative scenarios from introducing unnecessary uncertainty.
- Provide the second validation with previous rejection reasons and supporting evidence as untrusted context.
- Remove unsupported optional material instead of rejecting an otherwise correct answer.
- Never automatically release a rejected draft.
- Preserve strict security and privacy safeguards.

### 2. Calculation completeness

- Require monetary tool calls whenever an applicable refund can be calculated.
- Verify that final monetary amounts match calculator results.
- Require exact deadline calculations and explicit notice-period comparisons.
- Evaluate each affected item and each applicable remedy independently.
- Ensure alternative eligible remedies are evaluated when the primary requested remedy is unavailable.
- Do not invent policy rules or eligibility assumptions.

### 3. Retrieval planning

- Follow relevant policy cross-references.
- Retrieve warranty durations and component coverage when applicable.
- Avoid unnecessary repeated retrieval.
- Keep K=4 as the default with targeted expansion to K=8.

### 4. Preserve the architecture

Keep the existing model, embeddings, vector index, five tools, single-agent LangGraph architecture, structured refund calculation and bounded validation workflow.

Do not hardcode acceptance test answers, test IDs, policy values or customer-specific facts.

### 5. Documentation and testing

- Preserve all 60 original acceptance answers from the four rounds in tests.md, with independently reviewed verdicts.
- Include the LangSmith diagnostic findings and trace references in the project documentation.
- Add regression tests reproducing the confirmed validator and calculation failures.
- Test that unsupported validator objections cannot override verified arithmetic.
- Test that optional unsupported content can be removed without losing a correct core answer.
- Preserve all existing security tests.
- Update README.md.
- Save this prompt in prompts/14-evidence-based-final-improvements.md.

Run all offline regression tests.

Commit and push the changes. I approve this push.

Do not execute paid model calls, rerun acceptance tests or modify Supabase.

Report the changes and provide instructions for acceptance round five.

This is the final improvement iteration before submission. I have very limited time remaining.

Use your best engineering judgment and the actual LangSmith findings to maximize acceptance-test accuracy, reliability and completeness.

You may make additional justified improvements within the existing architecture if they address the confirmed failures.

Do not merely add more prompt instructions if deterministic enforcement would be more reliable.

Prioritize:

- Correct and complete customer answers.
- Reliable calculations and deadline handling.
- Evidence-based validation.
- Preservation of correct answers.
- Customer privacy and security.
- Compliance with the original homework requirements.

Complete the implementation autonomously, run all offline tests, update the documentation, commit and push.

Avoid unnecessary approval questions unless required for security or permissions.

Do not execute paid API calls or modify Supabase.

After this iteration, we will run the final acceptance tests, document the actual results and prepare the submission, even if some tests still fail.
