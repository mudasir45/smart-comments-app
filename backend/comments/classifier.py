"""
Comment classification module for Smart Comments system.

This module provides rule-based classification to determine if comments
need moderation review. The design is modular to allow easy integration
of ML models in the future.

"""

import re
from typing import TypedDict

# Classification thresholds
CONFIDENCE_THRESHOLD = 0.6
CAPS_THRESHOLD = 0.5
LINK_COUNT_THRESHOLD = 3
REPEAT_CHAR_THRESHOLD = 4
MAX_TEXT_LENGTH = 10000


class ClassificationResult(TypedDict):
    """
    Result of comment classification.

    Attributes:
        label: 'safe' or 'needs_review'
        confidence: Float between 0.0 and 1.0 indicating classification confidence
        reason: Human-readable explanation of why the comment was classified this way
    """

    label: str
    confidence: float
    reason: str


OFFENSIVE_WORDS = {
    "damn",
    "hell",
    "fuck",
    "shit",
    "bitch",
    "cunt",
    "asshole",
    "pussy",
    "dick",
    "cock",
    "cum",
}

# Suspicious patterns (spam, scams, etc.)
SPAM_KEYWORDS = {
    "viagra",
    "cialis",
    "pharmacy",
    "click here",
    "limited time",
    "act now",
    "guaranteed",
    "free money",
    "work from home",
    "make money fast",
    "no credit check",
    "get rich quick",
}

# URL pattern for detecting links
URL_PATTERN = re.compile(
    r"http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+",
    re.IGNORECASE,
)


def _check_offensive_words(text: str) -> tuple[float, list[str]]:
    """
    Check for offensive/profanity words.

    Returns:
        Tuple of (confidence_score, reasons)
    """
    text_lower = text.lower()
    found_words = []

    for word in OFFENSIVE_WORDS:
        if word in text_lower:
            found_words.append(word)

    if found_words:
        # Each offensive word adds to confidence
        score = min(0.3 * len(found_words), 0.8)
        reason = f"Contains offensive language: {', '.join(found_words[:3])}"
        return score, [reason]

    return 0.0, []


def _check_excessive_caps(text: str) -> tuple[float, list[str]]:
    """
    Check if text has excessive capitalization (>50% uppercase).

    Returns:
        Tuple of (confidence_score, reasons)
    """
    if not text:
        return 0.0, []

    # Count only alphabetic characters
    letters = [c for c in text if c.isalpha()]
    if not letters:
        return 0.0, []

    uppercase_count = sum(1 for c in letters if c.isupper())
    caps_ratio = uppercase_count / len(letters)

    if caps_ratio > CAPS_THRESHOLD:
        score = min((caps_ratio - CAPS_THRESHOLD) * 2, 0.5)
        reason = f"Excessive capitalization ({caps_ratio:.0%} uppercase)"
        return score, [reason]

    return 0.0, []


def _check_spam_keywords(text: str) -> tuple[float, list[str]]:
    """
    Check for spam/scam keywords.

    Returns:
        Tuple of (confidence_score, reasons)
    """
    text_lower = text.lower()
    found_keywords = []

    for keyword in SPAM_KEYWORDS:
        if keyword in text_lower:
            found_keywords.append(keyword)

    if found_keywords:
        # Multiple spam keywords increase confidence
        score = min(0.2 * len(found_keywords), 0.7)
        reason = f"Contains spam keywords: {', '.join(found_keywords[:3])}"
        return score, [reason]

    return 0.0, []


def _check_repeated_characters(text: str) -> tuple[float, list[str]]:
    """
    Check for repeated characters (e.g., "aaaaa" or "!!!!!").

    Returns:
        Tuple of (confidence_score, reasons)
    """
    if len(text) < REPEAT_CHAR_THRESHOLD:
        return 0.0, []

    # Find sequences of 4+ repeated characters
    pattern = re.compile(r"(.)\1{" + str(REPEAT_CHAR_THRESHOLD - 1) + r",}")
    matches = pattern.findall(text)

    if matches:
        score = 0.3
        reason = "Contains repeated character patterns (possible spam)"
        return score, [reason]

    return 0.0, []


def _check_excessive_links(text: str) -> tuple[float, list[str]]:
    """
    Check for excessive number of URLs/links.

    Returns:
        Tuple of (confidence_score, reasons)
    """
    links = URL_PATTERN.findall(text)
    link_count = len(links)

    if link_count > LINK_COUNT_THRESHOLD:
        score = min(0.2 * link_count, 0.6)
        reason = f"Contains {link_count} links (spam indicator)"
        return score, [reason]

    return 0.0, []


def classify_comment(text: str) -> ClassificationResult:
    """
    Classify a comment as 'safe' or 'needs_review' using rule-based logic.

    This function applies multiple detection rules and combines their
    confidence scores. If the total confidence exceeds the threshold,
    the comment is flagged for review.

    Args:
        text: The comment text to classify

    Returns:
        ClassificationResult with label, confidence, and reason

    Edge cases handled:
        - Empty or whitespace-only text: returns 'safe' with 0.0 confidence
        - Very long text: truncated to MAX_TEXT_LENGTH for processing
        - Special characters: handled by regex patterns
    """
    if not text or not text.strip():
        return ClassificationResult(
            label="safe", confidence=0.0, reason="Empty comment"
        )

    # Truncate very long text to prevent processing issues
    original_length = len(text)
    if len(text) > MAX_TEXT_LENGTH:
        text = text[:MAX_TEXT_LENGTH]

    total_confidence = 0.0
    reasons = []

    score, rule_reasons = _check_offensive_words(text)
    total_confidence += score
    reasons.extend(rule_reasons)

    score, rule_reasons = _check_excessive_caps(text)
    total_confidence += score
    reasons.extend(rule_reasons)

    score, rule_reasons = _check_spam_keywords(text)
    total_confidence += score
    reasons.extend(rule_reasons)

    score, rule_reasons = _check_repeated_characters(text)
    total_confidence += score
    reasons.extend(rule_reasons)

    score, rule_reasons = _check_excessive_links(text)
    total_confidence += score
    reasons.extend(rule_reasons)

    total_confidence = min(total_confidence, 1.0)

    if total_confidence >= CONFIDENCE_THRESHOLD:
        label = "needs_review"
        reason = (
            " | ".join(reasons) if reasons else "Multiple suspicious patterns detected"
        )
    else:
        label = "safe"
        reason = (
            "No suspicious patterns detected"
            if not reasons
            else "Minor concerns, below threshold"
        )

    if original_length > MAX_TEXT_LENGTH:
        reason += f" (analyzed first {MAX_TEXT_LENGTH} characters)"

    return ClassificationResult(label=label, confidence=total_confidence, reason=reason)
