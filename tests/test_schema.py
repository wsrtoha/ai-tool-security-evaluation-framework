"""S2: exact fields, types, bounds, aliases, record limits before deduplication and refusal of the whole document."""
import copy
import unittest

from support import CONTROLS, INVALID, encode, proposal, record, run_cli, assess

WRONG = [None, True, False, 1.5, "", "x", [], {}, ["PASS"], {"PASS": 1}]
WORDS = {"purpose": ("SUMMARY", "DRAFT"), "data": ("SYNTHETIC", "INTERNAL", "RESTRICTED"), "route": ("LOCAL", "HOSTED"),
         "training": ("NO", "YES")}
BOUNDS = {"version": (1, 1), "revision": (1, 99), "day": (0, 3650), "retention": (0, 365)}


def near(word):
    """Spellings that must not pass for the word: case, padding, lookalike letters and doubling."""
    return [word.lower(), word.title(), word + " ", " " + word, word + "\n", word + "\u0000", "\uff30" + word[1:],
            word + word]


class Schema(unittest.TestCase):
    def ok(self, value):
        assess.validate(value)

    def bad(self, value, note=None):
        with self.assertRaises(assess.Invalid, msg=note):
            assess.validate(value)

    def test_every_word_is_accepted_and_its_aliases_are_not(self):
        for field, words in WORDS.items():
            for word in words:
                self.ok(proposal(**{field: word}))
                for value in near(word):
                    self.bad(proposal(**{field: value}), (field, value))
            for value in WRONG + [0, 1]:
                self.bad(proposal(**{field: value}), (field, value))

    def test_integers_at_and_past_their_bounds(self):
        for field, (low, high) in BOUNDS.items():
            for edge in (low, high):
                self.ok(proposal(**{field: edge, "evidence": []}))
            for value in [low - 1, high + 1, 10 ** 400, str(low), float(low), *WRONG]:
                self.bad(proposal(**{field: value, "evidence": []}), (field, repr(value)[:20]))

    def test_tool_ids(self):
        for value in ("A01", "A09", "A10", "A99"):
            self.ok(proposal(tool=value))
        for value in ["A00", "A1", "A001", "A100", "a01", "B01", "A01 ", " A01", "A01\n", "\nA01", "A-1", "A+1",
                      "A0\u0661", "A\uff10\uff11", "\u041001", 1, *WRONG]:
            self.bad(proposal(tool=value), repr(value))

    def test_permission_arrays(self):
        for value in ([], ["READ"], ["ADMIN", "SEND", "SAVE", "READ"]):
            self.ok(proposal(permissions=value))
        for value in [["READ", "READ"], ["ADMIN", "READ", "SAVE", "SEND", "READ"], "READ", None, {}, {"READ": 1},
                      [["READ"]], [None], [1], ["read"], ["READ "], ["DELETE"]]:
            self.bad(proposal(permissions=value), repr(value))

    def test_every_record_field_at_and_past_its_bounds(self):
        def one(**changes):
            return proposal(evidence=[dict(record("STOP"), **changes)])
        for control in CONTROLS:
            for result in ("PASS", "FAIL", "REVOKED"):
                self.ok(one(control=control, result=result))
        for changes in ({"revision": 1}, {"revision": 2}, {"day": 0}, {"day": 40}):
            self.ok(one(**changes))
        for changes in ({"revision": 0}, {"revision": 3}, {"day": -1}, {"day": 41}):
            self.bad(one(**changes), changes)
        for field in ("revision", "day"):
            for value in ["1", 1.0, 10 ** 400, *WRONG]:
                self.bad(one(**{field: value}), (field, repr(value)[:20]))
        for field, words in (("control", CONTROLS), ("result", ("PASS", "FAIL", "REVOKED"))):
            for value in near(words[0]) + WRONG + ["OTHER"]:
                self.bad(one(**{field: value}), (field, value))

    def test_an_error_in_an_old_revision_still_rejects_the_document(self):
        old = record("STOP", revision=1)
        self.ok(proposal(evidence=[old]))
        for changes in ({"day": 41}, {"result": "OK"}, {"control": "OTHER"}, {"note": 1}):
            value = proposal(evidence=[record("ACCESS"), dict(old, **changes)])
            self.bad(value, changes)
            self.assertEqual(run_cli(encode(value)), (2, INVALID, b""))

    def test_64_records_are_counted_before_duplicates_are_removed(self):
        same = record("STOP")
        self.ok(proposal(evidence=[same] * 64))
        self.bad(proposal(evidence=[same] * 65))
        self.ok(proposal(evidence=[]))

    def test_containers_and_partial_arrays(self):
        for value in WRONG + [1]:
            self.bad(value)
            self.bad(proposal(evidence=[value]))
            if value != []:
                self.bad(proposal(evidence=value))
        for position in range(4):
            records = [record("ACCESS"), record("AUDIT"), record("STOP")]
            records.insert(position, {"control": "STOP"})
            self.bad(proposal(evidence=records), position)

    def test_missing_extra_and_misspelled_fields_at_every_level(self):
        for place in (lambda d: d, lambda d: d["evidence"][1]):
            for field in list(place(proposal())):
                value = copy.deepcopy(proposal())
                kept = place(value).pop(field)
                self.bad(value, field)
                place(value)[field.upper()] = kept
                self.bad(value, field)
            value = copy.deepcopy(proposal())
            place(value)["note"] = 1
            self.bad(value)


if __name__ == "__main__":
    unittest.main()
