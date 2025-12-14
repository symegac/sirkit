from abc import ABCMeta, abstractmethod
from collections.abc import Generator, Iterable, Iterator, Sequence
from dataclasses import dataclass, field, InitVar
from enum import auto, Flag
from typing import Self

from sirkit.gate import And, Not, NullGate, Or, SignalEmitter
from sirkit.signal import signal, SignalArray

class Dir(Flag):
    U = auto()
    R = auto()
    D = auto()
    L = auto()
    _ = 0

    UR = U | R
    UD = U | D
    UL = U | L
    RD = R | D
    RL = R | L
    DL = D | L
    URD = U | R | D
    URL = U | R | L
    UDL = U | D | L
    RDL = R | D | L
    URDL = U | R | D | L

    def __mul__(self, other: signal) -> "Dir":
        if not isinstance(other, signal.__value__):
            raise TypeError
        if not other:
            return self._
        return self

    def __rmul__(self, other: signal) -> "Dir":
        return self.__mul__(other)

STANDARD = {
    Dir.U: '🭭', Dir.UR: '◥', Dir.UD: '🮚', Dir.UL: '◤',
    Dir.R: '🭮', Dir.RD: '◢', Dir.RL: '🮛',
    Dir.D: '🭯', Dir.DL: '◣',
    Dir.L: '🭬',
    Dir.URD: '🭨', Dir.URL: '🭫', Dir.UDL: '🭪',
    Dir.RDL: '🭩', Dir.URDL: '█',
    Dir._: '_'
}

class Display(metaclass=ABCMeta):
    @abstractmethod
    def __str__(self) -> str:
        raise NotImplementedError

    def __call__(self, *args, **kwargs) -> None:
        print(self, end="\n\n")

class Segment(Flag):
    a = auto()
    b = auto()
    c = auto()
    d = auto()
    e = auto()
    f = auto()
    g = auto()
    _ = 0

    ZERO = a | b | c | d | e | f
    ONE = b | c
    TWO = a | b | d | e | g
    THREE = a | b | c | d | g 
    FOUR = b | c | f | g
    FIVE = a | c | d | f | g
    SIX = a | c | d | e | f | g
    SEVEN = a | b | c
    EIGHT = a | b | c | d | e | f | g
    NINE = a | b | c | d | f | g
    DOT = d

    @classmethod
    def from_int(cls, number: int) -> "Segment":
        return {
            0: cls.ZERO,
            1: cls.ONE,
            2: cls.TWO,
            3: cls.THREE,
            4: cls.FOUR,
            5: cls.FIVE,
            6: cls.SIX,
            7: cls.SEVEN,
            8: cls.EIGHT,
            9: cls.NINE,
        }.get(number, cls._)

    @property
    def segments(self) -> tuple[str, ...]:
        return tuple(segment.name for segment in self if segment.name is not None)

    @classmethod
    def get_segments(cls, number: int) -> tuple[str, ...]:
        return cls.from_int(number).segments

@dataclass
class SevenSegmentNumber(Display):
    _sources: InitVar[SignalArray | Iterable[SignalEmitter] | None] = None

    a: SignalEmitter = field(default_factory=NullGate)
    b: SignalEmitter = field(default_factory=NullGate)
    c: SignalEmitter = field(default_factory=NullGate)
    d: SignalEmitter = field(default_factory=NullGate)
    e: SignalEmitter = field(default_factory=NullGate)
    f: SignalEmitter = field(default_factory=NullGate)
    g: SignalEmitter = field(default_factory=NullGate)

    sources: SignalArray = field(default_factory=lambda: SignalArray(['a', 'b', 'c', 'd', 'e', 'f', 'g']))
    style: dict[Dir, str] = field(default_factory=lambda: STANDARD)

    def __post_init__(self, sources) -> None:
        if sources is not None:
            self.sources = sources
        self.connect(self.sources)

    def __iter__(self) -> Iterator[str]:
        segments = (
            (
                Dir.D * self.f.o | Dir.R * self.a.o,
                Dir.URDL * self.a.o, Dir.URDL * self.a.o,
                Dir.L * self.a.o | Dir.D * self.b.o
            ),
            (
                Dir.URDL * self.f.o,
                Dir._, Dir._,
                Dir.URDL * self.b.o
            ),
            (
                Dir.U * self.f.o | Dir.R * self.g.o | Dir.D * self.e.o,
                Dir.URDL * self.g.o, Dir.URDL * self.g.o,
                Dir.U * self.b.o | Dir.L * self.g.o | Dir.D * self.c.o
            ),
            (
                Dir.URDL * self.e.o,
                Dir._, Dir._,
                Dir.URDL * self.c.o
            ),
            (
                Dir.U * self.e.o | Dir.R * self.d.o,
                Dir.URDL * self.d.o, Dir.URDL * self.d.o,
                Dir.L * self.d.o | Dir.U * self.c.o
            ),
        )

        rows = (
            ''.join(
                self.style.get(subsegment, self.style.get(Dir._, ' '))
                for subsegment in segment
            ) for segment in segments
        )

        return rows

    def __str__(self) -> str:
        return '\n'.join(iter(self))

    def __getitem__(self, index: int | str) -> SignalEmitter:
        if isinstance(index, int):
            return getattr(self, "abcdefg"[index])
        elif isinstance(index, str):
            return getattr(self, index)

    def __setitem__(self, index: int | str, value: SignalEmitter) -> None:
        if isinstance(index, int):
            setattr(self, "abcdefg"[index], value)
        elif isinstance(index, str):
            setattr(self, index, value)

    def connect(self, sources: SignalArray | Iterable[SignalEmitter]) -> Self:
        for index, source in enumerate(sources):
            self[index] = source
        return self

@dataclass
class SevenSegmentDisplay(Display):
    default: InitVar[int | Iterable[SevenSegmentNumber]] = 4
    array: Sequence[SevenSegmentNumber] = field(init=False)
    style: dict[Dir, str] = field(default_factory=lambda: STANDARD)
    joiner: str | None = field(default=None, kw_only=True)
    edge: str = field(default="||", kw_only=True)

    def __post_init__(self, default: int | Iterable[SevenSegmentNumber]) -> None:
        if isinstance(default, int):
            self.array = tuple(SevenSegmentNumber(style=self.style) for _ in range(default))
        elif isinstance(default, Iterable):
            self.array = tuple(display for display in default)
            if any(not isinstance(display, SevenSegmentNumber) for display in self.array):
                raise TypeError(
                    f"Only SevenSegmentNumbers can make up a {self.__class__.__name__}. \
                    Use an int or a sequence as default to auto-generate"
                )

    def __str__(self) -> str:
        joiner = self.joiner or self.style.get(Dir._, '')
        return '\n'.join(
            joiner.join((self.edge, joiner.join(row), self.edge))
            for row in zip(*(
                iter(display)
                for display in self.array
            ))
        )

    def __getitem__(self, index: int) -> SevenSegmentNumber:
        return self.array[index]

class BCDSevenSegmentDecoder:
    def __init__(
        self,
        A: SignalEmitter = NullGate(),
        B: SignalEmitter = NullGate(),
        C: SignalEmitter = NullGate(),
        D: SignalEmitter = NullGate()
    ) -> None:
        self._not_B = Not()
        self._not_C = Not()
        self._not_D = Not()

        self._A_C = Or()

        self._BD = And()
        self._B_D = Or()
        self._B_not_C = And() << self._not_C
        self._B_not_D = And() << self._not_D

        self._CD = And()
        self._C_not_D = And() << self._not_D
        self._not_B_C = And() >> self._not_B

        self._B_not_C_D = And(self._BD, self._not_C)
        self._B_not_C_not_D = Or(self._B_not_C, self._B_not_D)
        self._not_B_not_D = And(self._not_B, self._not_D)
        self._not_C_not_D = And(self._not_C, self._not_D)

        self._a = Or(self._A_C, Or(self._BD, self._not_B_not_D))
        self._b = Or(self._CD, Or(self._not_B, self._not_C_not_D))
        self._c = Or(self._B_D, self._not_C)
        self._d = Or(Or(Or(self._B_not_C_D, self._C_not_D), Or(self._not_B_C, self._not_B_not_D)))
        self._e = Or(self._C_not_D, self._not_B_not_D) # alternatively, And(self._not_D, Not(self._B_not_C))
        self._f = Or(Or(self._B_not_C_not_D, self._not_C_not_D))
        self._g = Or(Or(self._B_not_C_not_D, Or(self._not_B_C, self._C_not_D)))

        self.A = A
        self.B = B
        self.C = C
        self.D = D

    def __iter__(self) -> Generator[Or]:
        yield from (self.a, self.b, self.c, self.d, self.e, self.f, self.g)

    @property
    def A(self) -> SignalEmitter:
        return self._A

    @A.setter
    def A(self, A: SignalEmitter) -> None:
        self._A = A
        self._A_C >>= self.A
        self._d <<= self.A
        self._f <<= self.A
        self._g <<= self.A

    @property
    def B(self) -> SignalEmitter:
        return self._B

    @B.setter
    def B(self, B: SignalEmitter) -> None:
        self._B = B
        self._BD >>= self.B
        self._B_D >>= self.B
        self._B_not_C >>= self.B
        self._B_not_D >>= self.B
        self._not_B >>= self.B

    @property
    def C(self) -> SignalEmitter:
        return self._C

    @C.setter
    def C(self, C: SignalEmitter) -> None:
        self._C = C
        self._A_C <<= self.C
        self._CD >>= self.C
        self._C_not_D >>= self.C
        self._not_B_C <<= self.C
        self._not_C >>= self.C

    @property
    def D(self) -> SignalEmitter:
        return self._D

    @D.setter
    def D(self, D: SignalEmitter) -> None:
        self._D = D
        self._BD <<= self.D
        self._B_D <<= self.D
        self._CD <<= self.D
        self._not_D >>= self.D

    @property
    def a(self) -> Or:
        return self._a

    @property
    def b(self) -> Or:
        return self._b

    @property
    def c(self) -> Or:
        return self._c

    @property
    def d(self) -> Or:
        return self._d

    @property
    def e(self) -> Or:
        return self._e

    @property
    def f(self) -> Or:
        return self._f

    @property
    def g(self) -> Or:
        return self._g

if __name__ == "__main__":
    pass
