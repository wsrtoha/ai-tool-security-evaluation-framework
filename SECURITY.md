# Security

## What a run can do

One run of `assess.py` reads at most 16385 bytes from standard input and writes one line to standard output. It opens no other file for data, starts no process and uses no network. The policy ignores the clock and the environment. Tests check this with a Python audit hook and a review of the source.

`demo/run_demo.py` starts `assess.py` as a child process. With `--output` it also creates one new directory with two files.

## Untrusted input

- Input is treated as hostile text. Size and nesting are bounded before the JSON decoder runs.
- Any malformed byte, duplicate key, wrong type or value out of range rejects the whole document.
- Error messages are fixed strings. Input never reaches an error message.
- A valid report repeats only the tool id, integers and words from fixed lists, so it cannot carry free text.

The Python interpreter and the checkout are trusted. A changed `assess.py` or a hostile interpreter is out of scope.

## The trust boundary of a report

Validation checks the form of a packet, not its truth. Anyone who can edit the file can remove a failed test or relabel restricted data. Protect the packet and its history outside this program.

Do not connect the output to an automatic action. PILOT_REVIEW asks a person to look and gives no permission to start anything.

## Reporting a problem

Open an issue in this repository. Use invented proposals like those in `examples/`. Please leave out real product names, tickets, prompts, credentials and logs.
