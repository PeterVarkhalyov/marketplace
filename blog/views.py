from typing import Any

from django.contrib import messages
from django.db.models import F, QuerySet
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
        BlogPost.objects.filter(pk=post.pk).update(views_count=F("views_count") + 1)
        post.refresh_from_db(fields=("views_count",))
        return post


class BlogPostCreateView(CreateView):
    """Создать блоговую запись."""

    model = BlogPost
    form_class = BlogPostForm
    template_name = "blog/post_form.html"

    def form_valid(self, form: BlogPostForm) -> HttpResponse:
        response = super().form_valid(form)
        messages.success(self.request, f"Запись «{self.object.title}» успешно создана.")
        return response

    def get_success_url(self) -> str:
        return reverse("blog:post_detail", kwargs={"pk": self.object.pk})


class BlogPostUpdateView(UpdateView):
    """Изменить блоговую запись."""

    model = BlogPost
    form_class = BlogPostForm
    template_name = "blog/post_form.html"
    success_url = "/blog/{id}/"

    def form_valid(self, form: BlogPostForm) -> HttpResponse:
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
