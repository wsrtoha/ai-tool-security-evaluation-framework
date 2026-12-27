"""S5 and S6: documents, diagram, examples and version agree with the code, and the workflow keeps its limits."""
import ast
import json
import re
import subprocess
import unittest
import zlib

from support import CONTROLS, ROOT, assess, run_cli


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


class Documents(unittest.TestCase):
    def test_the_readme_diagram_is_the_component_file(self):
        blocks = re.findall(r"```mermaid\n(.*?)```", read("README.md"), re.S)
        self.assertEqual(blocks, [read("architecture/components.mmd")])

    def test_the_quick_start_output_and_the_exit_codes_named_beside_it(self):
        expected = {"bid-a": 0, "bid-b": 1, "new-revision": 1}
        self.assertEqual({p.stem for p in (ROOT / "examples").iterdir()}, set(expected))
        for name, code in expected.items():
            got = run_cli((ROOT / "examples" / (name + ".json")).read_bytes())
            self.assertEqual((got[0], got[2]), (code, b""))
            if name == "bid-b":
                self.assertIn("```\n" + got[1].decode("ascii") + "```", read("README.md"))

    def test_the_worked_comparison_matches_the_two_bids(self):
        a, b = (json.loads(run_cli((ROOT / "examples" / (name + ".json")).read_bytes())[1])
                for name in ("bid-a", "bid-b"))
        self.assertEqual((a["decision"], a["checks"], a["blockers"]), ("PILOT_REVIEW", [], []))
        self.assertEqual((b["decision"], b["checks"], b["blockers"]), ("HOLD", ["HUMAN_REVIEW", "TRANSFER"], []))
        self.assertEqual((len(a["ledger"]), len(b["ledger"])), (3, 7))
        for line in ("| Purpose | SUMMARY | DRAFT |", "| Permissions asked | READ | READ, SAVE |",
                     "| Route | LOCAL | HOSTED |", "| Decision | PILOT_REVIEW | HOLD |",
                     "| Current proof | all three pass | five pass, HUMAN_REVIEW and TRANSFER are missing |"):
            self.assertIn(line + "\n", read("README.md"))

    def test_the_readme_tables_state_the_policy(self):
        text = read("README.md")
        for line in (
                "| DATA_SCOPE | the data class is not SYNTHETIC, on either route |",
                "| EXCESS_PERMISSION | a permission beyond the task, including SEND or ADMIN |",
                "| MISSING_PERMISSION | a permission the task needs is absent |",
                "| MODEL_REUSE | training is YES |",
                "| RETENTION | retention is more than %d days, an invented pilot limit |" % assess.MAX_RETENTION_DAYS,
                "| ACCESS | test isolation of synthetic records | always |",
                "| AUDIT | demonstrate the action trail | always |",
                "| STOP | demonstrate a pilot shutdown | always |",
                "| DELETION | test document removal | the route is HOSTED or retention is above zero |",
                "| NO_TRAIN | review exclusion from model training | the route is HOSTED |",
                "| TRANSFER | check the declared data destination | the route is HOSTED |",
                "| HUMAN_REVIEW | verify that a person controls release of a draft | the purpose is DRAFT or SAVE is asked for |",
                "| MISSING | there is no record at all |", "| REVOKED | any result is REVOKED |",
                "| CONFLICT | both FAIL and PASS |", "| FAILED | FAIL |",
                "| STALE | only PASS, more than %d days old |" % assess.MAX_AGE_DAYS,
                "| VERIFIED | only PASS, 0 to %d days old |" % assess.MAX_AGE_DAYS,
                "| REJECT | any blocker, or any control REVOKED, FAILED or CONFLICT | 1 |",
                "| HOLD | otherwise, any control not VERIFIED | 1 |", "| PILOT_REVIEW | otherwise | 0 |"):
            self.assertIn(line + "\n", text)

    def test_the_new_revision_example_is_held_despite_a_good_earlier_revision(self):
        data = (ROOT / "examples" / "new-revision.json").read_bytes()
        records = json.loads(data)["evidence"]
        self.assertEqual({(r["revision"], r["result"], r["control"]) for r in records},
                         {(2, "PASS", "ACCESS"), (2, "PASS", "AUDIT"), (2, "PASS", "STOP")})
        got = json.loads(run_cli(data)[1])
        self.assertEqual((got["revision"], got["decision"], got["blockers"], [r["state"] for r in got["ledger"]]),
                         (3, "HOLD", [], ["MISSING"] * 3))

    def test_the_version_is_the_same_everywhere(self):
        self.assertEqual(assess.VERSION, "0.1.0")
        self.assertIn("Version 0.1.0.", read("README.md"))
        self.assertIn("version 0.1.0", read("docs/known-limitations.md"))

    def test_the_documented_controls_and_limits_match_the_code(self):
        rows = re.findall(r"^\| ([A-Z_]+) \| [a-z][^|]+ \| [^|]+ \|", read("README.md").split("## Controls")[1].split("Only records")[0], re.M)
        self.assertEqual(sorted(rows), list(CONTROLS))
        self.assertEqual(assess.CONTROLS, CONTROLS)
        table = dict(re.findall(r"^\| ([^|]+) \| (\d+)(?: days)? \|$", read("docs/assumptions.md"), re.M))
        self.assertEqual(table, {"A pass stays current for": str(assess.MAX_AGE_DAYS),
                                 "Retention allowed in a pilot": str(assess.MAX_RETENTION_DAYS),
                                 "Evidence records per document": str(assess.MAX_EVIDENCE)})
        self.assertIn("at most %d bytes" % assess.MAX_BYTES, read("README.md"))
        self.assertIn("at most %d bytes" % (assess.MAX_BYTES + 1), read("SECURITY.md"))

    def test_relative_links_and_the_requirements_map_resolve(self):
        for path in [ROOT / "README.md", ROOT / "SECURITY.md", *(ROOT / "docs").glob("*.md")]:
            for link in re.findall(r"\]\(([^)#]+)\)", path.read_text(encoding="utf-8")):
                self.assertTrue((path.parent / link).is_file(), (path.name, link))
        defined = set()
        for path in (ROOT / "tests").glob("test_*.py"):
            tree = ast.parse(path.read_text(encoding="utf-8"))
            defined |= {n.name for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name.startswith("test_")}
        text = read("docs/requirements-to-tests.md")
        self.assertEqual(set(re.findall(r"`(test_\w+)`", text)), defined)
        self.assertIn("%d test methods" % len(defined), text)

    def test_the_license_and_scanners_have_their_original_bytes(self):
        # A checksum that catches an accidental edit. It is no protection against a deliberate one.
        for path, expected in (("LICENSE", (11358, 2263004340)),
                               ("tests/credential_gate.py", (10734, 3849661914)),
                               ("tests/privacy_scan.py", (30111, 2507239988))):
            data = (ROOT / path).read_bytes()
            self.assertEqual((len(data), zlib.crc32(data)), expected, path)

    def test_the_scanner_scripts_are_tracked_as_executable(self):
        listed = subprocess.run(["git", "ls-files", "-s", "LICENSE", "tests/credential_gate.py", "tests/privacy_scan.py"],
                                cwd=ROOT, capture_output=True, text=True, timeout=60)
        if listed.returncode or not listed.stdout:
            self.skipTest("this copy is not a Git checkout")
        self.assertEqual([line.split()[0] for line in listed.stdout.splitlines()], ["100644", "100755", "100755"])

    def test_the_workflow_is_read_only_and_pinned(self):
        text = read(".github/workflows/ci.yml")
        self.assertIn("permissions:\n  contents: read\n", text)
        self.assertNotIn("write", re.sub(r"#.*", "", text))
        uses = re.findall(r"uses: (\S+)", text)
        self.assertEqual(len(uses), 7)
        for action in uses:
            self.assertRegex(action, r"^actions/[a-z-]+@[0-9a-f]{40}$")
        self.assertEqual(text.count("persist-credentials: false"), text.count("actions/checkout@"))
        for line in ('diff -u demo/results/results.json "${{ runner.temp }}/demo-results/results.json"',
                     'diff -u demo/results/summary.md "${{ runner.temp }}/demo-results/summary.md"',
                     "sha256sum results.json summary.md provenance.txt > SHA256SUMS.txt",
                     "python3 tests/credential_gate.py --self-test", "python3 tests/credential_gate.py --unfiltered",
                     'for mode in "" "--unfiltered"; do', "run: python tests/privacy_scan.py --self-test",
                     "on:\n  push:\n  pull_request:\n", 'os: ubuntu-24.04\n            python-version: "3.11"',
                     'os: ubuntu-24.04\n            python-version: "3.13"',
                     'os: windows-2025\n            python-version: "3.12"', "detect-secrets==1.5.0",
                     "printf 'contact: someone%sexample.org\\n' '@' >> README.md", "if: runner.os == 'Linux'",
                     'echo "commit: ${GITHUB_SHA}"', 'echo "run: ${GITHUB_RUN_ID} attempt ${GITHUB_RUN_ATTEMPT}"',
                     'echo "python: $(python3 --version)"', 'echo "runner image: ${ImageOS:-unknown}',
                     "path: ${{ runner.temp }}/demo-results"):
            self.assertIn(line, text)


if __name__ == "__main__":
    unittest.main()
