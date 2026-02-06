"""NikkAI — Credibility verification engine for Solana meme coin narratives."""

__version__ = "0.2.1"
__author__ = "nikkaidev"

from nikkai.engine import NikkEngine
from nikkai.models import (
    TokenRecord,
    VerifiedReport,
    VerifyStatus,
    classify_verify,
)

__all__ = [
    "NikkEngine",
    "TokenRecord",
    "VerifiedReport",
    "VerifyStatus",
    "classify_verify",
]
