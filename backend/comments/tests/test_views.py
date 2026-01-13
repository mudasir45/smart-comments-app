"""
API endpoint tests for the comments app.

Run tests with:
    python manage.py test comments.tests.test_views
    python manage.py test comments.tests.test_views.PostViewSetTestCase
"""

from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient

from comments.models import Comment, Post


class PostViewSetTestCase(TestCase):
    """Test cases for PostViewSet (GET /api/posts/ and /api/posts/{id}/)."""

    def setUp(self):
        """Set up test data."""
        self.client = APIClient()
        self.post1 = Post.objects.create(
            title="First Post",
            body="This is the first post body.",
        )
        self.post2 = Post.objects.create(
            title="Second Post",
            body="This is the second post body.",
        )
        self.comment1 = Comment.objects.create(
            text="Great post!",
            author="Alice",
            post=self.post1,
        )
        self.comment2 = Comment.objects.create(
            text="I agree!",
            author="Bob",
            post=self.post1,
        )

    def test_list_posts(self):
        """Test GET /api/posts/ returns list of posts."""
        url = reverse("post-list")
        response = self.client.get(url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
            "List posts endpoint should return 200 OK",
        )
        self.assertIn("results", response.data, "Response should have 'results' key")
        self.assertEqual(len(response.data["results"]), 2, "Should return 2 posts")
        self.assertIn(
            "comment_count", response.data["results"][0], "Should include comment_count"
        )

    def test_list_posts_ordered_by_newest(self):
        """Test that posts are ordered by newest first."""
        url = reverse("post-list")
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        results = response.data["results"]
        self.assertEqual(
            results[0]["id"],
            self.post2.id,
            "Newest post should be first",
        )
        self.assertEqual(
            results[1]["id"],
            self.post1.id,
            "Older post should be second",
        )

    def test_list_posts_includes_comment_count(self):
        """Test that post list includes comment count."""
        url = reverse("post-list")
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        results = response.data["results"]
        post1_data = next(p for p in results if p["id"] == self.post1.id)
        self.assertEqual(
            post1_data["comment_count"],
            2,
            "Post1 should have 2 comments",
        )
        post2_data = next(p for p in results if p["id"] == self.post2.id)
        self.assertEqual(
            post2_data["comment_count"],
            0,
            "Post2 should have 0 comments",
        )

    def test_retrieve_post(self):
        """Test GET /api/posts/{id}/ returns single post with comments."""
        url = reverse("post-detail", kwargs={"pk": self.post1.id})
        response = self.client.get(url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
            "Retrieve post endpoint should return 200 OK",
        )
        self.assertEqual(
            response.data["id"], self.post1.id, "Should return correct post"
        )
        self.assertEqual(
            response.data["title"], "First Post", "Should return correct title"
        )
        self.assertIn("comments", response.data, "Should include nested comments")
        self.assertEqual(len(response.data["comments"]), 2, "Should include 2 comments")

    def test_retrieve_post_with_comments(self):
        """Test that retrieved post includes nested comments."""
        url = reverse("post-detail", kwargs={"pk": self.post1.id})
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        comments = response.data["comments"]
        self.assertEqual(len(comments), 2, "Should include all comments")
        comment_ids = [c["id"] for c in comments]
        self.assertIn(self.comment1.id, comment_ids, "Should include comment1")
        self.assertIn(self.comment2.id, comment_ids, "Should include comment2")

    def test_retrieve_post_not_found(self):
        """Test GET /api/posts/{id}/ returns 404 for non-existent post."""
        url = reverse("post-detail", kwargs={"pk": 99999})
        response = self.client.get(url)

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND,
            "Non-existent post should return 404",
        )

    def test_list_posts_pagination(self):
        """Test that post list is paginated (10 per page)."""
        # Create more than 10 posts
        for i in range(15):
            Post.objects.create(title=f"Post {i}", body=f"Body {i}")

        url = reverse("post-list")
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("count", response.data, "Should have count field")
        self.assertIn("next", response.data, "Should have next field")
        self.assertIn("results", response.data, "Should have results field")
        self.assertEqual(
            len(response.data["results"]), 10, "Should return 10 posts per page"
        )


class CommentCreateViewTestCase(TestCase):
    """Test cases for CommentCreateView (POST /api/posts/{post_id}/comments/)."""

    def setUp(self):
        """Set up test data."""
        self.client = APIClient()
        self.post = Post.objects.create(
            title="Test Post",
            body="This is a test post.",
        )

    def test_create_comment_success(self):
        """Test POST /api/posts/{post_id}/comments/ creates comment successfully."""
        url = reverse("comment-create", kwargs={"post_id": self.post.id})
        data = {
            "text": "This is a great post!",
            "author": "John Doe",
        }
        response = self.client.post(url, data, format="json")

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED,
            "Comment creation should return 201 Created",
        )
        self.assertEqual(
            response.data["text"],
            "This is a great post!",
            "Response should include comment text",
        )
        self.assertEqual(
            response.data["author"],
            "John Doe",
            "Response should include author",
        )
        self.assertEqual(
            response.data["post"],
            self.post.id,
            "Response should include post ID",
        )
        self.assertIn("id", response.data, "Response should include comment ID")
        self.assertIn("created_at", response.data, "Response should include created_at")

    def test_create_comment_saves_to_database(self):
        """Test that comment is saved to database."""
        url = reverse("comment-create", kwargs={"post_id": self.post.id})
        data = {"text": "Test comment", "author": "Test Author"}
        response = self.client.post(url, data, format="json")

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Comment.objects.count(), 1, "Should create 1 comment")
        comment = Comment.objects.first()
        self.assertEqual(comment.text, "Test comment", "Comment text should match")
        self.assertEqual(comment.author, "Test Author", "Comment author should match")
        self.assertEqual(comment.post.id, self.post.id, "Comment post should match")

    def test_create_comment_validation_error_empty_text(self):
        """Test validation error when text is empty."""
        url = reverse("comment-create", kwargs={"post_id": self.post.id})
        data = {"text": "", "author": "John Doe"}
        response = self.client.post(url, data, format="json")

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
            "Empty text should return 400",
        )
        self.assertIn("text", response.data, "Error should mention text field")

    def test_create_comment_validation_error_long_text(self):
        """Test validation error when text exceeds max length."""
        url = reverse("comment-create", kwargs={"post_id": self.post.id})
        data = {"text": "x" * 1001, "author": "John Doe"}
        response = self.client.post(url, data, format="json")

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
            "Text too long should return 400",
        )

    def test_create_comment_validation_error_empty_author(self):
        """Test validation error when author is empty."""
        url = reverse("comment-create", kwargs={"post_id": self.post.id})
        data = {"text": "Great post!", "author": ""}
        response = self.client.post(url, data, format="json")

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
            "Empty author should return 400",
        )
        self.assertIn("author", response.data, "Error should mention author field")

    def test_create_comment_post_not_found(self):
        """Test 404 error when post doesn't exist."""
        url = reverse("comment-create", kwargs={"post_id": 99999})
        data = {"text": "Test comment", "author": "Test Author"}
        response = self.client.post(url, data, format="json")

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND,
            "Non-existent post should return 404",
        )
        self.assertIn("error", response.data, "Error response should have 'error' key")

    def test_create_comment_sets_flagged_based_on_classification(self):
        """Test that comment flagged status is set based on classification."""
        url = reverse("comment-create", kwargs={"post_id": self.post.id})
        # Use text that will be flagged (contains profanity)
        data = {"text": "This is damn fucking amazing!", "author": "Test Author"}
        response = self.client.post(url, data, format="json")

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        comment = Comment.objects.first()
        self.assertTrue(comment.flagged, "Comment with profanity should be flagged")

    def test_create_comment_safe_comment_not_flagged(self):
        """Test that safe comments are not flagged."""
        url = reverse("comment-create", kwargs={"post_id": self.post.id})
        data = {
            "text": "This is a great post! Thanks for sharing.",
            "author": "Test Author",
        }
        response = self.client.post(url, data, format="json")

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        comment = Comment.objects.first()
        self.assertFalse(comment.flagged, "Safe comment should not be flagged")


class FlaggedCommentsViewTestCase(TestCase):
    """Test cases for FlaggedCommentsView (GET /api/comments/flagged/)."""

    def setUp(self):
        """Set up test data."""
        self.client = APIClient()
        self.post1 = Post.objects.create(title="Post 1", body="Body 1")
        self.post2 = Post.objects.create(title="Post 2", body="Body 2")

        # Create flagged comments
        self.flagged_comment1 = Comment.objects.create(
            text="Flagged comment 1",
            author="Alice",
            post=self.post1,
            flagged=True,
        )
        self.flagged_comment2 = Comment.objects.create(
            text="Flagged comment 2",
            author="Bob",
            post=self.post2,
            flagged=True,
        )

        # Create unflagged comment
        self.safe_comment = Comment.objects.create(
            text="Safe comment",
            author="Charlie",
            post=self.post1,
            flagged=False,
        )

    def test_list_flagged_comments(self):
        """Test GET /api/comments/flagged/ returns only flagged comments."""
        url = reverse("comments:flagged-comments")
        response = self.client.get(url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
            "Flagged comments endpoint should return 200 OK",
        )
        self.assertIn("results", response.data, "Response should have 'results' key")
        self.assertEqual(
            len(response.data["results"]),
            2,
            "Should return only flagged comments",
        )

    def test_list_flagged_comments_excludes_safe_comments(self):
        """Test that safe comments are not included in flagged list."""
        url = reverse("comments:flagged-comments")
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        comment_ids = [c["id"] for c in response.data["results"]]
        self.assertIn(
            self.flagged_comment1.id, comment_ids, "Should include flagged comment 1"
        )
        self.assertIn(
            self.flagged_comment2.id, comment_ids, "Should include flagged comment 2"
        )
        self.assertNotIn(
            self.safe_comment.id,
            comment_ids,
            "Should not include safe comment",
        )

    def test_list_flagged_comments_ordered_by_newest(self):
        """Test that flagged comments are ordered by newest first."""
        url = reverse("comments:flagged-comments")
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        results = response.data["results"]
        self.assertEqual(
            results[0]["id"],
            self.flagged_comment2.id,
            "Newest flagged comment should be first",
        )
        self.assertEqual(
            results[1]["id"],
            self.flagged_comment1.id,
            "Older flagged comment should be second",
        )

    def test_list_flagged_comments_pagination(self):
        """Test that flagged comments list is paginated."""
        # Create more than 10 flagged comments
        for i in range(15):
            Comment.objects.create(
                text=f"Flagged comment {i}",
                author=f"Author {i}",
                post=self.post1,
                flagged=True,
            )

        url = reverse("comments:flagged-comments")
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("count", response.data, "Should have count field")
        self.assertIn("next", response.data, "Should have next field")
        self.assertEqual(
            len(response.data["results"]), 10, "Should return 10 comments per page"
        )

    def test_list_flagged_comments_empty(self):
        """Test that empty flagged comments list returns empty results."""
        Comment.objects.all().delete()

        url = reverse("comments:flagged-comments")
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("results", response.data, "Response should have 'results' key")
        self.assertEqual(len(response.data["results"]), 0, "Should return empty list")
