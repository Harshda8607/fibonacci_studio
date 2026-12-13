"""
fibonacci.py
------------
Reusable Fibonacci logic for Fibonacci Studio (no Streamlit code in here).

Definition
    F(0) = 0, F(1) = 1, F(n) = F(n-1) + F(n-2)

What does the input mean?
    The input ``n`` is the INDEX of the last Fibonacci number to generate.
    The sequence is F(0) ... F(n), so it always has ``n + 1`` elements.

        n = 0  -> [0]
        n = 5  -> [0, 1, 1, 2, 3, 5]
"""

import math
import re

# Safety cap so a typo (e.g. 99999999) cannot freeze the application.
MAX_INDEX = 10_000

# The golden ratio: consecutive Fibonacci numbers get closer and closer to it.
GOLDEN_RATIO = (1 + math.sqrt(5)) / 2

# ASCII-only patterns (re.ASCII) so look-alike Unicode digits are rejected.
_INTEGER_PATTERN = re.compile(r"[+-]?\d+", re.ASCII)
_DECIMAL_PATTERN = re.compile(r"[+-]?(\d+\.\d*|\.\d+)", re.ASCII)

MSG_EMPTY = "Please enter a Fibonacci index."
MSG_INVALID = "Please enter a valid integer."
MSG_NEGATIVE = "Negative values are not allowed."
MSG_DECIMAL = "Decimal values are not allowed. Please enter a whole number."
MSG_TOO_LARGE = f"Index is too large. Please enter a value up to {MAX_INDEX:,}."


def parse_index(raw):
    """Convert what the user typed into a valid index.

    Args:
        raw: text from the input box (an ``int`` is also accepted).

    Returns:
        int: a valid index between 0 and MAX_INDEX.

    Raises:
        ValueError: with a user-friendly message for empty input, letters or
        symbols, decimals, negative numbers and values that are too large.
    """
    if isinstance(raw, bool):
        raise ValueError(MSG_INVALID)
    if isinstance(raw, int):
        raw = str(raw)
    if raw is None:
        raise ValueError(MSG_EMPTY)
    if not isinstance(raw, str):
        raise ValueError(MSG_INVALID)

    text = raw.strip()
    if not text:
        raise ValueError(MSG_EMPTY)
    if _DECIMAL_PATTERN.fullmatch(text):
        raise ValueError(MSG_DECIMAL)
    if not _INTEGER_PATTERN.fullmatch(text):
        raise ValueError(MSG_INVALID)

    # Very long digit strings are judged by length, because converting them
    # with int() can itself fail on huge numbers.
    digits = text.lstrip("+-").lstrip("0") or "0"
    if len(digits) > 18:
        raise ValueError(MSG_NEGATIVE if text.startswith("-") else MSG_TOO_LARGE)

    value = int(text)
    if value < 0:
        raise ValueError(MSG_NEGATIVE)
    if value > MAX_INDEX:
        raise ValueError(MSG_TOO_LARGE)
    return value


def validate_index(n):
    """Check an already-parsed value (used by ``generate_fibonacci``).

    Raises:
        TypeError:  if ``n`` is not an int (str, float, None and bool are rejected).
        ValueError: if ``n`` is negative or above MAX_INDEX.
    """
    if isinstance(n, bool) or not isinstance(n, int):
        raise TypeError(f"Index must be an integer, got {type(n).__name__} ({n!r}).")
    if n < 0:
        raise ValueError(MSG_NEGATIVE)
    if n > MAX_INDEX:
        raise ValueError(MSG_TOO_LARGE)


def generate_fibonacci(n):
    """Return the exact list [F(0), F(1), ..., F(n)].

    Iterative bottom-up algorithm: every new term is the sum of the last two
    terms. Python integers have unlimited precision, so every value is exact
    (no floating-point errors).

    Time: O(n) additions.  Space: O(n) stored numbers.
    """
    validate_index(n)

    sequence = [0]                  # F(0)
    if n == 0:
        return sequence

    sequence.append(1)              # F(1)
    for _ in range(2, n + 1):       # F(2) ... F(n)
        sequence.append(sequence[-1] + sequence[-2])
    return sequence


def build_result(n):
    """Generate a sequence and return a structured dictionary.

    This function never raises: problems are reported in the dictionary, so
    the app cannot crash on bad input.
    """
    result = {
        "input": n,
        "sequence": [],
        "count": 0,
        "final_number": None,
        "status": "SUCCESS",
        "error": None,
    }
    try:
        sequence = generate_fibonacci(n)
    except (TypeError, ValueError) as error:
        result["status"] = "FAILED"
        result["error"] = str(error)
        return result

    result["sequence"] = sequence
    result["count"] = len(sequence)
    result["final_number"] = sequence[-1]
    return result


def consecutive_ratios(sequence):
    """Return [F(2)/F(1), F(3)/F(2), ...] - these approach the golden ratio.

    ``int / int`` in Python is exact even for huge integers, so this also
    works for F(10000).
    """
    return [sequence[k] / sequence[k - 1] for k in range(2, len(sequence))]
