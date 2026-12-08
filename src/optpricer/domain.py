from dataclasses import dataclass
from enum import Enum


class OptionType(str, Enum):
    CALL = "call"
    PUT = "put"


@dataclass(frozen=True)
class OptionInput:
    S: float
    K: float
    T: float
    r: float
    sigma: float
    option_type: OptionType
