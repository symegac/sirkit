from abc import ABCMeta, abstractmethod
from collections.abc import Generator
from dataclasses import dataclass, field
from typing import Self

from sirkit.gate import InputGate, NullGate, OutputGate, SignalEmitter
from sirkit.signal import signal, Signal

class Word(InputGate, OutputGate, metaclass=ABCMeta):
    @property
    @abstractmethod
    def i(self) -> tuple[signal, ...]:
        raise NotImplementedError

    @property
    def o(self) -> tuple[signal, ...]:
        return self.i

    def __str__(self) -> str:
        return str(int(self))

    def __int__(self) -> int:
        return int(''.join(map(str, map(int, self.i))), 2)

    @abstractmethod
    def __iter__(self) -> Generator[SignalEmitter]:
        raise NotImplementedError

    @classmethod
    @abstractmethod
    def from_int(cls, value: int) -> Self:
        raise NotImplementedError

class Bit:
    ...

class Byte:
    ...

@dataclass
class Nybble(Word):
    A: SignalEmitter = field(default_factory=NullGate)
    B: SignalEmitter = field(default_factory=NullGate)
    C: SignalEmitter = field(default_factory=NullGate)
    D: SignalEmitter = field(default_factory=NullGate)

    @property
    def i(self) -> tuple[signal, signal, signal, signal]:
        return self.A.o, self.B.o, self.C.o, self.D.o

    # TODO
    def __format__(self, format_spec: str) -> str:
        ...
        return str(self)

    def __iter__(self) -> Generator[SignalEmitter]:
        yield from (self.A, self.B, self.C, self.D)

    @classmethod
    def from_int(cls, value: int) -> Self:
        if value > 15:
            value %= 16
        A, r = divmod(value, 8)
        B, r = divmod(r, 4)
        C, r = divmod(r, 2)
        D = r

        return cls(Signal(A), Signal(B), Signal(C), Signal(D))

    @property
    def a(self) -> SignalEmitter:
        return self.A

    @property
    def b(self) -> SignalEmitter:
        return self.B

    @property
    def c(self) -> SignalEmitter:
        return self.C

    @property
    def d(self) -> SignalEmitter:
        return self.D

if __name__ == "__main__":
    pass
