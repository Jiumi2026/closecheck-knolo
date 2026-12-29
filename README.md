# CloseCheck — evidence-aware month-end journal review
Open-source demonstration for Knolo's Lane 3. All journals, policy text and identifiers are fictional. This is a deterministic teaching aid, not accounting advice, audit assurance, general ledger integration or financial posting.

A trial balance can net to zero while two individual journals are wrong. Seven fictional journals demonstrate this: J1 meets all four checks; J2 and J3 have opposite one-cent imbalances; J4/J5 have the same external reference; J6 is outside the period; J7 has a wrong currency. Total net is zero, yet six journals must be held.

The four original rule cards are packaged using @knolo/box 0.1.2. A local @knolo/mcp 0.2.4 process searches for each exact rule. The demo checks the source path and full rule text; @knolo/cli 6.2.11 extracts caller-redacted receipts and verifies/cites them against the image. Only then does the independent Python control engine evaluate synthetic journals. A receipt authenticates retrieval/policy replay, not the economic date of a transaction, actual payment, or the correctness of a policy. Rules are deliberately simplified; no posting is attempted.

## Reproduce
If downloading just the portable submission archive `CloseCheck-public-v0.1.zip`, extract it and run the commands from the extracted directory. The archive includes the complete source, original rule cards, pinned image, receipts and verification results in their original paths.

Node 24, npm 11 and Python 3.11+ (tested on Linux; no browser needed).
```sh
npm ci --ignore-scripts --no-audit --no-fund
python -m unittest -v test_closecheck.py
python demo.py --out rerun
```
Choose a fresh output directory on each run. No network requests after package installation. No existing home directories or private memory/transcripts are indexed; demo builds in a disposable isolated home. The image pin is deterministic for the same content; receipt IDs and timestamps vary.

`final-evidence/` includes the image, sanitized export report, four portable receipts, verification/citation results and synthetic journals. `closecheck.py` implements controls. `test_closecheck.py` defines 20 tests. `demo.py` additionally verifies/cites all four receipts, checks all twelve crossed rule/receipt bindings, and rejects both verify/cite on an altered image. It fails closed on missing or mismatched evidence and if a globally balanced fixture is incorrectly approved. The independent journal engine accepts a verified-rule set only from the reviewing caller (the demo performs the full verification; do not trust arbitrary caller input). 

Rules: fictional close policy, not a statement of external rules. Currency and entity held separately; duplicate checks within otherwise eligible journals; date is an ISO calendar date; no floating point, no netting across journals; signed integer minor units. All results are review decisions, not GL mutations. 

Original demonstration developed and locally tested with an AI coding assistant. The human entrant and account owner has authorized Apache-2.0 publication and Lane 3 submission; the AI is not the entrant. See LICENSE for the license of this original project. No actual customer data, real names, or system export is included. Upstream packages have their own licenses. Technical references: https://github.com/HiveForensics-AI/knolo-core/blob/main/docs/guides/pack-share-mount.md and https://github.com/HiveForensics-AI/knolo-core/blob/main/docs/guides/receipt-bundle.md . 
