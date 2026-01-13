from django.db import models


class Post(models.Model):
    title = models.CharField(
        max_length=200,
    )
    body = models.TextField()
    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Post"
        verbose_name_plural = "Posts"

    def __str__(self):
        return self.title


class Comment(models.Model):
    text = models.TextField()
    author = models.CharField(
        max_length=100,
    )
    post = models.ForeignKey(
        "Post",
        on_delete=models.CASCADE,
        related_name="comments",
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
    )
    flagged = models.BooleanField(
        default=False,
    )

    class Meta:
        ordering = ["created_at"]
        verbose_name = "Comment"
        verbose_name_plural = "Comments"
        indexes = [
            models.Index(fields=["post", "created_at"]),
            models.Index(fields=["flagged", "created_at"]),
        ]

    def __str__(self):
        truncated_text = self.text[:50] + "..." if len(self.text) > 50 else self.text
        return f"{self.author}: {truncated_text}"

    @property
    def needs_review(self):
        """
        Returns True if the comment needs review (is flagged).

        This property provides a semantic alias for the flagged field,
        making the code more readable when checking if a comment needs moderation.
        """
        return self.flagged
