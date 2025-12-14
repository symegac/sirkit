# Sirkit
A small project simulating logic gates and circuits.
With a seven-segment display built from And, Or, and Not gates (not via NAND logic yet).

## Setup
1.  Get source code:
    `git clone https://github.com/symegac/sirkit.git`
1.  Go to project folder:
    `cd sirkit`
1.  Create virtual environment:
    `py -m venv .venv`
1.  Activate virtual environment:
    `. .venv/Scripts/activate`
1.  Install sirkit:
    `pip install -e .`
1.  Test by running example file:
    `py example.py`

Expected output from `example.py`:
<img src="/example.png">
```
0 + 0 + 0 = 0c0
1 + 1 + 1 = 1c1
0 + 0 + 1 = 1c0
1 + 1 + 0 = 0c1
0 + 1 + 1 = 0c1
```