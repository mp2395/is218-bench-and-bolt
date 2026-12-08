# Checks

Observed during preparation: supplied repair scenario inspected; scope, field limits, four stories, state transitions, and work allocation documented. Python-only choice confirmed by Megha. These are documentation checks, not runtime tests.

NOT RUN: application startup, unittest suite, restart persistence, file failure handling, human walkthrough, and member cross-review. No GitHub issue/commit URLs are available yet.

Record each future check with revision/date, input, expected result, actual result, and evidence. Do not backdate checks. Keep unfinished work open with a next step.

## Working draft checks

Ran `python3 -m unittest -v` against the draft. Seven tests passed. Tests covered valid intake, queue and detail after restart, validation boundaries and rejected intake, allowed handoff and completion, forbidden status changes without altering saved data, corrupt input preservation, and an interrupted replacement.

The original plan is historical. Actual team adoption, human walkthrough, peer issue and retry, teammate check, and simulated customer change/acceptance are pending.
