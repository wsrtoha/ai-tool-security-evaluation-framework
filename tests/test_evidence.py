"""S4: every control with every mix of results and four ages, against a literal table."""
import copy
import itertools
import random
import unittest

from support import CONTROLS, assess, passes, proposal, record

TODAY = 100
AGES = (0, 30, 31, 40)
# The state for each set of results on the latest day, at ages 0, 30, 31 and 40.
TABLE = {
    (): ("MISSING", "MISSING", "MISSING", "MISSING"),
    ("PASS",): ("VERIFIED", "VERIFIED", "STALE", "STALE"),
    ("FAIL",): ("FAILED", "FAILED", "FAILED", "FAILED"),
    ("REVOKED",): ("REVOKED", "REVOKED", "REVOKED", "REVOKED"),
    ("FAIL", "PASS"): ("CONFLICT", "CONFLICT", "CONFLICT", "CONFLICT"),
    ("PASS", "REVOKED"): ("REVOKED", "REVOKED", "REVOKED", "REVOKED"),
    ("FAIL", "REVOKED"): ("REVOKED", "REVOKED", "REVOKED", "REVOKED"),
    ("FAIL", "PASS", "REVOKED"): ("REVOKED", "REVOKED", "REVOKED", "REVOKED"),
}
DECIDES = {"MISSING": "HOLD", "STALE": "HOLD", "VERIFIED": "PILOT_REVIEW", "FAILED": "REJECT", "CONFLICT": "REJECT",
           "REVOKED": "REJECT"}


def hosted_draft(records, day=TODAY):
    """A clean design that needs all seven controls."""
    return proposal(purpose="DRAFT", route="HOSTED", permissions=["READ", "SAVE"], day=day, evidence=records)


def judged(value):
    assess.validate(value)
    return assess.assess(value)


class Ledger(unittest.TestCase):
    def test_224_cases_of_one_control_among_seven(self):
        count = 0
        for control, (results, states), (slot, age) in itertools.product(CONTROLS, TABLE.items(), enumerate(AGES)):
            others = [name for name in CONTROLS if name != control]
            records = passes(*others, day=TODAY) + [record(control, r, TODAY - age) for r in results]
            got = judged(hosted_draft(records))
            state = states[slot]
            row = [row for row in got["ledger"] if row["control"] == control][0]
            day = TODAY - age if results else None
            self.assertEqual(row, {"control": control, "day": day, "results": list(results), "state": state})
            self.assertEqual([r["state"] for r in got["ledger"] if r["control"] != control], ["VERIFIED"] * 6)
            self.assertEqual((got["decision"], got["checks"]),
                             (DECIDES[state], [] if state == "VERIFIED" else [control]))
            count += 1
        self.assertEqual(count, 224)

    def test_order_and_duplicates_change_nothing_and_the_input_is_unchanged(self):
        pick = random.Random(21)
        for _ in range(200):
            records = [record(pick.choice(CONTROLS), pick.choice(("PASS", "FAIL", "REVOKED")),
                              pick.choice((0, 69, 70, 99, 100)), pick.choice((1, 2))) for _ in range(20)]
            value = hosted_draft(records)
            expected = judged(value)
            shuffled = hosted_draft(records * 3)
            pick.shuffle(shuffled["evidence"])
            before = copy.deepcopy(shuffled)
            self.assertEqual(judged(shuffled), expected)
            self.assertEqual(shuffled, before)

    def test_records_for_controls_that_do_not_apply_are_ignored(self):
        records = passes() + [record("TRANSFER", "REVOKED"), record("HUMAN_REVIEW", "FAIL")]
        got = judged(proposal(evidence=records))
        self.assertEqual(([r["control"] for r in got["ledger"]], got["decision"]),
                         (["ACCESS", "AUDIT", "STOP"], "PILOT_REVIEW"))

    def test_an_earlier_revision_is_never_proof_and_never_denial(self):
        for result in ("PASS", "FAIL", "REVOKED"):
            got = judged(proposal(evidence=passes(result=result, revision=1)))
            self.assertEqual((got["checks"], got["decision"]), (["ACCESS", "AUDIT", "STOP"], "HOLD"))

    def test_the_latest_day_wins_whatever_it_holds(self):
        for older, newer, state in (("REVOKED", "PASS", "VERIFIED"), ("FAIL", "PASS", "VERIFIED"),
                                    ("PASS", "FAIL", "FAILED"), ("PASS", "REVOKED", "REVOKED"),
                                    ("REVOKED", "FAIL", "FAILED")):
            got = judged(proposal(evidence=passes("ACCESS", "AUDIT") + [record("STOP", older, 39),
                                                                      record("STOP", newer, 40)]))
            self.assertEqual(got["ledger"][2]["state"], state, (older, newer))

    def test_time_alone_can_turn_a_pass_stale_and_clears_nothing(self):
        for results in TABLE:
            records = [record("STOP", r, 40) for r in results] + passes("ACCESS", "AUDIT")
            states = [judged(proposal(day=day, evidence=records))["ledger"][2]["state"]
                      for day in (40, 70, 71, 400, 3650)]
            if results == ("PASS",):
                self.assertEqual(states, ["VERIFIED", "VERIFIED", "STALE", "STALE", "STALE"])
            else:
                self.assertEqual(len(set(states)), 1, results)


if __name__ == "__main__":
    unittest.main()
