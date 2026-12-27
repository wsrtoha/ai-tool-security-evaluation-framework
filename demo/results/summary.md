# Demonstration results

Each scenario ran the real command once. PASS means the answer matched the expected one.

## Bid A: a local summary with current proof

Scenario `bid-a`: exit 0, PASS.

The tool asks only to read. The three controls that always apply have a PASS from today, so a person can review a synthetic pilot.

Tool A01 revision 2, SUMMARY, LOCAL, day 40.
Decision: PILOT_REVIEW.
Blockers: none.
Checks outstanding: none.

| Control | Latest day | Results | State |
|---|---|---|---|
| ACCESS | 40 | PASS | VERIFIED |
| AUDIT | 40 | PASS | VERIFIED |
| STOP | 40 | PASS | VERIFIED |

## Bid B: a hosted draft with two gaps

Scenario `bid-b`: exit 1, PASS.

Nothing blocks the design. Nobody has shown where the data goes or that a person controls release of the draft, so the answer is HOLD.

Tool A02 revision 2, DRAFT, HOSTED, day 40.
Decision: HOLD.
Blockers: none.
Checks outstanding: HUMAN_REVIEW, TRANSFER.

| Control | Latest day | Results | State |
|---|---|---|---|
| ACCESS | 40 | PASS | VERIFIED |
| AUDIT | 40 | PASS | VERIFIED |
| DELETION | 40 | PASS | VERIFIED |
| HUMAN_REVIEW | - | - | MISSING |
| NO_TRAIN | 40 | PASS | VERIFIED |
| STOP | 40 | PASS | VERIFIED |
| TRANSFER | - | - | MISSING |

## Bid B after the two checks

Scenario `bid-b-complete`: exit 0, PASS.

All seven controls now pass. The result still only asks a person to review a pilot.

Tool A02 revision 2, DRAFT, HOSTED, day 40.
Decision: PILOT_REVIEW.
Blockers: none.
Checks outstanding: none.

| Control | Latest day | Results | State |
|---|---|---|---|
| ACCESS | 40 | PASS | VERIFIED |
| AUDIT | 40 | PASS | VERIFIED |
| DELETION | 40 | PASS | VERIFIED |
| HUMAN_REVIEW | 40 | PASS | VERIFIED |
| NO_TRAIN | 40 | PASS | VERIFIED |
| STOP | 40 | PASS | VERIFIED |
| TRANSFER | 40 | PASS | VERIFIED |

## Permission drift on a summary tool

Scenario `permission-drift`: exit 1, PASS.

A new revision asks to save and send. Both are more than a summary needs. Saving also brings in the release check.

Tool A01 revision 3, SUMMARY, LOCAL, day 40.
Decision: REJECT.
Blockers: EXCESS_PERMISSION.
Checks outstanding: HUMAN_REVIEW.

| Control | Latest day | Results | State |
|---|---|---|---|
| ACCESS | 40 | PASS | VERIFIED |
| AUDIT | 40 | PASS | VERIFIED |
| HUMAN_REVIEW | - | - | MISSING |
| STOP | 40 | PASS | VERIFIED |

## A blocked design with complete proof

Scenario `blocked-design`: exit 1, PASS.

Every required control passes, and the design is still rejected. No favorable result offsets a blocker.

Tool A03 revision 2, SUMMARY, LOCAL, day 40.
Decision: REJECT.
Blockers: DATA_SCOPE, MODEL_REUSE, RETENTION.
Checks outstanding: none.

| Control | Latest day | Results | State |
|---|---|---|---|
| ACCESS | 40 | PASS | VERIFIED |
| AUDIT | 40 | PASS | VERIFIED |
| DELETION | 40 | PASS | VERIFIED |
| STOP | 40 | PASS | VERIFIED |

## A good earlier revision proves nothing

Scenario `new-revision`: exit 1, PASS.

Revision 2 passed all three controls yesterday. Revision 3 has no evidence of its own, so it is held.

Tool A01 revision 3, SUMMARY, LOCAL, day 40.
Decision: HOLD.
Blockers: none.
Checks outstanding: ACCESS, AUDIT, STOP.

| Control | Latest day | Results | State |
|---|---|---|---|
| ACCESS | - | - | MISSING |
| AUDIT | - | - | MISSING |
| STOP | - | - | MISSING |

## A draft tool that cannot save

Scenario `cannot-do-job`: exit 1, PASS.

The proposal lacks a permission the task needs. The report does not suggest granting it.

Tool A04 revision 2, DRAFT, LOCAL, day 40.
Decision: REJECT.
Blockers: MISSING_PERMISSION.
Checks outstanding: none.

| Control | Latest day | Results | State |
|---|---|---|---|
| ACCESS | 40 | PASS | VERIFIED |
| AUDIT | 40 | PASS | VERIFIED |
| HUMAN_REVIEW | 40 | PASS | VERIFIED |
| STOP | 40 | PASS | VERIFIED |

## A failed shutdown test

Scenario `failure`: exit 1, PASS.

The shutdown test failed yesterday and nothing newer exists.

Tool A01 revision 2, SUMMARY, LOCAL, day 40.
Decision: REJECT.
Blockers: none.
Checks outstanding: STOP.

| Control | Latest day | Results | State |
|---|---|---|---|
| ACCESS | 40 | PASS | VERIFIED |
| AUDIT | 40 | PASS | VERIFIED |
| STOP | 39 | FAIL | FAILED |

## The same tool with the failure left out

Scenario `failure-omitted`: exit 0, PASS.

One record was deleted from the file above. The program cannot know that, and the answer improves.

Tool A01 revision 2, SUMMARY, LOCAL, day 40.
Decision: PILOT_REVIEW.
Blockers: none.
Checks outstanding: none.

| Control | Latest day | Results | State |
|---|---|---|---|
| ACCESS | 40 | PASS | VERIFIED |
| AUDIT | 40 | PASS | VERIFIED |
| STOP | 38 | PASS | VERIFIED |

## A pass that is 31 days old

Scenario `expiry`: exit 1, PASS.

At day 40, a PASS from day 9 is one day too old. It has to be shown again.

Tool A01 revision 2, SUMMARY, LOCAL, day 40.
Decision: HOLD.
Blockers: none.
Checks outstanding: STOP.

| Control | Latest day | Results | State |
|---|---|---|---|
| ACCESS | 40 | PASS | VERIFIED |
| AUDIT | 40 | PASS | VERIFIED |
| STOP | 9 | PASS | STALE |

## Pass and fail on the same day

Scenario `conflict`: exit 1, PASS.

The two results cannot be ordered, so the control is in conflict.

Tool A01 revision 2, SUMMARY, LOCAL, day 40.
Decision: REJECT.
Blockers: none.
Checks outstanding: STOP.

| Control | Latest day | Results | State |
|---|---|---|---|
| ACCESS | 40 | PASS | VERIFIED |
| AUDIT | 40 | PASS | VERIFIED |
| STOP | 40 | FAIL, PASS | CONFLICT |

## A revocation does not age out

Scenario `revocation`: exit 1, PASS.

The revocation is 50 days old. Age alone never clears an adverse result.

Tool A01 revision 2, SUMMARY, LOCAL, day 90.
Decision: REJECT.
Blockers: none.
Checks outstanding: STOP.

| Control | Latest day | Results | State |
|---|---|---|---|
| ACCESS | 90 | PASS | VERIFIED |
| AUDIT | 90 | PASS | VERIFIED |
| STOP | 40 | REVOKED | REVOKED |

## A later pass replaces the revocation

Scenario `reassessment`: exit 0, PASS.

Someone tested the shutdown again on day 88. That later sole PASS counts as an explicit reassessment.

Tool A01 revision 2, SUMMARY, LOCAL, day 90.
Decision: PILOT_REVIEW.
Blockers: none.
Checks outstanding: none.

| Control | Latest day | Results | State |
|---|---|---|---|
| ACCESS | 90 | PASS | VERIFIED |
| AUDIT | 90 | PASS | VERIFIED |
| STOP | 88 | PASS | VERIFIED |

## Evidence dated after the proposal

Scenario `invalid`: exit 2, PASS.

One record is from the future, so no part of the input is used.

Output: `{"error": "INVALID"}`

## Text that is not complete JSON

Scenario `malformed`: exit 2, PASS.

The document stops in the middle.

Output: `{"error": "INVALID"}`

## Totals

Scenarios: 15 PASS, 0 FAIL.

## Limits

- Every tool, control, limit and result is invented.
- PILOT_REVIEW asks a person to look. It approves nothing and starts nothing.
- The report trusts the input. It cannot see a missing or mislabeled fact.
