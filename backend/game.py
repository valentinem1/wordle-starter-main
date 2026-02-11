from collections import Counter
from models import LetterResult
import logging

logger = logging.getLogger("wordle")

def score_guess(guess: str, answer: str):
    """
    Scores a Wordle guess against the answer.
    Returns a list of LetterResult: green, yellow, gray.
    Handles duplicates correctly.

    :param guess: Word guess from user input
    :type guess: str

    :param answer: answer to check guess against
    :type answer: str

    Raises:
        ValueError: if inputs are invalid
    """
    try:
        if not isinstance(guess, str) or not isinstance(answer, str):
            raise ValueError("Guess and answer must be strings")
        
        if len(guess) != len(answer):
            raise ValueError("Guess and answer must be the same length")
        
        if len(guess) == 0:
            raise ValueError("Guess cannot be empty")

        guess = guess.lower()
        answer = answer.lower()
        result = [LetterResult.gray] * len(guess)

        # Count letters in answer
        answer_counts = Counter(answer)

        # First pass: mark greens
        for i, c in enumerate(guess):
            if c == answer[i]:
                result[i] = LetterResult.green
                answer_counts[c] -= 1

        # Second pass: mark yellows
        for i, c in enumerate(guess):
            if result[i] == LetterResult.gray and answer_counts.get(c, 0) > 0:
                result[i] = LetterResult.yellow
                answer_counts[c] -= 1

        # Remaining letters are gray by default
        return result
    except Exception as e:
        logger.exception(f"Scoring failure. Error: {e}")
        raise
