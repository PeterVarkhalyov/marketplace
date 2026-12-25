from typing import Any

from django.conf import settings
from django.contrib import messages
from django.core.mail import send_mail
from django.db import transaction
from django.db.models import QuerySet
from django.forms import ModelForm
from django.http import HttpResponse
from django.urls import reverse, reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from blog.forms import BlogPostForm
from blog.models import BlogPost


class BlogPostListView(ListView):
    """Вывести список блоговых записей."""

    model = BlogPost
    template_name = "blog/post_list.html"
    context_object_name = "posts"

    def get_queryset(self) -> QuerySet[BlogPost]:
        return BlogPost.objects.filter(is_published=True)


class BlogPostDetailView(DetailView):
    """Вывести подробную информацию о блоговой записи."""

    model = BlogPost
    template_name = "blog/post_detail.html"
    context_object_name = "post"

    def get_object(self, queryset: QuerySet[BlogPost] | None = None) -> BlogPost:
        post = super().get_object(queryset)

        with transaction.atomic():
            post = BlogPost.objects.select_for_update().get(pk=post.pk)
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


class BlogPostCreateView(CreateView):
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
        return reverse("blog:post_detail", kwargs={"pk": self.object.pk})


class BlogPostUpdateView(UpdateView):
    """Изменить блоговую запись."""

    model = BlogPost
    form_class = BlogPostForm
    template_name = "blog/post_form.html"
    success_url = "/blog/{id}/"

    def form_valid(self, form: ModelForm) -> HttpResponse:
        response = super().form_valid(form)
        messages.success(self.request, f"Запись «{self.object.title}» успешно обновлена.")
        return response


class BlogPostDeleteView(DeleteView):
    """Удалить блоговую запись."""

    model = BlogPost
    template_name = "blog/post_confirm_delete.html"
    context_object_name = "post"
    success_url = reverse_lazy("blog:post_list")

    def form_valid(self, form: Any) -> HttpResponse:
        messages.success(self.request, f"Запись «{self.object.title}» удалена.")
        return super().form_valid(form)
