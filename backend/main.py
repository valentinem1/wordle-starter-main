from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from uuid import uuid4
from typing import Dict
import requests
import logging

from models import GameState, GuessResult
from words import get_random_word, is_valid_word
from game import score_guess

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)

logger = logging.getLogger("wordle")

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory store
GAMES: Dict[str, dict] = {}


@app.get("/")
def read_root():
    return {"message": "Wordle API"}


@app.post("/games")
def create_game(word_length: int):
    """
    Create game for given word_length.
    Return the create game_id.
    
    :param word_length
    :type word_length: int

    Raises:
        HTTPException: if word length is not a valid integer
    """
    try:
        if not isinstance(word_length, int) or word_length < 5 or word_length > 8:
            raise HTTPException(400, "Word length must be an integer between 5 and 8")

        game_id = str(uuid4())
        answer = get_random_word(word_length)
        if not answer:
            raise HTTPException(404, "Not word found")

        GAMES[game_id] = {
            "answer": answer,
            "word_length": word_length,
            "max_turns": word_length + 1,
            "guesses": [],
            "status": "playing",
        }

        return {"game_id": game_id}
    except HTTPException:
        raise

    except Exception as e:
        logger.exception(f"Unexpected server error. Error: {e}")
        raise HTTPException(500, "Internal server error")


@app.get("/games/{game_id}")
def get_game(game_id: str):
    """
    Get game for a given game_id.
    Return a GameState class.
    
    :param game_id
    :type game_id: str

    Raises:
        HTTPException: if game is not found
    """
    try:
        game = GAMES.get(game_id)
        if not game:
            raise HTTPException(404, "Game not found")

        return GameState(
            game_id=game_id,
            word_length=game["word_length"],
            max_turns=game["max_turns"],
            guesses=game["guesses"],
            status=game["status"],
        )
    except HTTPException:
        raise

    except Exception as e:
        logger.exception(f"Unexpected server error. Error: {e}")
        raise HTTPException(500, "Internal server error")

@app.post("/games/{game_id}/guess")
def submit_guess(game_id: str, guess: str):
    """
    Submit a guess for a given game_id and guess string.
    Return a game dict.
    
    :param game_id
    :type game_id: str

    :param guess
    :type guess: str

    Raises:
        HTTPException: if game not found, guess is not valid, guess submitted after game ended, or external dictionary API failed.
    """
    try:
        if not game_id or not isinstance(game_id, str):
            logger.warning("Game ID must be a non-empty string")
            raise HTTPException(400, "Invalid game ID")

        game = GAMES.get(game_id)
        if not game:
            logger.warning(f"Game not found: {game_id}")
            raise HTTPException(404, "Game not found")

        guess = guess.lower().strip()

        if not guess.isalpha():
            logger.info(f"Invalid characters in guess: {guess}")
            raise HTTPException(400, "Guess must contain only letters")

        if game["status"] != "playing":
            logger.info(f"Guess submitted after game ended: {game_id}")
            raise HTTPException(400, "Game over")

        if len(guess) != game["word_length"]:
            logger.info(f"Invalid length guess: {guess}")
            raise HTTPException(400, "Invalid length")

        # Dictionary validation
        try:
            if not is_valid_word(guess):
                logger.info(f"Word not in dictionary: {guess}")
                raise HTTPException(400, "Not in word list")
        except Exception as e:
            logger.error(f"Dictionary API failure: {e}")
            raise HTTPException(503, "Dictionary service unavailable")

        result = score_guess(guess, game["answer"])

        game["guesses"].append(GuessResult(guess=guess, result=result))

        if guess == game["answer"]:
            game["status"] = "won"
        elif len(game["guesses"]) >= game["max_turns"]:
            game["status"] = "lost"

        return game["guesses"][-1]

    except HTTPException:
        raise

    except Exception as e:
        logger.exception(f"Unexpected server error. Error: {e}")
        raise HTTPException(500, "Internal server error")
