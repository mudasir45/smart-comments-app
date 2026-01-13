import logging

from django.db import connection
from django.utils import timezone
from rest_framework import status, viewsets
from rest_framework.decorators import api_view
from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response
from rest_framework.views import APIView

from .classifier import classify_comment
from .models import Comment, Post
from .serializers import CommentCreateSerializer, CommentSerializer, PostSerializer

logger = logging.getLogger(__name__)


class PostPagination(PageNumberPagination):
    """Custom pagination for posts (10 per page)."""

    page_size = 10
    page_size_query_param = "page_size"
    max_page_size = 100


class CommentPagination(PageNumberPagination):
    """Custom pagination for comments (10 per page)."""

    page_size = 10
    page_size_query_param = "page_size"
    max_page_size = 100


class PostViewSet(viewsets.ModelViewSet):
    """
    ViewSet for viewing and creating posts.

    list:
    Return a list of all posts ordered by newest first (10 per page).

    retrieve:
    Return a specific post with all its comments nested.

    create:
    Create a new post.
    Body: { "title": "...", "body": "..." }
    """

    queryset = Post.objects.all().prefetch_related("comments")
    serializer_class = PostSerializer
    pagination_class = PostPagination

    def get_queryset(self):
        """Return posts ordered by newest first."""
        return Post.objects.all().prefetch_related("comments").order_by("-created_at")


class CommentCreateView(APIView):
    """
    Create a new comment on a post.

    POST /api/posts/{post_id}/comments/
    Body: { "text": "...", "author": "..." }

    The comment will be automatically classified, and if it needs review,
    the flagged field will be set to True.
    """

    def post(self, request, post_id):
        """Create a new comment for the specified post."""
        try:
            post = Post.objects.get(pk=post_id)
        except Post.DoesNotExist:
            return Response(
                {"error": f"Post with id {post_id} does not exist."},
                status=status.HTTP_404_NOT_FOUND,
            )

        data = request.data.copy()
        data["post"] = post_id
        serializer = CommentCreateSerializer(data=data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        text = serializer.validated_data["text"]

        # Classify the comment before saving
        classification_result = classify_comment(text)
        flagged = classification_result["label"] == "needs_review"

        logger.info(
            f"Comment classified: label={classification_result['label']}, "
            f"confidence={classification_result['confidence']:.2f}, "
            f"reason={classification_result['reason']}, post_id={post_id}"
        )

        comment = Comment.objects.create(
            text=text,
            author=serializer.validated_data["author"],
            post=post,
            flagged=flagged,
        )

        response_serializer = CommentSerializer(comment)
        return Response(response_serializer.data, status=status.HTTP_201_CREATED)


class FlaggedCommentsView(APIView):
    """
    List all flagged comments for moderator review.

    GET /api/comments/flagged/
    Returns paginated list of flagged comments ordered by newest first.
    """

    pagination_class = CommentPagination

    def get(self, request):
        """Return paginated list of flagged comments."""
        queryset = Comment.objects.filter(flagged=True).order_by("-created_at")

        paginator = CommentPagination()
        page = paginator.paginate_queryset(queryset, request)

        if page is not None:
            serializer = CommentSerializer(page, many=True)
            return paginator.get_paginated_response(serializer.data)

        serializer = CommentSerializer(queryset, many=True)
        return Response(serializer.data)


@api_view(["GET"])
def health_check(request):
    """
    Health check endpoint to verify the API and database are running.

    Returns:
        - status: "healthy" if all checks pass
        - database: "connected" if database is accessible
        - timestamp: Current server timestamp
    """
    try:
        # Check database connection
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            db_status = "connected"
    except Exception as e:
        db_status = f"error: {str(e)}"

    return Response(
        {
            "status": "healthy",
            "database": db_status,
            "timestamp": timezone.now().isoformat(),
        }
    )
