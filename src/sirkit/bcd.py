from collections.abc import Generator, Iterable, Iterator
from math import floor, log10
# from numbers import Integral
from typing import Self

# TODO: BCD circuit built of gates instead of python arithmetic
class BCD:
    pass

# TODO: Inherit from numbers.Integral
class bcd:
    def __init__(self, value: int | Iterable[int]) -> None:
        if isinstance(value, int):
            self.value = self.int_to_tuple(value)
        elif isinstance(value, Iterable):
            if not isinstance(value, tuple):
                value = tuple(value)
            if any(not isinstance(n, int) for n in value):
                raise TypeError("All values in iterable must be an integer")
            if any(n < 0 for n in value):
                raise ValueError("All integers in iterable must be positive")
            self.value = value
        else:
            raise TypeError("Value must be a positive integer or an iterable of positive integers")

    def __str__(self) -> str:
        return ''.join(str(n) for n in self.value).lstrip('0')

    def __add__(self, other: int | Self) -> Self:
        if not isinstance(other, bcd):
            try:
                other = self.__class__(other)
            except TypeError | ValueError as e:
                raise ArithmeticError(f"\n  {e.__class__.__name__}: {e}")
        carry = 0
        length = max(len(self), len(other))
        result = [0 for _ in range(length + 1)]
        for i in range(-1, -length - 1, -1):
            summed = self[i] + other[i] + carry
            carry, summed = divmod(summed, 10)
            result[i] = summed
        return self.__class__(result)

    def __len__(self) -> int:
        return len(self.value)

    def __iter__(self) -> Generator[int]:
        yield from self.value

    def __reversed__(self) -> Iterator[int]:
        return reversed(self.value)

    def __getitem__(self, index: int) -> int:
        try:
            return self.value[index]
        except IndexError:
            return 0

    @staticmethod
    def int_to_tuple(num: int) -> tuple[int, ...]:
        if 0 <= num < 10:
            return num,
        else:
            log = floor(log10(num))
            result: list[int] = []
            r = num
            for i in range(log, 0, -1):
                q, r = divmod(r, 10**i)
                result.append(q)
            result.append(r)

            return tuple(result)

if __name__ == "__main__":
    pass
