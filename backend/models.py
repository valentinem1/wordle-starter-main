from pydantic import BaseModel
from typing import List
from enum import Enum


class LetterResult(str, Enum):
    green = "green"
    yellow = "yellow"
    gray = "gray"


class GuessResult(BaseModel):
    guess: str
    result: List[LetterResult]


class GameState(BaseModel):
    game_id: str
    word_length: int
    max_turns: int
    guesses: List[GuessResult]
    status: str  # playing | won | lost
