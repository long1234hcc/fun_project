from __future__ import annotations

import bcrypt


def normalize_answer(answer: str) -> str:
    """
    Normalize input to avoid trivial mismatches.
    Currently trims surrounding whitespace.
    """
    return (answer or "").strip()


def hash_answer(answer: str) -> str:
    """
    Hash the provided answer using bcrypt with a reasonable work factor.
    """
    normalized = normalize_answer(answer)
    hashed = bcrypt.hashpw(normalized.encode("utf-8"), bcrypt.gensalt(rounds=12))
    return hashed.decode("utf-8")


def verify_answer(answer: str, hashed: str) -> bool:
    """
    Verify an answer against the stored bcrypt hash.
    """
    if not hashed:
        return False
    normalized = normalize_answer(answer)
    try:
        return bcrypt.checkpw(normalized.encode("utf-8"), hashed.encode("utf-8"))
    except Exception:
        return False