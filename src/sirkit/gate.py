from abc import ABCMeta, abstractmethod
from dataclasses import dataclass, field
from typing import Self

from sirkit.signal import signal, Signal

__all__ = [
    "Buffer", "Not",
    "And", "Or", "Xor", "Imply",
    "Nand", "Nor", "Xnor", "Nimply"
]

@property
def NotImplementedField(self):
    raise NotImplementedError

@NotImplementedField.setter
def NotImplementedField(self):
    raise NotImplementedError

class GateBaseClass(metaclass=ABCMeta):
    @abstractmethod
    def __str__(self) -> str:
        raise NotImplementedError

    def __call__(self) -> None:
        print(self)

class OutputGate(GateBaseClass):
    n = NotImplementedField

    @property
    @abstractmethod
    def o(self) -> signal:
        raise NotImplementedError

    @abstractmethod
    def __int__(self) -> int:
        raise NotImplementedError

    @abstractmethod
    def __format__(self, format_spec: str) -> str:
        raise NotImplementedError

type SignalEmitter = Signal | OutputGate

class InputGate(GateBaseClass):
    @property
    @abstractmethod
    def i(self) -> signal:
        raise NotImplementedError

    def connect(self, entry_point: str, signal_source: SignalEmitter) -> Self:
        if isinstance(signal_source, SignalEmitter.__value__):
            setattr(self, entry_point, signal_source)
        if not isinstance(signal_source, Signal):
            signal_source.n = self

        return self

@dataclass
class UniOutputGate(OutputGate):
    n: InputGate | None = None

    def __int__(self) -> int:
        return int(self.o)

    def __format__(self, format_spec: str) -> str:
        return int(self).__format__(format_spec)

@dataclass
class DualOutputGate(UniOutputGate):
    m: InputGate | None = None

    @property
    @abstractmethod
    def s(self) -> OutputGate:
        raise NotImplementedError

    @property
    @abstractmethod
    def c(self) -> OutputGate:
        raise NotImplementedError

    @property
    def o(self) -> tuple[signal, signal]:
        return self.s.o, self.c.o

    def __int__(self) -> int:
        return sum((int(self.s.o), int(self.c.o)))

@dataclass
class NullGate(UniOutputGate):
    def __str__(self) -> str:
        return f"∅ = {int(self.o)}"

    @property
    def o(self) -> signal:
        return False

@dataclass
class UniInputGate(InputGate):
    A: SignalEmitter = field(default_factory=NullGate)

    def __post_init__(self) -> None:
        if isinstance(self.A, NullGate):
            self.A.n = self

    def __rshift__(self, other: SignalEmitter) -> Self:
        return self.connect('A', other)

    @property
    def i(self) -> signal:
        return self.A.o

@dataclass
class DualInputGate(UniInputGate):
    B: SignalEmitter = field(default_factory=NullGate)

    def __post_init__(self) -> None:
        if isinstance(self.A, NullGate):
            self.A.n = self
        if isinstance(self.B, NullGate):
            self.B.n = self

    def __lshift__(self, other: SignalEmitter) -> Self:
        return self.connect('B', other)

    @property
    def i(self) -> tuple[signal, signal]:
        return self.A.o, self.B.o

@dataclass
class TriInputGate(DualInputGate):
    C: SignalEmitter = field(default_factory=NullGate)

    def __post_init__(self) -> None:
        if isinstance(self.A, NullGate):
            self.A.n = self
        if isinstance(self.B, NullGate):
            self.B.n = self
        if isinstance(self.C, NullGate):
            self.C.n = self

    def __pow__(self, other: SignalEmitter) -> Self:
        return self.connect('B', other)

    def __lshift__(self, other: SignalEmitter) -> Self:
        return self.connect('C', other)

    @property
    def i(self) -> tuple[signal, signal, signal]:
        return self.A.o, self.B.o, self.C.o

@dataclass
class Gate(OutputGate, InputGate):
    @property
    @abstractmethod
    def io(self) -> tuple[signal, signal]:
        raise NotImplementedError

@dataclass
class BasicGate(UniOutputGate, DualInputGate, Gate):
    @property
    def io(self) -> tuple[tuple[signal, signal], signal]:
        return self.i, self.o

@dataclass
class UniGate(UniOutputGate, UniInputGate, Gate):
    @property
    def io(self) -> tuple[signal, signal]:
        return self.i, self.o

@dataclass
class CarryGate(DualOutputGate, DualInputGate, Gate):
    @property
    def io(self) -> tuple[tuple[signal, signal], tuple[signal, signal]]:
        return self.i, self.o

@dataclass
class Buffer(UniGate):
    """Buffer"""
    def __str__(self) -> str:
        return f"{int(self.A.o)} = {int(self.o)}"

    @property
    def o(self) -> signal:
        return self.A.o

@dataclass
class Not(UniGate):
    """Inverter"""
    def __str__(self) -> str:
        return f"¬{int(self.A.o)} = {int(self.o)}"

    @property
    def o(self) -> signal:
        return not self.A.o

@dataclass
class MultiGate:
    in_gate: UniGate | BasicGate
    out_gate: UniGate | BasicGate

    def __post_init__(self) -> None:
        self.out_gate >>= self.in_gate

    @property
    def o(self) -> signal:
        return self.out_gate.o

@dataclass
class DualMultiGate:
    in_gate_A: UniGate | BasicGate
    in_gate_B: UniGate | BasicGate
    out_gate: BasicGate

    def __post_init__(self) -> None:
        # self.out_gate >> self.in_gate_A << self.in_gate_B
        self.out_gate >>= self.in_gate_A
        self.out_gate <<= self.in_gate_B

    @property
    def o(self) -> signal:
        return self.out_gate.o

@dataclass
class InvertedGate(Not, BasicGate):
    def __init__(
        self,
        gate: BasicGate,
        A: SignalEmitter = NullGate(),
        B: SignalEmitter = NullGate(),
        n: InputGate | None = None
    ) -> None:
        self._gate = gate
        self._not = Not()
        self._not >>= self._gate

        self.A = A
        self.B = B
        self.n = n

    @property
    def A(self) -> SignalEmitter:
        return self._gate.A

    @A.setter
    def A(self, A: SignalEmitter) -> None:
        self._gate.A = A

    @property
    def B(self) -> SignalEmitter:
        return self._gate.B

    @B.setter
    def B(self, B: SignalEmitter) -> None:
        self._gate.B = B

    @property
    def n(self) -> InputGate | None:
        return self._not.n

    @n.setter
    def n(self, n: InputGate | None) -> None:
        self._not.n = n

    @property
    def o(self) -> signal:
        return self._not.o

class And(BasicGate):
    @property
    def o(self) -> signal:
        return self.A.o and self.B.o

    def __str__(self) -> str:
        return f"{int(self.A.o)} ∧ {int(self.B.o)} = {int(self.o)}"

    def __invert__(self) -> InvertedGate:
        return Nand(self.A, self.B, self.n)

class Or(BasicGate):
    @property
    def o(self) -> signal:
        return self.A.o or self.B.o

    def __str__(self) -> str:
        return f"{int(self.A.o)} ∨ {int(self.B.o)} = {int(self.o)}"

    def __invert__(self) -> InvertedGate:
        return Nor(self.A, self.B, self.n)

class Xor(BasicGate):
    @property
    def o(self) -> signal:
        return self.A.o ^ self.B.o

    def __str__(self) -> str:
        return f"{int(self.A.o)} ⊕ {int(self.B.o)} = {int(self.o)}"

    def __invert__(self) -> InvertedGate:
        return Xnor(self.A, self.B, self.n)

class Imply(BasicGate):
    @property
    def o(self) -> signal:
        return not self.A.o or self.B.o

    def __str__(self) -> str:
        return f"{int(self.A.o)} → {int(self.B.o)} = {int(self.o)}"

    def __invert__(self) -> InvertedGate:
        return Nimply(self.A, self.B, self.n)

class Nand(InvertedGate, And):
    def __init__(
        self,
        A: SignalEmitter = NullGate(),
        B: SignalEmitter = NullGate(),
        n: InputGate | None = None
    ) -> None:
        super().__init__(And(), A, B, n)

    def __str__(self) -> str:
        return f"{int(self.A.o)} ⊼ {int(self.B.o)} = {int(self.o)}"

    def __invert__(self) -> And:
        return And(self.A, self.B, self.n)

class Nor(InvertedGate, Or):
    def __init__(
        self,
        A: SignalEmitter = NullGate(),
        B: SignalEmitter = NullGate(),
        n: InputGate | None = None
    ) -> None:
        super().__init__(Or(), A, B, n)

    def __str__(self) -> str:
        return f"{int(self.A.o)} ⊽ {int(self.B.o)} = {int(self.o)}"

    def __invert__(self) -> Or:
        return Or(self.A, self.B, self.n)

class Xnor(InvertedGate, Xor):
    def __init__(
        self,
        A: SignalEmitter = NullGate(),
        B: SignalEmitter = NullGate(),
        n: InputGate | None = None
    ) -> None:
        super().__init__(Xor(), A, B, n)

    def __str__(self) -> str:
        return f"{int(self.A.o)} ⊙ {int(self.B.o)} = {int(self.o)}"

    def __invert__(self) -> Xor:
        return Xor(self.A, self.B, self.n)

class Nimply(InvertedGate, Imply):
    def __init__(
        self,
        A: SignalEmitter = NullGate(),
        B: SignalEmitter = NullGate(),
        n: InputGate | None = None
    ) -> None:
        super().__init__(Imply(), A, B, n)

    def __str__(self) -> str:
        return f"{int(self.A.o)} ↛ {int(self.B.o)} = {int(self.o)}"

    def __invert__(self) -> Imply:
        return Imply(self.A, self.B, self.n)
