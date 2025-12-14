from sirkit.bcd import bcd
from sirkit.circuit import FullAdder
from sirkit.display import BCDSevenSegmentDecoder, SevenSegmentDisplay, SevenSegmentNumber
from sirkit.signal import SignalArray
from sirkit.word import Nybble

def full_adder_demo() -> None:
    Q = SignalArray(('A', 'B', 'C'))
    A, B, C = Q
    f = FullAdder() ** B >> A << C
    assert f == FullAdder(A, B, C)

    procedure = [ f(), +Q, f(), -Q[0], -Q['B'], f(), ~Q, f(), -A, ~C, f() ]

def display_number(number: int) -> None:
    display = SevenSegmentDisplay(
        SevenSegmentNumber(
            BCDSevenSegmentDecoder(
                *Nybble.from_int(int(n))
            )
        )
        for n in bcd(number)
    )
    display()

def main() -> None:
    display_number(314159265358)
    full_adder_demo()

if __name__ == "__main__":
    main()
