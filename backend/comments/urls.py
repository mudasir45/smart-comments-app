"""
URL configuration for comments app.
"""

from django.urls import path

from . import views

app_name = "comments"

urlpatterns = [
    path("hello/", views.hello_world, name="hello-world"),
    # API endpoints will be added here
    # Example: path('', views.CommentList.as_view(), name='comment-list'),
]
