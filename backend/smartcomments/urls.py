"""
URL configuration for smartcomments project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""

from comments import views as comments_views
from django.contrib import admin
from django.urls import include, path
from rest_framework.routers import DefaultRouter

# Create a router for API endpoints
router = DefaultRouter()
router.register(r"posts", comments_views.PostViewSet, basename="post")

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/health/", comments_views.health_check, name="health-check"),
    path(
        "api/posts/<int:post_id>/comments/",
        comments_views.CommentCreateView.as_view(),
        name="comment-create",
    ),
    path("api/comments/", include("comments.urls")),  # Comments app URLs
    path("api/", include(router.urls)),  # API root endpoint (includes posts router)
]
