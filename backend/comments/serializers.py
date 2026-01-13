from rest_framework import serializers

from .models import Comment, Post


class CommentSerializer(serializers.ModelSerializer):
    """Serializer for Comment model (used for GET responses)."""

    post = serializers.PrimaryKeyRelatedField(
        read_only=True, help_text="ID of the post this comment belongs to"
    )
    created_at = serializers.DateTimeField(
        read_only=True, format="%Y-%m-%dT%H:%M:%S.%fZ", help_text="ISO 8601 timestamp"
    )
    flagged = serializers.BooleanField(
        read_only=True,
    )

    class Meta:
        model = Comment
        fields = ["id", "text", "author", "post", "created_at", "flagged"]
        read_only_fields = ["id", "created_at", "flagged"]

    def validate_text(self, value):
        """Validate comment text."""
        if not value or not value.strip():
            raise serializers.ValidationError("Comment text cannot be empty.")
        if len(value) > 1000:
            raise serializers.ValidationError(
                "Comment text cannot exceed 1000 characters."
            )
        return value.strip()

    def validate_author(self, value):
        """Validate author name."""
        if not value or not value.strip():
            raise serializers.ValidationError("Author name cannot be empty.")
        if len(value.strip()) < 2:
            raise serializers.ValidationError(
                "Author name must be at least 2 characters long."
            )
        if len(value) > 100:
            raise serializers.ValidationError(
                "Author name cannot exceed 100 characters."
            )
        return value.strip()


class CommentCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating comments."""

    post = serializers.PrimaryKeyRelatedField(
        queryset=Post.objects.all(),
        help_text="ID of the post to comment on",
    )

    class Meta:
        model = Comment
        fields = ["text", "author", "post"]

    def validate_text(self, value):
        """Validate comment text with strict rules."""
        if not value or not value.strip():
            raise serializers.ValidationError(
                "Comment text is required and cannot be empty."
            )
        text = value.strip()
        if len(text) < 1:
            raise serializers.ValidationError(
                "Comment text must be at least 1 character long."
            )
        if len(text) > 1000:
            raise serializers.ValidationError(
                "Comment text cannot exceed 1000 characters."
            )
        return text

    def validate_author(self, value):
        """Validate author name."""
        if not value or not value.strip():
            raise serializers.ValidationError(
                "Author name is required and cannot be empty."
            )
        author = value.strip()
        if len(author) > 100:
            raise serializers.ValidationError(
                "Author name cannot exceed 100 characters."
            )
        return author

    def validate_post(self, value):
        """Validate that the post exists."""
        if not value:
            raise serializers.ValidationError("Post ID is required.")
        return value


class PostSerializer(serializers.ModelSerializer):
    """Serializer for Post model with nested comments."""

    comments = CommentSerializer(many=True, read_only=True)
    comment_count = serializers.SerializerMethodField()
    created_at = serializers.DateTimeField(
        read_only=True,
        format="%Y-%m-%dT%H:%M:%S.%fZ",
    )

    class Meta:
        model = Post
        fields = ["id", "title", "body", "created_at", "comments", "comment_count"]
        read_only_fields = ["id", "created_at", "comment_count"]

    def get_comment_count(self, obj):
        """Get the number of comments for this post."""
        return obj.comments.count()

    def get_comment_count(self, obj):
        """Get the number of comments for this post."""
        return obj.comments.count()

    def validate_title(self, value):
        """Validate post title."""
        if not value or not value.strip():
            raise serializers.ValidationError("Title cannot be empty.")
        title = value.strip()
        if len(title) < 1:
            raise serializers.ValidationError(
                "Title must be at least 1 character long."
            )
        if len(title) > 200:
            raise serializers.ValidationError("Title cannot exceed 200 characters.")
        return title
