from dataclasses import dataclass
from enum import StrEnum, auto
from functools import lru_cache

from httpx import URL


@dataclass(frozen=True, slots=True)
class BookData:
    id: int
    title: str
    level: Level

    @property
    def url(self) -> URL:
        return URL(f"https://tadoku.org/japanese/book/{self.id}/")


class Level(StrEnum):
    START = auto()
    ZERO = auto()
    ONE = auto()
    TWO = auto()
    THREE = auto()
    FOUR = auto()
    FIVE = auto()

    @classmethod
    def from_tadoku(cls, tadoku_level: str) -> Level:
        """
        Parse a level from Tadoku's representation.

        :param tadoku_level: The Tadoku version of the level.
        :return: The corresponding Level.
        """

        match tadoku_level:
            case "l-start":
                return cls.START
            case "l0":
                return cls.ZERO
            case "l1":
                return cls.ONE
            case "l2":
                return cls.TWO
            case "l3":
                return cls.THREE
            case "l4":
                return cls.FOUR
            case "l5":
                return cls.FIVE
            case _:
                raise ValueError(
                    f"Invalid Tadoku level '{tadoku_level}'. Expected one of: l-start, l0, l1, l2, l3, l4, l5"
                )

    @classmethod
    @lru_cache(maxsize=1)
    def _members(cls) -> tuple[Level, ...]:
        return tuple(cls)

    def _compare(self, other: str) -> int:
        """
        Compute the difference between self and other.

        :param other: The string to compare to.
        :return: The numerical difference between levels or NotImplemented if the value is not a valid Level.
        """
        try:
            other_level = Level(other)
        except ValueError:
            return NotImplemented

        members = list(Level)
        return members.index(self) - members.index(other_level)

    def __lt__(self, value: str) -> bool:
        diff = self._compare(value)
        return diff < 0 if diff is not NotImplemented else NotImplemented

    def __le__(self, value: str) -> bool:
        diff = self._compare(value)
        return diff <= 0 if diff is not NotImplemented else NotImplemented

    def __gt__(self, value: str) -> bool:
        diff = self._compare(value)
        return diff > 0 if diff is not NotImplemented else NotImplemented

    def __ge__(self, value: str) -> bool:
        diff = self._compare(value)
        return diff >= 0 if diff is not NotImplemented else NotImplemented
