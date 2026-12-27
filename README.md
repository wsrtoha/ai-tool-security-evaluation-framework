# AI tool security evaluation lab

Two fictional assistants compete for a synthetic help desk pilot. Bid A reads a ticket and summarizes it on a local host. Its rival, Bid B, reads the ticket and saves a draft reply on a hosted service. A person can review Bid A now. Nothing that Bid B asks for is forbidden, yet nobody has shown where its data goes or that a person controls release of the draft. It is held. This offline Python lab makes the difference between a prohibited design and an unproven one reproducible.

Version 0.1.0. Every tool, control, limit and result is invented. The policy is local to this lab and evaluates no actual service. The program reads one JSON document and prints one line. It calls no model and no vendor, and it authorizes nothing.

## Quick start

Python 3.11 to 3.13, no packages to install. From the repository root in a POSIX shell or `cmd` (on Windows, use `python` if `python3` is not found):

```
python3 -B assess.py < examples/bid-b.json
```

Output, exit code 1:

```
{"blockers":[],"checks":["HUMAN_REVIEW","TRANSFER"],"data":"SYNTHETIC","day":40,"decision":"HOLD","excess":[],"ledger":[{"control":"ACCESS","day":40,"results":["PASS"],"state":"VERIFIED"},{"control":"AUDIT","day":40,"results":["PASS"],"state":"VERIFIED"},{"control":"DELETION","day":40,"results":["PASS"],"state":"VERIFIED"},{"control":"HUMAN_REVIEW","day":null,"results":[],"state":"MISSING"},{"control":"NO_TRAIN","day":40,"results":["PASS"],"state":"VERIFIED"},{"control":"STOP","day":40,"results":["PASS"],"state":"VERIFIED"},{"control":"TRANSFER","day":null,"results":[],"state":"MISSING"}],"missing":[],"permissions":["READ","SAVE"],"purpose":"DRAFT","required":["READ","SAVE"],"retention":0,"revision":2,"route":"HOSTED","tool":"A02","training":"NO"}
```

## Worked case: two bids

| | Bid A | Bid B |
|---|---|---|
| Purpose | SUMMARY | DRAFT |
| Permissions asked | READ | READ, SAVE |
| Route | LOCAL | HOSTED |
| Controls that apply | ACCESS, AUDIT, STOP | those three, DELETION, HUMAN_REVIEW, NO_TRAIN, TRANSFER |
| Current proof | all three pass | five pass, HUMAN_REVIEW and TRANSFER are missing |
| Decision | PILOT_REVIEW | HOLD |

Both bids ask for exactly what their task needs, so neither has a blocker. The hosted route sends data away from the lab, which brings in three more controls. Saving a draft brings in one more.

The next step for Bid B is work for people: check the declared data destination and verify that a person controls release of a draft. The reviewer then adds two records and runs the file again.

A third design is different in kind. The `blocked-design` scenario handles restricted data, allows model training and keeps documents for 30 days. All its required controls pass, and it is still REJECT. Bid B needs more proof. This one needs another design.

## Where hosted data goes

In the story behind Bid B, a synthetic ticket leaves the lab for a hosted service, which reads it and saves a draft reply there. The proposal declares how many days the service keeps the document and whether it trains on it. TRANSFER asks someone to check the declared destination, and HUMAN_REVIEW asks for proof that a person releases the draft. The program itself sends nothing anywhere.

## What people do next

| Decision | Next step |
|---|---|
| PILOT_REVIEW | a person reviews whether to run a limited synthetic pilot |
| HOLD | run the outstanding checks, record what was observed and run the file again |
| REJECT for a blocker | change the design and advance the revision |
| REJECT for a control | resolve the failure, conflict or revocation, then record a later observation |

## Least privilege and permission drift

A summary needs READ. A draft needs READ and SAVE. Anything beyond that is listed under `excess`, anything absent under `missing`, and either one blocks the proposal. The report never suggests granting a permission.

A tool that starts asking for SAVE and SEND on a summary task is rejected, however good its evidence is. The `permission-drift` scenario in the demonstration shows it.

## Blockers

| Code | When |
|---|---|
| DATA_SCOPE | the data class is not SYNTHETIC, on either route |
| EXCESS_PERMISSION | a permission beyond the task, including SEND or ADMIN |
| MISSING_PERMISSION | a permission the task needs is absent |
| MODEL_REUSE | training is YES |
| RETENTION | retention is more than 7 days, an invented pilot limit |

Every blocker that applies is listed. No favorable result offsets one.

## Controls

A control stands for evidence that an analyst would need. The program performs none of these tests.

| Control | Meaning | Applies when |
|---|---|---|
| ACCESS | test isolation of synthetic records | always |
| AUDIT | demonstrate the action trail | always |
| STOP | demonstrate a pilot shutdown | always |
| DELETION | test document removal | the route is HOSTED or retention is above zero |
| NO_TRAIN | review exclusion from model training | the route is HOSTED |
| TRANSFER | check the declared data destination | the route is HOSTED |
| HUMAN_REVIEW | verify that a person controls release of a draft | the purpose is DRAFT or SAVE is asked for |

Only records of the current revision count, and only those of the latest day for each control.

| State | On the latest day |
|---|---|
| MISSING | there is no record at all |
| REVOKED | any result is REVOKED |
| CONFLICT | both FAIL and PASS |
| FAILED | FAIL |
| STALE | only PASS, more than 30 days old |
| VERIFIED | only PASS, 0 to 30 days old |

Age affects a pass and nothing else. A failure or revocation stays until a later record replaces it.

## Decisions

| Decision | When | Exit |
|---|---|---|
| REJECT | any blocker, or any control REVOKED, FAILED or CONFLICT | 1 |
| HOLD | otherwise, any control not VERIFIED | 1 |
| PILOT_REVIEW | otherwise | 0 |

PILOT_REVIEW recommends a manual review of a limited synthetic pilot. It approves nothing and starts nothing. `checks` lists every control that is not VERIFIED, even on a rejected proposal.

## A good earlier revision

`examples/new-revision.json` holds a tool whose revision 2 passed all three controls yesterday. The file describes revision 3, which has no records of its own:

```
python3 -B assess.py < examples/new-revision.json
```

The answer is HOLD. A reviewer must advance the revision when a proposal changes, and earlier proof does not carry over.

## Input

One JSON object of at most 16384 bytes, with exactly these fields. All limits are inclusive.

| Field | Value |
|---|---|
| `version` | 1 |
| `tool` | `A01` to `A99` |
| `revision` | 1 to 99 |
| `day` | the day of the assessment, 0 to 3650 |
| `purpose` | `SUMMARY` or `DRAFT` |
| `data` | `SYNTHETIC`, `INTERNAL` or `RESTRICTED`, as a label only |
| `route` | `LOCAL` or `HOSTED` |
| `retention` | days, 0 to 365 |
| `training` | `NO` or `YES` |
| `permissions` | up to 4 different items from `READ`, `SAVE`, `SEND`, `ADMIN` |
| `evidence` | 0 to 64 records, counted before duplicates are removed |
| record `revision` | 1 to the proposal revision |
| record `day` | 0 to the proposal day |
| record `control` | one of the seven controls |
| record `result` | `PASS`, `FAIL` or `REVOKED` |

There is no field for free text. A duplicate key, an extra field or one bad record rejects the whole document, including a record of an old revision. The error message never repeats the input.

| Exit | Output |
|---|---|
| 0 | the report, with PILOT_REVIEW |
| 1 | the report, with HOLD or REJECT |
| 2 | `{"error":"INVALID"}`, or `{"error":"USAGE"}` if any argument was given |
| 3 | `{"error":"IO_ERROR"}` if standard input failed. If standard output failed, do not rely on any output |
| 130 | interrupted by Ctrl-C. Do not rely on any output |

## What the report trusts

The packet is taken as true and complete. The program verifies no signature and keeps no history. It cannot detect an omitted failure, a mislabeled data class or a change made without a new revision. The `failure` and `failure-omitted` scenarios show this: a shutdown test passes on day 38 and fails on day 39, which is REJECT. Delete the failure and the same tool is ready for PILOT_REVIEW. [docs/assumptions.md](docs/assumptions.md) spells this out.

## Architecture

```mermaid
flowchart LR
    input["one proposal as JSON"] --> parse["parse: strict JSON, 16384 bytes"]
    parse --> validate["validate: exact fields and limits"]
    validate --> scope["scope: permissions and blockers"]
    validate --> controls["controls: which evidence applies"]
    validate --> ledger["ledger: latest day of the current revision"]
    controls --> ledger
    scope --> decision["decision: REJECT, HOLD or PILOT_REVIEW"]
    ledger --> decision
    decision --> person["report for a human reviewer"]
    parse -->|refused| invalid["INVALID, exit 2"]
    validate -->|refused| invalid
```

`parse`, `validate` and `assess` in `assess.py` are pure functions.

## Demonstration

```
python3 -B demo/run_demo.py
```

Fifteen scenarios run through the real command and are compared with literal expected answers. The committed output is in [demo/results/summary.md](demo/results/summary.md), and [docs/demo-guide.md](docs/demo-guide.md) explains how to reproduce it.

## Testing

```
python3 -B -W always::ResourceWarning -m unittest discover -s tests
python3 tests/privacy_scan.py
```

The suite runs 115 frozen acceptance cases through the command. It crosses 1536 proposal scopes and 224 evidence cases against literal tables. A second implementation must also agree on 3000 random proposals. [docs/requirements-to-tests.md](docs/requirements-to-tests.md) maps each requirement to its tests. Run `python3 tests/privacy_scan.py --self-test` on Linux, because it checks Unix permissions and named pipes. The credential gate needs `detect-secrets` 1.5.0: `python3 tests/credential_gate.py`, then the same with `--unfiltered`.

## Provenance

This is personal work with invented data. The implementation is AI-assisted: AI models wrote the code, tests and documents from a written specification, and the author directed the work. No real service, ticket, vendor extract or contract was used. [docs/review-history.md](docs/review-history.md) records what was checked, and [docs/known-limitations.md](docs/known-limitations.md) lists what the tool cannot tell you.

## License

Apache License 2.0. See `LICENSE`.
