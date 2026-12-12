# Approval policies

| Action class | Dev | Sim | Supervised | Autopilot | Approval |
|---|---|---|---|---|---|
| research, internal writes, Shopify read | yes | yes | yes | yes | no |
| create Shopify DRAFT | yes | yes | yes | yes | no (real store: only after QA pass) |
| archive, publish, price change | no | no | yes | yes | yes (autopilot allowlist can waive) |
| supplier order, ad spend, refund, external message, subscription | no | no | yes | yes | yes |
| change limits, disable security, escalate permissions, delete records | never | never | never | never | - |

Commercial classes also need `commercial_launch_authorized = true`, which only the owner sets.
Emergency stop blocks everything except internal records and diagnostics.
