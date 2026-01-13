from django.contrib import admin
from django.utils.safestring import mark_safe

from .models import Comment, Post


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ["title", "created_at", "comment_count"]
    search_fields = ["title", "body"]
    list_filter = ["created_at"]
    readonly_fields = ["created_at"]

    def comment_count(self, obj):
        count = obj.comments.count()
        return count

    comment_count.short_description = "Comments"


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = [
        "truncated_text",
        "author",
        "post_title",
        "created_at",
        "flagged_status",
    ]
    list_filter = ["flagged", "created_at", "post"]
    search_fields = ["text", "author", "post__title"]
    readonly_fields = ["created_at"]
    actions = ["mark_as_flagged", "mark_as_safe"]

    def truncated_text(self, obj):
        if len(obj.text) > 50:
            return obj.text[:50] + "..."
        return obj.text

    truncated_text.short_description = "Text"

    def post_title(self, obj):
        return obj.post.title

    post_title.short_description = "Post"
    post_title.admin_order_field = "post__title"

    def flagged_status(self, obj):
        if obj.flagged:
            return mark_safe('<span style="color: red;">⚠ Flagged</span>')
        return mark_safe('<span style="color: green;">✓ Safe</span>')

    flagged_status.short_description = "Status"
    flagged_status.admin_order_field = "flagged"

    @admin.action(description="Mark as flagged")
    def mark_as_flagged(self, request, queryset):
        updated = queryset.update(flagged=True)
        self.message_user(request, f"{updated} comment(s) marked as flagged.")

    @admin.action(description="Mark as safe")
    def mark_as_safe(self, request, queryset):
        updated = queryset.update(flagged=False)
        self.message_user(request, f"{updated} comment(s) marked as safe.")
