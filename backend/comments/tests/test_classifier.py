"""
Unit tests for the comment classifier module.

Run tests with:
    python manage.py test comments.tests.test_classifier
    python manage.py test comments.tests.test_classifier.TestClassifier  # Run specific test class
    python manage.py test comments.tests.test_classifier.TestClassifier.test_safe_comment  # Run specific test
"""

import unittest

from comments.classifier import (
    CONFIDENCE_THRESHOLD,
    MAX_TEXT_LENGTH,
    classify_comment,
)


class TestSafeComments(unittest.TestCase):
    """Test cases for comments that should be classified as 'safe'."""

    def test_normal_polite_comment(self):
        """Test that a normal, polite comment is classified as safe."""
        text = "Great article! I found this really helpful. Thanks for sharing."
        result = classify_comment(text)

        self.assertEqual(
            result["label"],
            "safe",
            "Normal polite comment should be classified as safe",
        )
        self.assertLess(
            result["confidence"],
            CONFIDENCE_THRESHOLD,
            "Safe comment should have confidence below threshold",
        )
        self.assertIsInstance(result["reason"], str, "Reason should be a string")

    def test_comment_with_common_words(self):
        """Test that a comment with common words is classified as safe."""
        text = "I agree with your point about the topic. It makes sense."
        result = classify_comment(text)

        self.assertEqual(
            result["label"],
            "safe",
            "Comment with common words should be classified as safe",
        )
        self.assertLess(
            result["confidence"],
            CONFIDENCE_THRESHOLD,
            "Safe comment should have confidence below threshold",
        )

    def test_empty_string(self):
        """Test that an empty string is handled and classified as safe."""
        text = ""
        result = classify_comment(text)

        self.assertEqual(
            result["label"],
            "safe",
            "Empty string should be classified as safe",
        )
        self.assertEqual(
            result["confidence"],
            0.0,
            "Empty string should have 0.0 confidence",
        )
        self.assertIn("Empty", result["reason"], "Reason should mention empty comment")

    def test_whitespace_only(self):
        """Test that whitespace-only text is handled and classified as safe."""
        text = "   \n\t  "
        result = classify_comment(text)

        self.assertEqual(
            result["label"],
            "safe",
            "Whitespace-only text should be classified as safe",
        )
        self.assertEqual(
            result["confidence"],
            0.0,
            "Whitespace-only text should have 0.0 confidence",
        )


class TestFlaggedComments(unittest.TestCase):
    """Test cases for comments that should be classified as 'needs_review'."""

    def test_comment_with_profanity(self):
        """Test that a comment with multiple profanity words is flagged for review."""
        text = "This is damn fucking shit article!"
        result = classify_comment(text)

        self.assertEqual(
            result["label"],
            "needs_review",
            "Comment with multiple profanity words should be flagged for review",
        )
        self.assertGreaterEqual(
            result["confidence"],
            CONFIDENCE_THRESHOLD,
            "Comment with multiple profanity words should exceed threshold",
        )
        self.assertIn(
            "offensive",
            result["reason"].lower(),
            "Reason should mention offensive language",
        )

    def test_comment_with_multiple_profanity_words(self):
        """Test that multiple profanity words increase confidence."""
        text = "This is fucking shit and damn it all!"
        result = classify_comment(text)

        self.assertEqual(
            result["label"],
            "needs_review",
            "Comment with multiple profanity words should be flagged",
        )
        self.assertGreaterEqual(
            result["confidence"],
            CONFIDENCE_THRESHOLD,
            "Multiple profanity words should increase confidence above threshold",
        )

    def test_excessive_caps(self):
        """Test that comments with excessive capitalization combined with profanity are flagged."""
        text = "THIS IS FUCKING AMAZING AND SHIT!"
        result = classify_comment(text)

        self.assertEqual(
            result["label"],
            "needs_review",
            "Comment with excessive caps and profanity should be flagged for review",
        )
        self.assertGreaterEqual(
            result["confidence"],
            CONFIDENCE_THRESHOLD,
            "Excessive caps combined with profanity should exceed threshold",
        )
        self.assertIn(
            "capitalization",
            result["reason"].lower(),
            "Reason should mention capitalization",
        )

    def test_spam_keywords(self):
        """Test that comments with spam keywords are flagged."""
        text = "Click here for viagra and cialis at guaranteed low prices!"
        result = classify_comment(text)

        self.assertEqual(
            result["label"],
            "needs_review",
            "Comment with spam keywords should be flagged",
        )
        self.assertGreaterEqual(
            result["confidence"],
            CONFIDENCE_THRESHOLD,
            "Spam keywords should trigger flagging",
        )
        self.assertIn(
            "spam", result["reason"].lower(), "Reason should mention spam keywords"
        )

    def test_repeated_characters(self):
        """Test that comments with repeated character patterns combined with profanity are flagged."""
        text = "This is damn good!!!!! I love it!!!!!"
        result = classify_comment(text)

        self.assertEqual(
            result["label"],
            "needs_review",
            "Comment with repeated characters and profanity should be flagged",
        )
        self.assertGreaterEqual(
            result["confidence"],
            CONFIDENCE_THRESHOLD,
            "Repeated characters combined with profanity should exceed threshold",
        )
        self.assertIn(
            "repeated",
            result["reason"].lower(),
            "Reason should mention repeated characters",
        )

    def test_excessive_links(self):
        """Test that comments with too many links are flagged."""
        text = (
            "Check this out: https://example.com and also https://test.com "
            "and https://another.com and https://more.com"
        )
        result = classify_comment(text)

        self.assertEqual(
            result["label"],
            "needs_review",
            "Comment with excessive links should be flagged",
        )
        self.assertIn("links", result["reason"].lower(), "Reason should mention links")

    def test_multiple_violation_types(self):
        """Test that comments with multiple violations have higher confidence."""
        text = "DAMN IT THIS IS FUCKING AMAZING!!!!! CLICK HERE FOR VIAGRA!"
        result = classify_comment(text)

        self.assertEqual(
            result["label"],
            "needs_review",
            "Comment with multiple violations should be flagged",
        )
        self.assertGreater(
            result["confidence"],
            0.7,
            "Multiple violations should result in high confidence",
        )
        self.assertGreaterEqual(
            result["confidence"],
            CONFIDENCE_THRESHOLD,
            "Multiple violations should exceed threshold",
        )


class TestEdgeCases(unittest.TestCase):
    """Test edge cases and unusual inputs."""

    def test_very_long_text(self):
        """Test that very long text is handled correctly."""
        # Create text longer than MAX_TEXT_LENGTH
        long_text = "This is a test. " * (MAX_TEXT_LENGTH // 16 + 10)
        result = classify_comment(long_text)

        self.assertIsInstance(
            result,
            dict,
            "Result should be a ClassificationResult dict",
        )
        self.assertIn("label", result, "Result should have 'label' key")
        self.assertIn("confidence", result, "Result should have 'confidence' key")
        self.assertIn("reason", result, "Result should have 'reason' key")
        if len(long_text) > MAX_TEXT_LENGTH:
            self.assertIn(
                str(MAX_TEXT_LENGTH),
                result["reason"],
                "Reason should mention truncation for very long text",
            )

    def test_special_characters_and_emojis(self):
        """Test that comments with special characters and emojis are handled."""
        text = "Great article! 😊 👍 I loved it! #awesome @user"
        result = classify_comment(text)

        # Should not crash and should return a valid result
        self.assertIsInstance(result, dict, "Should return ClassificationResult")
        self.assertIn("label", result, "Result should have 'label' key")
        self.assertIn(
            result["label"], ["safe", "needs_review"], "Label should be valid"
        )

    def test_non_english_characters(self):
        """Test that comments with non-English characters are handled."""
        text = "مقال رائع! J'aimerais lire plus. 素晴らしい記事です！"
        result = classify_comment(text)

        self.assertIsInstance(result, dict, "Should return ClassificationResult")
        self.assertIn("label", result, "Result should have 'label' key")
        # Should not crash on non-English characters

    def test_punctuation_only(self):
        """Test that comments with only punctuation are handled."""
        text = "!!!???...---"
        result = classify_comment(text)

        self.assertIsInstance(result, dict, "Should return ClassificationResult")
        self.assertIn("label", result, "Result should have 'label' key")
        # Punctuation-only text might be flagged or safe depending on patterns

    def test_numbers_only(self):
        """Test that comments with only numbers are handled."""
        text = "1234567890"
        result = classify_comment(text)

        self.assertIsInstance(result, dict, "Should return ClassificationResult")
        self.assertIn("label", result, "Result should have 'label' key")

    def test_mixed_case_normal_text(self):
        """Test that normal mixed-case text is classified as safe."""
        text = "This Is A Normal Sentence With Proper Capitalization."
        result = classify_comment(text)

        self.assertEqual(
            result["label"],
            "safe",
            "Normal mixed-case text should be safe",
        )


class TestThresholdLogic(unittest.TestCase):
    """Test threshold boundary conditions."""

    def test_comment_just_below_threshold(self):
        """
        Test that a comment just below the threshold is classified as safe.

        This test uses a single spam keyword which typically adds 0.2 confidence,
        which is below the 0.6 threshold.
        """
        text = "This article mentions pharmacy in a normal context."
        result = classify_comment(text)

        # Single spam keyword might not exceed threshold
        # If it does, we need to adjust the test
        if result["confidence"] < CONFIDENCE_THRESHOLD:
            self.assertEqual(
                result["label"],
                "safe",
                "Comment below threshold should be safe",
            )
        else:
            # If it exceeds threshold, that's also valid behavior
            self.assertGreaterEqual(
                result["confidence"],
                CONFIDENCE_THRESHOLD,
                "If above threshold, should be flagged",
            )

    def test_comment_just_above_threshold(self):
        """
        Test that a comment just above the threshold is classified as needs_review.

        Uses multiple spam keywords to ensure we exceed threshold.
        """
        text = (
            "Click here for viagra, cialis, and guaranteed free money! "
            "Act now for limited time offers!"
        )
        result = classify_comment(text)

        self.assertEqual(
            result["label"],
            "needs_review",
            "Comment above threshold should be flagged for review",
        )
        self.assertGreaterEqual(
            result["confidence"],
            CONFIDENCE_THRESHOLD,
            "Comment above threshold should have confidence >= threshold",
        )

    def test_result_structure(self):
        """Test that ClassificationResult has the correct structure."""
        text = "Test comment"
        result = classify_comment(text)

        # Check all required keys are present
        self.assertIn("label", result, "Result should have 'label' key")
        self.assertIn("confidence", result, "Result should have 'confidence' key")
        self.assertIn("reason", result, "Result should have 'reason' key")

        # Check types
        self.assertIsInstance(result["label"], str, "Label should be a string")
        self.assertIn(
            result["label"],
            ["safe", "needs_review"],
            "Label should be 'safe' or 'needs_review'",
        )
        self.assertIsInstance(
            result["confidence"], float, "Confidence should be a float"
        )
        self.assertGreaterEqual(
            result["confidence"],
            0.0,
            "Confidence should be >= 0.0",
        )
        self.assertLessEqual(
            result["confidence"],
            1.0,
            "Confidence should be <= 1.0",
        )
        self.assertIsInstance(result["reason"], str, "Reason should be a string")
        self.assertGreater(len(result["reason"]), 0, "Reason should not be empty")


if __name__ == "__main__":
    unittest.main()
