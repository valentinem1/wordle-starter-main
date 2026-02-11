import random
import requests
import logging
logger = logging.getLogger("wordle")

WORDS = {
    5: ["apple", "grape", "chair", "plane"],
    6: ["banana", "castle"],
    7: ["orchard"],
    8: ["computer"],
}


def get_random_word(length: int) -> str:
    """
    Get random word from word dictionary.
    Return word if length is valid, empty string if not.

    :param length: Word length
    :type length: int
    """
    if not length or not isinstance(length, int):
        logger.warning("Length must be a valid integer.")
        return ""
    return random.choice(WORDS[length])


def is_valid_word(word: str) -> bool:
    """
    Checks if a word exists in a dictionary using a public API.
    Returns True if word exists, False if not.
    Raises requests.RequestException on network issues.
    """
    try:
        if not word or not isinstance(word, str):
            return False
        if not word.isalpha():
            return False
        resp = requests.get(f"https://api.dictionaryapi.dev/api/v2/entries/en/{word.lower()}", timeout=5)
        return resp.status_code == 200
    except requests.RequestException as e:
        # Propagate exception to caller for proper handling
        logger.error(f"Dictionary API error: {e}")
        raise
