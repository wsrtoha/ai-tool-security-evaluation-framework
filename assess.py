"""Offline pilot assessment for one fictional AI tool proposal.

Usage: python3 -B assess.py < proposal.json

One run reads one JSON document from standard input and writes one line of JSON to standard output. parse,
validate and assess are pure functions: they take values, return new values and touch no file, network, clock or
environment. Only the functions below the "command" line read or write a stream.

Every policy value in this file is invented. No result authorizes or starts anything.

Exit: 0 the decision is PILOT_REVIEW, 1 HOLD or REJECT, 2 bad arguments or an invalid document, 3 a failed stream,
130 interrupted.
"""
import sys

try:
    import json
    import os
    import re
    import select
except KeyboardInterrupt:
    # Loading these takes most of the time before main() can handle Ctrl-C.
    sys.exit(130)

VERSION = "0.1.0"
MAX_BYTES = 16384
MAX_DEPTH = 6
MAX_EVIDENCE = 64
MAX_AGE_DAYS = 30
MAX_RETENTION_DAYS = 7

PURPOSES = ("SUMMARY", "DRAFT")
CLASSES = ("SYNTHETIC", "INTERNAL", "RESTRICTED")
ROUTES = ("LOCAL", "HOSTED")
TRAINING = ("NO", "YES")
PERMISSIONS = ("ADMIN", "READ", "SAVE", "SEND")
RESULTS = ("FAIL", "PASS", "REVOKED")
CONTROLS = ("ACCESS", "AUDIT", "DELETION", "HUMAN_REVIEW", "NO_TRAIN", "STOP", "TRANSFER")
ADVERSE = frozenset(("REVOKED", "CONFLICT", "FAILED"))

# What each invented task needs. Nothing is granted that a proposal does not ask for.
NEEDED = {"SUMMARY": ("READ",), "DRAFT": ("READ", "SAVE")}

PROPOSAL_FIELDS = ("tool", "revision", "day", "purpose", "data", "route", "retention", "training")
TOOL = re.compile(r"A(?!00)[0-9]{2}")


class Invalid(ValueError):
    """The document is refused as a whole."""


# ---------------------------------------------------------------- strict JSON

def _check_structure(text):
    """Bound the nesting before the decoder recurses, and refuse any non-ASCII character outside a string."""
    depth, in_string, escaped = 0, False, False
    for char in text:
        if in_string:
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == '"':
                in_string = False
        elif char == '"':
            in_string = True
        elif char in "[{":
            depth += 1
            if depth > MAX_DEPTH:
                raise Invalid("nesting")
        elif char in "]}":
            depth -= 1
        elif char > "\x7f":
            raise Invalid("token")


def _object(pairs):
    # Keys arrive decoded, so an escaped spelling of a key counts as the same key.
    value = dict(pairs)
    if len(value) != len(pairs):
        raise Invalid("duplicate key")
    return value


def _refuse(token):
    raise Invalid("number")


def parse(raw):
    """Decode one strict JSON document from bytes. Raise Invalid for anything else."""
    if len(raw) > MAX_BYTES:
        raise Invalid("size")
    try:
        text = raw.decode("utf-8")
        _check_structure(text)
        return json.loads(text, object_pairs_hook=_object, parse_float=_refuse, parse_constant=_refuse)
    except Invalid:
        raise
    except ValueError:
        raise Invalid("json") from None


# ---------------------------------------------------------------- schema

def _fields(value, keys):
    if type(value) is not dict or set(value) != set(keys):
        raise Invalid("fields")


def _whole(value, low, high):
    # bool is a subclass of int, so the exact type is compared.
    if type(value) is not int or not low <= value <= high:
        raise Invalid("integer")


def _choice(value, allowed):
    if type(value) is not str or value not in allowed:
        raise Invalid("choice")


def _array(value, limit):
    if type(value) is not list or len(value) > limit:
        raise Invalid("array")


def validate(document):
    """Raise Invalid unless the decoded document matches the schema exactly, old revisions included."""
    _fields(document, ("version", *PROPOSAL_FIELDS, "permissions", "evidence"))
    _whole(document["version"], 1, 1)
    if type(document["tool"]) is not str or not TOOL.fullmatch(document["tool"]):
        raise Invalid("tool")
    _whole(document["revision"], 1, 99)
    _whole(document["day"], 0, 3650)
    _choice(document["purpose"], PURPOSES)
    _choice(document["data"], CLASSES)
    _choice(document["route"], ROUTES)
    _whole(document["retention"], 0, 365)
    _choice(document["training"], TRAINING)
    _array(document["permissions"], len(PERMISSIONS))
    for permission in document["permissions"]:
        _choice(permission, PERMISSIONS)
    if len(set(document["permissions"])) != len(document["permissions"]):
        raise Invalid("repeated permission")
    _array(document["evidence"], MAX_EVIDENCE)
    for record in document["evidence"]:
        _fields(record, ("revision", "control", "day", "result"))
        _whole(record["revision"], 1, document["revision"])
        _choice(record["control"], CONTROLS)
        _whole(record["day"], 0, document["day"])
        _choice(record["result"], RESULTS)


# ---------------------------------------------------------------- assessment

def permission_gaps(purpose, permissions):
    """Return required, missing and excess permissions, each sorted."""
    required, asked = set(NEEDED[purpose]), set(permissions)
    return sorted(required), sorted(required - asked), sorted(asked - required)


def find_blockers(proposal, missing, excess):
    """Return every blocker that applies, sorted. No favorable fact offsets one."""
    rules = (("DATA_SCOPE", proposal["data"] != "SYNTHETIC"),
             ("EXCESS_PERMISSION", excess),
             ("MISSING_PERMISSION", missing),
             ("MODEL_REUSE", proposal["training"] == "YES"),
             ("RETENTION", proposal["retention"] > MAX_RETENTION_DAYS))
    return sorted(code for code, applies in rules if applies)


def required_controls(proposal):
    """Return the controls that need current evidence, sorted. A blocked proposal still gets the full list."""
    hosted = proposal["route"] == "HOSTED"
    needed = {"ACCESS", "AUDIT", "STOP"}
    if hosted or proposal["retention"] > 0:
        needed.add("DELETION")
    if hosted:
        needed.update(("NO_TRAIN", "TRANSFER"))
    if proposal["purpose"] == "DRAFT" or "SAVE" in proposal["permissions"]:
        needed.add("HUMAN_REVIEW")
    return sorted(needed)


def judge(control, records, revision, today):
    """Judge one control from the latest day recorded for the current revision."""
    current = [r for r in records if r["control"] == control and r["revision"] == revision]
    if not current:
        return {"control": control, "day": None, "results": [], "state": "MISSING"}
    latest = max(r["day"] for r in current)
    results = sorted({r["result"] for r in current if r["day"] == latest})
    # Adverse results come before age, so time alone never clears them.
    if "REVOKED" in results:
        state = "REVOKED"
    elif results == ["FAIL", "PASS"]:
        state = "CONFLICT"
    elif results == ["FAIL"]:
        state = "FAILED"
    elif today - latest > MAX_AGE_DAYS:
        state = "STALE"
    else:
        state = "VERIFIED"
    return {"control": control, "day": latest, "results": results, "state": state}


def decide(blockers, ledger):
    """REJECT outranks HOLD. PILOT_REVIEW only asks a person to look."""
    if blockers or any(row["state"] in ADVERSE for row in ledger):
        return "REJECT"
    if any(row["state"] != "VERIFIED" for row in ledger):
        return "HOLD"
    return "PILOT_REVIEW"


def assess(document):
    """Return the report for a validated document. The document is not changed."""
    required, missing, excess = permission_gaps(document["purpose"], document["permissions"])
    blockers = find_blockers(document, missing, excess)
    ledger = [judge(control, document["evidence"], document["revision"], document["day"])
              for control in required_controls(document)]
    report = {name: document[name] for name in PROPOSAL_FIELDS}
    report.update({
        "permissions": sorted(document["permissions"]),
        "required": required,
        "missing": missing,
        "excess": excess,
        "blockers": blockers,
        "ledger": ledger,
        "checks": [row["control"] for row in ledger if row["state"] != "VERIFIED"],
        "decision": decide(blockers, ledger),
    })
    return report


def render(value):
    """One line of ASCII JSON with sorted keys and no spaces."""
    return (json.dumps(value, sort_keys=True, separators=(",", ":")) + "\n").encode("ascii")


def evaluate(raw):
    """Return (exit code, output bytes) for the bytes of one document."""
    try:
        document = parse(raw)
        validate(document)
    except Invalid:
        return 2, render({"error": "INVALID"})
    report = assess(document)
    return int(report["decision"] != "PILOT_REVIEW"), render(report)


# ---------------------------------------------------------------- command

def read_document():
    """Read to end of file, or stop at the first byte over the limit without waiting for the rest."""
    data = b""
    while len(data) <= MAX_BYTES:
        try:
            chunk = os.read(0, MAX_BYTES + 1 - len(data))
        except BlockingIOError:
            select.select([0], [], [])
            continue
        if not chunk:
            break
        data += chunk
    return data


def write_all(data):
    """Write every byte to standard output, waiting when a non-blocking stream is full."""
    while data:
        try:
            sent = os.write(1, data)
        except BlockingIOError:
            select.select([], [1], [])
            continue
        if sent <= 0:
            raise OSError("no progress")
        data = data[sent:]


def main(args):
    try:
        try:
            code, output = (2, render({"error": "USAGE"})) if args else evaluate(read_document())
        except OSError:
            code, output = 3, render({"error": "IO_ERROR"})
        try:
            write_all(output)
        except OSError:
            # Standard output itself failed. A second message could only land after a partial first one.
            return 3
        return code
    except KeyboardInterrupt:
        return 130


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
