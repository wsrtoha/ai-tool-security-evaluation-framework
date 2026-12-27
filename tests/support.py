"""Shared helpers: the module under test, small document builders and a runner for the real command."""
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSESS = ROOT / "assess.py"
CONTROLS = ("ACCESS", "AUDIT", "DELETION", "HUMAN_REVIEW", "NO_TRAIN", "STOP", "TRANSFER")
BASE = ("ACCESS", "AUDIT", "STOP")


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


assess = load("assess_under_test", ASSESS)
INVALID = b'{"error":"INVALID"}\n'
USAGE = b'{"error":"USAGE"}\n'
IO_ERROR = b'{"error":"IO_ERROR"}\n'


def record(control, result="PASS", day=40, revision=2):
    return {"revision": revision, "control": control, "day": day, "result": result}


def passes(*controls, **changes):
    return [record(control, **changes) for control in controls or BASE]


def proposal(**changes):
    """A valid local summary proposal at day 40 whose three controls pass."""
    value = {"version": 1, "tool": "A01", "revision": 2, "day": 40, "purpose": "SUMMARY", "data": "SYNTHETIC",
             "route": "LOCAL", "retention": 0, "training": "NO", "permissions": ["READ"], "evidence": passes()}
    value.update(changes)
    return value


def encode(value):
    return json.dumps(value).encode("utf-8")


def report(**changes):
    """The report for a proposal that must be valid."""
    value = proposal(**changes)
    assess.validate(value)
    return assess.assess(value)


def run_cli(data=b"", args=(), **options):
    proc = subprocess.run([sys.executable, "-B", str(ASSESS), *args], input=data, capture_output=True, timeout=60,
                          **options)
    return proc.returncode, proc.stdout, proc.stderr
