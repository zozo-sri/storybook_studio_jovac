from typing import Literal
from pydantic import BaseModel, Field, field_validator
from .catalog import THEMES, MORALS, INTERESTS, COLORS, STYLES

class StoryRequest(BaseModel):
    name: str = Field(min_length=1, max_length=30)
    age: int = Field(ge=3, le=12)
    theme: str = 'Adventure'
    moral: str = 'Kindness'
    interests: list[str] = Field(default_factory=lambda: ['Drawing'], min_length=1, max_length=3)
    color: str = 'Purple'
    style: str = 'Paper cut'
    pages: Literal[4, 6, 8] = 6
    mode: Literal['offline', 'auto', 'ai'] = 'offline'
    ai_images: bool = False
    language: Literal['English', 'Spanish'] = 'English'
    consent: bool = False

    @field_validator('name')
    @classmethod
    def clean_name(cls, value):
        value = ' '.join(value.split())
        if not value or not all(c.isalpha() or c in " -'" for c in value) or not value.isascii():
            raise ValueError('Use a nickname with English letters, spaces, apostrophes or hyphens.')
        return value

    @field_validator('theme', 'moral', 'color', 'style')
    @classmethod
    def choices(cls, value, info):
        options = {'theme': THEMES, 'moral': MORALS, 'color': COLORS, 'style': STYLES}
        if value not in options[info.field_name]:
            raise ValueError('Choose one of the available options.')
        return value

    @field_validator('interests')
    @classmethod
    def interest_choices(cls, value):
        if any(v not in INTERESTS for v in value) or len(set(value)) != len(value):
            raise ValueError('Choose unique interests from the available options.')
        return value
