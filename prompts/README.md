# Django Starter prompts

Give your coding assistant a file path and a task, or copy a prompt and replace the bracketed inputs.

> Use `prompts/maintenance/refactor.md` to simplify how `users/services/notifier.py` chooses between email and SMS. Preserve who receives each notification.

## Build a feature

| Feature | How to proceed |
|---|---|
| [Small](development/small-feature.md) | Make one focused change in a single chat. |
| [Large](development/large-feature.md) | Plan in one chat, build in another. Choose [quick](development/large-feature.md#quick) or [step by step](development/large-feature.md#step-by-step). |

## Work on existing code

| Task | Prompt |
|---|---|
| Capture behavior before changing code | [Test an existing feature](testing/existing-feature.md) |
| Improve structure one change at a time | [Refactor](maintenance/refactor.md) |
| Check versions, advisories and compatibility | [Update dependencies](maintenance/dependency-updates.md) |
| Check access rules and sensitive data handling | [Security review](review/security-review.md) |
| Trace a workflow through the code | [Learn a concept](learning/learn-a-concept.md) |
| Understand a diff and plan commits | [Commit walkthrough](learning/commit-walkthrough.md) |
