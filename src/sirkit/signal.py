from collections.abc import Generator, Iterator, Sequence
from dataclasses import dataclass, field, InitVar
from typing import overload

__all__ = [ "Signal", "SignalArray" ]

type signal = bool | int

@dataclass
class Signal:
    _value: InitVar[signal] = False
    o: signal = field(init=False)
    _name: InitVar[str] = ''
    name: str | None = field(init=False)

    def __post_init__(self, value: signal, name: str) -> None:
        if isinstance(value, int):
            value = bool(value)
        self.o = value
        self.name = name or None

    def __str__(self) -> str:
        return f"{self.name}: {int(self.o)}"

    def __pos__(self) -> None:
        self.o = True

    def __neg__(self) -> None:
        self.o = False

    def __invert__(self) -> None:
        self.o = not self.o

type SignalArrayKey = int | str | Sequence[int | str] | slice | range | None

@dataclass
class SignalArray:
    default: InitVar[int | Sequence[Signal | str]] = 4
    array: Sequence[Signal] = field(init=False)

    def __post_init__(self, default: int | Sequence[Signal | str]) -> None:
        if isinstance(default, int):
            self.array = tuple(Signal() for _ in range(default))
        elif isinstance(default, Sequence):
            if len(default) < 2:
                raise TypeError(f"A {self.__class__.__name__} must consist of at least 2 Signals")
            if any(not isinstance(source, Signal | str) for source in default):
                raise TypeError(f"Only Signals can make up a {self.__class__.__name__}. Use an int or a sequence of length as default to auto-generate")
            self.array = tuple(Signal(_name=source) if isinstance(source, str) else source for source in default)

    @overload
    def __getitem__(self, source: int | str) -> Signal:
        pass
    @overload
    def __getitem__(self, source: Sequence[int | str] | slice | range | None) -> Iterator[Signal]:
        pass

    def __getitem__(self, source: SignalArrayKey) -> Signal | Iterator[Signal]:
        match source:
            case int():
                if not (0 <= source < len(self)):
                    raise IndexError
                return self.array[source]
            case str():
                for q in self.array:
                    if hasattr(q, "name") and q.name == source:
                        return q
                else:
                    raise KeyError(f"No Signal with name {source} exists in this {self.__class__.__name__}")
            case Sequence():
                return (self[q] for q in source)
            case slice() | range():
                return (self[q] for q in range(source.start or 0, source.stop or len(self), source.step or 1))
            case None:
                return iter(self)
            case _:
                raise TypeError(f"{source.__class__.__name__} is not a valid lookup type for {self.__class__.__name__}")

    def __setitem__(self, source: SignalArrayKey, value: signal) -> None:
        if not isinstance(value, signal.__value__):
            raise TypeError(f"Expected value of type signal, got {value.__class__.__name__}")

        match source:
            case int() | str():
                self[source].o = value
            case Sequence():
                for q in source:
                    self[q].o = value
            case slice() | range():
                for q in range(source.start or 0, source.stop or len(self), source.step or 1):
                    self[q].o = value
            case None:
                for q in self:
                    q.o = value
            case _:
                raise TypeError(f"{source.__class__.__name__} is not a valid lookup type for {self.__class__.__name__}")

    def __pos__(self) -> None:
        for source in self:
            +source

    def __neg__(self) -> None:
        for source in self:
            -source

    def __invert__(self) -> None:
        for source in self:
            ~source

    def on(self, source: SignalArrayKey) -> None:
        self[source] = True

    def off(self, source: SignalArrayKey) -> None:
        self[source] = False

    def toggle(self, source: SignalArrayKey) -> None:
        if isinstance(source, int | str):
            ~self[source]
        else:
            for q in self[source]:
                ~q

    def __str__(self) -> str:
        return ''.join(str(int(q.o)) for q in self.array)

    def __len__(self) -> int:
        return len(self.array)

    def __iter__(self) -> Generator[Signal]:
        yield from self.array

    def __call__(self) -> None:
        print(self)
