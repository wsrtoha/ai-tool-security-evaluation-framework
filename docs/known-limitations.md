# Known limitations

These limits apply to version 0.1.0.

| ID | Limitation |
|---|---|
| L-1 | All data is synthetic. The policy has not been compared with any real product or review process. |
| L-2 | PILOT_REVIEW is not approval, certification or legal advice. |
| L-3 | The program performs no security test. A control records what someone says they observed. |
| L-4 | Omitted, forged or mislabeled facts cannot be detected. Nothing is signed. |
| L-5 | No history is kept. Each run sees only the document it is given. |
| L-6 | Two purposes, two routes and seven controls cannot describe most real tools. |
| L-7 | A tie on one day has no order. A morning failure and an afternoon pass are a conflict. |
| L-8 | A permission is a word. The program cannot check what a tool can actually do. |
| L-9 | If standard output fails partway, the reader may hold an incomplete line. The same can happen after Ctrl-C during the write. Exit 3 or 130 is the only reliable sign. |
| L-10 | Python can fail before `assess.py` starts, for example when standard input is a directory. Python then prints its own message and exit code. Ctrl-C behaves the same way while Python starts, while it compiles and loads `assess.py`, or while it shuts down. |
| L-11 | Through 16384 bytes, the command waits for the sender to close the stream. It has no timeout. Byte 16385 triggers an immediate INVALID response. |
| L-12 | A killed demonstration run can leave partial output behind. Ctrl-C after the runner's final interrupt check leaves the complete output. While Python starts or shuts down, Ctrl-C can end the runner with Python's own message and exit code. |
