from sirkit.gate import InputGate, Nand, NullGate, SignalEmitter, UniOutputGate
from sirkit.signal import signal

__all__ = [ "NAND", "NOT", "AND" ]

NAND = Nand

class NOT(Nand):
    def __init__(
        self,
        A: SignalEmitter = NullGate(),
        n: InputGate | None = None
    ) -> None:
        super().__init__(A=A, B=A, n=n)

    def __str__(self) -> str:
        return f"¬{int(self.A.o)} = {int(self.o)}"

class AND(Nand):
    def __init__(
        self,
        A: SignalEmitter = NullGate(),
        B: SignalEmitter = NullGate(),
        n: InputGate | None = None
    ) -> None:
        self._nand = NAND()
        self._not = NOT(self._nand)
        self._nand.n = self._not

        self.A = A
        self.B = B
        self.n = n

    def __str__(self) -> str:
        return f"{int(self.A.o)} ∧ {int(self.B.o)} = {int(self.o)}"

    @property
    def A(self) -> SignalEmitter:
        return self._A

    @A.setter
    def A(self, A: SignalEmitter) -> None:
        self._A = A
        self._nand >>= self.A
        if isinstance(A, UniOutputGate):
            A.n = self

    @property
    def B(self) -> SignalEmitter:
        return self._B

    @B.setter
    def B(self, B: SignalEmitter) -> None:
        self._B = B
        self._nand <<= self.B
        if isinstance(B, UniOutputGate):
            B.n = self

    @property
    def n(self) -> InputGate | None:
        return self._not.n

    @n.setter
    def n(self, n: InputGate | None) -> None:
        self._not.n = n

    @property
    def o(self) -> signal:
        return self._not.o

if __name__ == "__main__":
    pass
