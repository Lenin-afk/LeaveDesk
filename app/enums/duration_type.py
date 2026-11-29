from enum import Enum


class DurationType(str, Enum):
    FULL_DAY = "FULL_DAY"
    HALF_DAY = "HALF_DAY"
    HOURS = "HOURS"
