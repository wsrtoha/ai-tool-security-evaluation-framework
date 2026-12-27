"""S3: 1536 proposals against literal permission and control tables."""
import itertools
import unittest

from support import CONTROLS, assess, passes, proposal

# Each permission set the proposal can ask for, written out as: missing and excess for a summary, then for a draft.
SETS = {
    "": ("READ", "", "READ SAVE", ""),
    "ADMIN": ("READ", "ADMIN", "READ SAVE", "ADMIN"),
    "READ": ("", "", "SAVE", ""),
    "SAVE": ("READ", "SAVE", "READ", ""),
    "SEND": ("READ", "SEND", "READ SAVE", "SEND"),
    "ADMIN READ": ("", "ADMIN", "SAVE", "ADMIN"),
    "ADMIN SAVE": ("READ", "ADMIN SAVE", "READ", "ADMIN"),
    "ADMIN SEND": ("READ", "ADMIN SEND", "READ SAVE", "ADMIN SEND"),
    "READ SAVE": ("", "SAVE", "", ""),
    "READ SEND": ("", "SEND", "SAVE", "SEND"),
    "SAVE SEND": ("READ", "SAVE SEND", "READ", "SEND"),
    "ADMIN READ SAVE": ("", "ADMIN SAVE", "", "ADMIN"),
    "ADMIN READ SEND": ("", "ADMIN SEND", "SAVE", "ADMIN SEND"),
    "ADMIN SAVE SEND": ("READ", "ADMIN SAVE SEND", "READ", "ADMIN SEND"),
    "READ SAVE SEND": ("", "SAVE SEND", "", "SEND"),
    "ADMIN READ SAVE SEND": ("", "ADMIN SAVE SEND", "", "ADMIN SEND"),
}
# Which controls each fact brings in.
ALWAYS = {"ACCESS", "AUDIT", "STOP"}
FOR_HOSTED = {"DELETION", "NO_TRAIN", "TRANSFER"}


class Scope(unittest.TestCase):
    def test_all_1536_proposals(self):
        count = 0
        for text, purpose, route, data, training, retention in itertools.product(
                SETS, ("SUMMARY", "DRAFT"), ("LOCAL", "HOSTED"), ("SYNTHETIC", "INTERNAL", "RESTRICTED"),
                ("NO", "YES"), (0, 1, 7, 8)):
            asked = text.split()
            value = proposal(purpose=purpose, route=route, data=data, training=training, retention=retention,
                             permissions=asked[::-1], evidence=passes(*CONTROLS))
            assess.validate(value)
            got = assess.assess(value)
            missing, excess = SETS[text][:2] if purpose == "SUMMARY" else SETS[text][2:]
            blockers = [name for name, applies in (
                ("DATA_SCOPE", data != "SYNTHETIC"), ("EXCESS_PERMISSION", excess), ("MISSING_PERMISSION", missing),
                ("MODEL_REUSE", training == "YES"), ("RETENTION", retention == 8)) if applies]
            controls = set(ALWAYS)
            controls |= FOR_HOSTED if route == "HOSTED" else set()
            controls |= {"DELETION"} if retention else set()
            controls |= {"HUMAN_REVIEW"} if purpose == "DRAFT" or "SAVE" in asked else set()
            self.assertEqual(
                (got["required"], got["missing"], got["excess"], got["blockers"],
                 [row["control"] for row in got["ledger"]], got["checks"], got["decision"], got["permissions"]),
                (["READ"] if purpose == "SUMMARY" else ["READ", "SAVE"], missing.split(), excess.split(), blockers,
                 sorted(controls), [], "REJECT" if blockers else "PILOT_REVIEW", sorted(asked)), value)
            count += 1
        self.assertEqual(count, 1536)

    def test_a_blocked_proposal_still_lists_every_control_it_lacks(self):
        value = proposal(purpose="DRAFT", route="HOSTED", training="YES", permissions=["ADMIN"], evidence=[])
        got = assess.assess(value)
        self.assertEqual((got["checks"], got["decision"]), (list(CONTROLS), "REJECT"))


if __name__ == "__main__":
    unittest.main()
