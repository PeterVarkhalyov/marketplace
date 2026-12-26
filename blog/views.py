from typing import Any

from django.conf import settings
from django.contrib import messages
from django.contrib.auth.mixins import UserPassesTestMixin
from django.core.mail import send_mail
from django.db import transaction
from django.db.models import QuerySet
from django.forms import ModelForm
from django.http import HttpRequest, HttpResponse
from django.urls import reverse, reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView
from django.views.generic.base import ContextMixin

from blog.forms import BlogPostForm
from blog.models import BlogPost, can_manage_blog_content, visible_blog_posts


def blog_post_success_url(request: HttpRequest, post: BlogPost) -> str:
    if post.is_published or can_manage_blog_content(request.user):
        return reverse("blog:post_detail", kwargs={"pk": post.pk})
    return reverse("blog:post_list")


class BlogPostVisibilityMixin(ContextMixin):
    request: HttpRequest

    def get_queryset(self) -> QuerySet[BlogPost]:
        return visible_blog_posts(BlogPost.objects.all(), self.request.user)

    def get_context_data(self, **kwargs: Any) -> dict[str, Any]:
        context = super().get_context_data(**kwargs)
        context["can_manage_blog_content"] = can_manage_blog_content(self.request.user)
        return context


class BlogPostManagementMixin(UserPassesTestMixin):
    request: HttpRequest

    def test_func(self) -> bool:
        return can_manage_blog_content(self.request.user)


class BlogPostListView(BlogPostVisibilityMixin, ListView):
    """Вывести список блоговых записей."""

    model = BlogPost
    template_name = "blog/post_list.html"
    context_object_name = "posts"


class BlogPostDetailView(BlogPostVisibilityMixin, DetailView):
    """Вывести подробную информацию о блоговой записи."""

    model = BlogPost
    template_name = "blog/post_detail.html"
    context_object_name = "post"

    def get_object(self, queryset: QuerySet[BlogPost] | None = None) -> BlogPost:
        if queryset is None:
            queryset = self.get_queryset()

        with transaction.atomic():
            post: BlogPost = super().get_object(queryset.select_for_update())
            post.views_count += 1
            post.save(update_fields=("views_count",))

            if post.views_count == 100:
                send_mail(
                    subject=f"Статья «{post.title}» набрала 100 просмотров",
                    message=(f"Поздравляем! Статья «{post.title}» достигла отметки " "в 100 просмотров."),
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[settings.BLOG_NOTIFICATION_EMAIL],
                )

        return post


class BlogPostCreateView(BlogPostManagementMixin, CreateView):
    """Создать блоговую запись."""

    model = BlogPost
    form_class = BlogPostForm
    template_name = "blog/post_form.html"

    def form_valid(self, form: ModelForm) -> HttpResponse:
        response = super().form_valid(form)
        assert self.object is not None
        messages.success(self.request, f"Запись «{self.object.title}» успешно создана.")
        return response

    def get_success_url(self) -> str:
        assert self.object is not None
        return blog_post_success_url(self.request, self.object)


class BlogPostUpdateView(BlogPostManagementMixin, UpdateView):
    """Изменить блоговую запись."""

    model = BlogPost
    form_class = BlogPostForm
    template_name = "blog/post_form.html"

    def form_valid(self, form: ModelForm) -> HttpResponse:
        response = super().form_valid(form)
        assert self.object is not None
        messages.success(self.request, f"Запись «{self.object.title}» успешно обновлена.")
        return response

    def get_success_url(self) -> str:
        assert self.object is not None
        return blog_post_success_url(self.request, self.object)


class BlogPostDeleteView(BlogPostManagementMixin, DeleteView):
    """Удалить блоговую запись."""

    model = BlogPost
    template_name = "blog/post_confirm_delete.html"
    context_object_name = "post"
    success_url = reverse_lazy("blog:post_list")

    def form_valid(self, form: Any) -> HttpResponse:
        messages.success(self.request, f"Запись «{self.object.title}» удалена.")
        return super().form_valid(form)
