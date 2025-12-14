from collections.abc import Generator
from typing import Self

from sirkit.gate import (
    And,
    CarryGate,
    DualOutputGate,
    InputGate,
    NullGate,
    Or,
    OutputGate,
    SignalEmitter,
    TriInputGate,
    UniOutputGate,
    Xor,
)
from sirkit.signal import Signal, signal

__all__ = [
    "HalfAdder", "FullAdder",
    "ShiftLeft", "ShiftRight",
    "RotateLeft", "RotateRight"
]

class HalfAdder(CarryGate):
    """
    HalfAdder

    :param A: Input A
    :param B: Input B
    :param s: Sum
    :param c: Carry
    """
    def __init__(
        self,
        A: Signal | OutputGate = NullGate(),
        B: Signal | OutputGate = NullGate(),
        n: InputGate | None = None,
        m: InputGate | None = None
    ) -> None:
        self._and = And()
        self._xor = Xor()
        CarryGate.__init__(self, A=A, B=B, n=n, m=m)

    def __str__(self) -> str:
        return f"{int(self.A.o)} + {int(self.B.o)} = {int(self.s.o)}c{int(self.c.o)}"

    @property
    def A(self) -> Signal | OutputGate:
        return self._A

    @A.setter
    def A(self, A: Signal | OutputGate) -> None:
        self._A = A
        self._and >>= self.A
        self._xor >>= self.A
        if isinstance(A, UniOutputGate):
            A.n = self

    @property
    def B(self) -> Signal | OutputGate:
        return self._B

    @B.setter
    def B(self, B: Signal | OutputGate) -> None:
        self._B = B
        self._and <<= self.B
        self._xor <<= self.B
        if isinstance(B, UniOutputGate):
            B.n = self

    @property
    def s(self) -> Xor:
        return self._xor

    @property
    def c(self) -> And:
        return self._and

class FullAdder(HalfAdder, TriInputGate, DualOutputGate):
    """
    FullAdder

    :param A: Input A
    :param B: Input B
    :param C: Input C
    :param s: Sum (Output)
    :param c: Carry (Output)
    """
    def __init__(
        self,
        A: Signal | OutputGate = NullGate(),
        B: Signal | OutputGate = NullGate(),
        C: Signal | OutputGate = NullGate(),
        n: InputGate | None = None,
        m: InputGate | None = None
    ) -> None:
        self._ha1 = HalfAdder()
        self._ha2 = HalfAdder() << self._ha1.s
        self._or = Or(self._ha2.c, self._ha1.c)

        TriInputGate.__init__(self, A=A, B=B, C=C)
        DualOutputGate.__init__(self, n=n, m=m)

    def __str__(self) -> str:
        return f"{int(self.A.o)} + {int(self.B.o)} + {int(self.C.o)} = {int(self.s.o)}c{int(self.c.o)}"

    @property
    def A(self) -> Signal | OutputGate:
        return self._A

    @A.setter
    def A(self, A: Signal | OutputGate) -> None:
        self._A = A
        self._ha1 >>= self.A
        if isinstance(A, UniOutputGate):
            A.n = self

    @property
    def B(self) -> Signal | OutputGate:
        return self._B

    @B.setter
    def B(self, B: Signal | OutputGate) -> None:
        self._B = B
        self._ha1 <<= self.B
        if isinstance(B, OutputGate):
            B.n = self

    @property
    def C(self) -> Signal | OutputGate:
        return self._C

    @C.setter
    def C(self, C: Signal | OutputGate) -> None:
        self._C = C
        self._ha2 >>= self.C
        if isinstance(C, UniOutputGate):
            C.n = self

    @property
    def s(self) -> Xor:
        return self._ha2.s

    @property
    def c(self) -> Or:
        return self._or

class ShiftLeft:
    ...

class ShiftRight:
    ...

class RotateLeft:
    ...

class RotateRight:
    ...

if __name__ == "__main__":
    pass
