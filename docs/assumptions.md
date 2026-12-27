# Policy and assumptions

The purposes, controls and limits are invented for this lab. They come from no vendor, standard or law, and they rate no actual service.

| Limit | Value |
|---|---|
| A pass stays current for | 30 days |
| Retention allowed in a pilot | 7 days |
| Evidence records per document | 64 |

## Assumptions about the packet

- One document describes one tool.
- A revision number stands for one fixed configuration. Nothing enforces that, so the reviewer advances it on every change.
- The records are complete for the revision. A missing failure looks exactly like a test that never failed.
- Days count on one shared calendar that starts wherever the reviewer likes.
- The data class is what the reviewer says it is. The program sees a label and no data.

## Why blockers and evidence are separate

A blocker describes the design. More testing cannot fix it, only a different proposal can. Missing evidence describes what is not yet known about a design that might be fine. Mixing the two would let a long list of passing tests hide a permission the task never needed.

## Why controls still apply to a blocked proposal

A rejected proposal often comes back changed. Listing every outstanding control with the blockers shows the whole distance to a pilot at once.

## Why age affects only a pass

A pass says that something worked then. It loses weight as the system around it changes. A failure says that something did not work, and waiting does not repair it. Only a later observation replaces an adverse or conflicting day, and a sole later PASS is read as a deliberate reassessment.

## Why the revision matters

Evidence belongs to the configuration that was tested. A new route, permission or retention period is a new thing, whatever passed before.
