"""S5: what outranks what, the report's form, scope changes, reassessment and agreement on random proposals."""
import itertools
import json
import random
import unittest

from support import CONTROLS, assess, encode, passes, proposal, record, report, run_cli

FIELDS = {"tool", "revision", "day", "purpose", "data", "route", "retention", "training", "permissions", "required",
          "missing", "excess", "blockers", "ledger", "checks", "decision"}


def second_opinion(value):
    """The policy written again as one pass over sets, without using the module under test."""
    asked, hosted = set(value["permissions"]), value["route"] == "HOSTED"
    need = {"READ"} | ({"SAVE"} if value["purpose"] == "DRAFT" else set())
    missing, excess = sorted(need - asked), sorted(asked - need)
    flags = {"DATA_SCOPE": value["data"] != "SYNTHETIC", "EXCESS_PERMISSION": excess, "MISSING_PERMISSION": missing,
             "MODEL_REUSE": value["training"] != "NO", "RETENTION": value["retention"] >= 8}
    controls = {name: applies for name, applies in (
        ("ACCESS", True), ("AUDIT", True), ("STOP", True), ("DELETION", hosted or value["retention"]),
        ("NO_TRAIN", hosted), ("TRANSFER", hosted), ("HUMAN_REVIEW", "SAVE" in need | asked))}
    ledger = []
    for control in sorted(name for name, applies in controls.items() if applies):
        seen = sorted((r["day"], r["result"]) for r in value["evidence"]
                      if (r["control"], r["revision"]) == (control, value["revision"]))
        day = seen[-1][0] if seen else None
        results = sorted({result for when, result in seen if when == day})
        state = ("MISSING" if not seen else "REVOKED" if "REVOKED" in results else
                 "CONFLICT" if len(results) == 2 else "FAILED" if results == ["FAIL"] else
                 "STALE" if day + 30 < value["day"] else "VERIFIED")
        ledger.append({"control": control, "day": day, "results": results, "state": state})
    states = {row["state"] for row in ledger}
    blockers = sorted(name for name, applies in flags.items() if applies)
    decision = ("REJECT" if blockers or states & {"REVOKED", "CONFLICT", "FAILED"} else
                "HOLD" if states != {"VERIFIED"} else "PILOT_REVIEW")
    echoed = {k: value[k] for k in ("tool", "revision", "day", "purpose", "data", "route", "retention", "training")}
    return dict(echoed, permissions=sorted(asked), required=sorted(need), missing=missing, excess=excess,
                blockers=blockers, ledger=ledger, decision=decision,
                checks=[row["control"] for row in ledger if row["state"] != "VERIFIED"])


def random_proposal(seed):
    """Valid proposals that are often clean, so that all three decisions occur."""
    pick = random.Random(seed)
    day, revision = pick.choice((0, 30, 31, 100, 3650)), pick.choice((1, 2, 99))
    days = [d for d in (day, day - 30, day - 31) if d >= 0]
    records = [record(c, pick.choice(("PASS",) * 8 + ("FAIL", "REVOKED")), pick.choice(days),
                      pick.choice((1, revision, revision, revision))) for c in CONTROLS for _ in range(pick.choice((0, 1, 1, 2)))]
    value = proposal(revision=revision, day=day, evidence=records, tool="A%02d" % pick.randint(1, 99),
                     purpose=pick.choice(("SUMMARY", "DRAFT")), route=pick.choice(("LOCAL", "HOSTED")),
                     retention=pick.choice((0, 0, 0, 1, 7, 8)), training=pick.choice(("NO",) * 6 + ("YES",)),
                     data=pick.choice(("SYNTHETIC",) * 6 + ("INTERNAL", "RESTRICTED")))
    base = ["READ", "SAVE"] if value["purpose"] == "DRAFT" else ["READ"]
    value["permissions"] = pick.choice((base,) * 6 + (["READ", "SEND"], [], ["ADMIN", "READ", "SAVE"]))
    return value


class Decisions(unittest.TestCase):
    def test_3000_random_proposals_match_the_second_implementation(self):
        decisions = set()
        for seed in range(3000):
            value = random_proposal(seed)
            assess.validate(value)
            got = assess.assess(value)
            self.assertEqual(got, second_opinion(value), seed)
            decisions.add(got["decision"])
        self.assertEqual(decisions, {"PILOT_REVIEW", "HOLD", "REJECT"})

    def test_rejection_outranks_gaps_and_every_reason_survives(self):
        got = report(data="RESTRICTED", training="YES", retention=8, permissions=["SEND"], route="HOSTED",
                     evidence=[record("STOP", "FAIL"), record("ACCESS", "REVOKED")])
        self.assertEqual(got["decision"], "REJECT")
        self.assertEqual(got["blockers"], ["DATA_SCOPE", "EXCESS_PERMISSION", "MISSING_PERMISSION", "MODEL_REUSE",
                                           "RETENTION"])
        self.assertEqual(got["checks"], ["ACCESS", "AUDIT", "DELETION", "NO_TRAIN", "STOP", "TRANSFER"])

    def test_a_denial_and_a_gap_together_are_a_rejection(self):
        for result in ("FAIL", "REVOKED"):
            self.assertEqual(report(evidence=[record("STOP", result)])["decision"], "REJECT")

    def test_removing_or_aging_evidence_never_creates_eligibility(self):
        for seed in range(1500):
            value = random_proposal(seed)
            if assess.assess(value)["decision"] == "PILOT_REVIEW":
                continue
            for n in range(len(value["evidence"])):
                record_ = value["evidence"][n]
                if record_["result"] != "PASS":
                    continue
                fewer = dict(value, evidence=value["evidence"][:n] + value["evidence"][n + 1:])
                self.assertNotEqual(assess.assess(fewer)["decision"], "PILOT_REVIEW", seed)
            later = dict(value, day=min(value["day"] + 31, 3650))
            self.assertNotEqual(assess.assess(later)["decision"], "PILOT_REVIEW", seed)

    def test_each_scope_change_needs_new_proof(self):
        for change in ({"route": "HOSTED"}, {"retention": 1}, {"purpose": "DRAFT", "permissions": ["READ", "SAVE"]}):
            self.assertEqual((report()["decision"], report(**change)["decision"]), ("PILOT_REVIEW", "HOLD"), change)
        self.assertEqual(report(revision=3)["decision"], "HOLD")

    def test_omitted_and_mislabeled_facts_cannot_be_detected(self):
        told = passes("ACCESS", "AUDIT") + [record("STOP", "PASS", 38), record("STOP", "FAIL", 39)]
        self.assertEqual(report(evidence=told)["decision"], "REJECT")
        self.assertEqual(report(evidence=told[:-1])["decision"], "PILOT_REVIEW")
        self.assertEqual(report(data="RESTRICTED")["decision"], "REJECT")
        self.assertEqual(report(data="SYNTHETIC")["decision"], "PILOT_REVIEW")

    def test_a_later_reassessment_supersedes_a_denial(self):
        denied = passes("ACCESS", "AUDIT") + [record("STOP", "REVOKED", 39)]
        self.assertEqual(report(evidence=denied)["decision"], "REJECT")
        self.assertEqual(report(evidence=denied + [record("STOP", "PASS", 40)])["decision"], "PILOT_REVIEW")

    def test_the_report_has_exactly_the_specified_fields_and_row_shape(self):
        got = report()
        self.assertEqual(set(got), FIELDS)
        self.assertEqual({tuple(sorted(row)) for row in got["ledger"]}, {("control", "day", "results", "state")})

    def test_unchanged_facts_give_identical_bytes_whatever_their_order(self):
        for seed in range(40):
            value, pick = random_proposal(seed), random.Random(seed)
            answer = assess.evaluate(encode(value))
            self.assertEqual(run_cli(encode(value))[:2], answer)
            for _ in range(3):
                pick.shuffle(value["evidence"])
                value["permissions"] = pick.sample(value["permissions"], len(value["permissions"]))
                value = dict(pick.sample(sorted(value.items()), len(value)))
                self.assertEqual(assess.evaluate(json.dumps(value, indent=1).encode()), answer)

    def test_only_pilot_review_exits_0(self):
        codes = {decision: run_cli(encode(proposal(evidence=records)))[0] for decision, records in (
            ("PILOT_REVIEW", passes()), ("HOLD", []), ("REJECT", passes(result="FAIL")))}
        self.assertEqual(codes, {"PILOT_REVIEW": 0, "HOLD": 1, "REJECT": 1})


if __name__ == "__main__":
    unittest.main()
