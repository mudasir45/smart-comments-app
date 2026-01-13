"""
URL configuration for comments app.
"""

from django.urls import path

from . import views

app_name = "comments"

urlpatterns = [
    # Flagged comments endpoint
    path(
        "flagged/",
        views.FlaggedCommentsView.as_view(),
        name="flagged-comments",
    ),
]
