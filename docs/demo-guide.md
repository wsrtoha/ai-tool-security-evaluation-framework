# Demonstration guide

## Run it

From the repository root:

```
python3 -B demo/run_demo.py
python3 -B demo/run_demo.py --output demo-results
```

The second form also writes `results.json` and `summary.md` into a new directory. That path must not exist, contain `..` or pass through a symbolic link. Compare the files with the committed copies:

```
diff -u demo/results/results.json demo-results/results.json
diff -u demo/results/summary.md demo-results/summary.md
```

## Scenarios

| Scenario | What it shows | Exit |
|---|---|---|
| bid-a | a local summary with current proof | 0 |
| bid-b | a hosted draft with two controls missing | 1 |
| bid-b-complete | the same draft after both checks | 0 |
| permission-drift | SAVE and SEND asked for on a summary | 1 |
| blocked-design | three blockers although every control passes | 1 |
| new-revision | proof from revision 2 does not count for revision 3 | 1 |
| cannot-do-job | a draft tool without SAVE | 1 |
| failure | a failed shutdown test | 1 |
| failure-omitted | the same file without the failure, which the program cannot detect | 0 |
| expiry | a pass that is 31 days old | 1 |
| conflict | a pass and a failure on one day | 1 |
| revocation | an old revocation that is still in force | 1 |
| reassessment | a later pass that replaces it | 0 |
| invalid | a record dated after the proposal | 2 |
| malformed | text that stops in the middle | 2 |

Inputs, explanations and expected answers are literal values in `demo/scenarios.json`. The runner never works out an expected answer.

## Read the result

PASS means that the exit code, the output bytes and the empty standard error all matched. Exit 1 or 2 from a scenario can therefore be a PASS. The runner itself exits 0 when every scenario passes and 1 when any fails.

If a write fails, or you press Ctrl-C while it writes, the runner removes the files it created. It leaves the directory in place when something else has written there. When several runs use the same new directory, the first to create it wins and the others exit 2.
