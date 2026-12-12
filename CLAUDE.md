# Commerce AI HQ: rules for Claude sessions

- This project is separate from InfraTeck AI HQ. Never read its secrets, never write to its repo, never share its database.
- Never fabricate data. Every fact or estimate needs a source URL; unknown stays unknown. Simulated data is flagged `simulated=1`.
- No commercial action (publish, price change, supplier order, ad spend, refund, subscription, message to customers/suppliers)
  without an approved record in `approvals` and the owner's launch authorisation. Agents never change owner settings.
- Never ask the owner to paste keys in chat; credentials go into the `commerce-ai-hq` cloud environment variables.
- After changes: `python -m pytest -q tests`. Update `docs/PROGRESS.md`, `docs/CHANGELOG.md`, `docs/TEST_RESULTS.md`.
- Status words: verified, implemented-untested, partial, planned, blocked, simulated, production. Never call something working untested.
