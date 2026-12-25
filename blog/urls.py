from django.contrib.auth.decorators import login_required
from django.urls import path

from blog.apps import BlogConfig
from blog.views import (
    BlogPostCreateView,
    BlogPostDeleteView,
    BlogPostDetailView,
    BlogPostListView,
    BlogPostUpdateView,
)

app_name = BlogConfig.name

urlpatterns = [
    path("", BlogPostListView.as_view(), name="post_list"),
    path("create/", login_required(BlogPostCreateView.as_view()), name="post_create"),
    path("<int:pk>/", BlogPostDetailView.as_view(), name="post_detail"),
    path("<int:pk>/edit/", login_required(BlogPostUpdateView.as_view()), name="post_update"),
    path("<int:pk>/delete/", login_required(BlogPostDeleteView.as_view()), name="post_delete"),
]
