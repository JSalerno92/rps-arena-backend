from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum
from uuid import UUID


class Gender(StrEnum):
    MALE = "male"
    FEMALE = "female"
    OTHER = "other"
    UNSPECIFIED = "unspecified"


AVATARS = (
    "👶",
    "👶🏻",
    "👶🏿",
    "🧒",
    "🧒🏼",
    "🧒🏾",
    "👩",
    "👨",
    "🧑",
    "👩🏻",
    "👨🏽",
    "🧑🏿",
    "👩‍🦰",
    "👨‍🦱",
    "🧑‍🦲",
    "👩‍🦳",
    "👨🏿‍🦲",
    "👵",
    "👴",
    "🧓",
    "👵🏼",
    "👴🏾",
)


@dataclass(frozen=True)
class Avatar:
    id: str
    emoji: str
    label: str


AVATAR_CATALOG = tuple(
    Avatar("u-" + "-".join(f"{ord(char):x}" for char in emoji), emoji, label)
    for emoji, label in zip(
        AVATARS,
        (
            "Baby",
            "Baby, light skin",
            "Baby, dark skin",
            "Child",
            "Child, medium-light skin",
            "Child, medium-dark skin",
            "Woman",
            "Man",
            "Adult",
            "Woman, light skin",
            "Man, medium skin",
            "Adult, dark skin",
            "Woman, red hair",
            "Man, curly hair",
            "Adult, bald",
            "Woman, white hair",
            "Man, bald, dark skin",
            "Older woman",
            "Older man",
            "Older adult",
            "Older woman, medium-light skin",
            "Older man, medium-dark skin",
        ),
        strict=True,
    )
)


def validate_name(value: str) -> str:
    value = value.strip()
    if not 1 <= len(value) <= 50:
        raise ValueError("Name must contain 1 to 50 characters")
    return value


def validate_avatar(value: str) -> str:
    if value not in AVATARS:
        raise ValueError("Avatar is not in the catalog")
    return value


@dataclass(frozen=True)
class Player:
    id: UUID
    name: str
    gender: Gender
    avatar: str
    created_at: datetime
    updated_at: datetime
