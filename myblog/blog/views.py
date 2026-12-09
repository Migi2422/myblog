from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views import View
from django.contrib import messages
from blog.forms import UserRegisterForm
from django.core.paginator import Paginator
from django.db.models import Q
from rest_framework import viewsets

from blog.serializers import PostSerializer

from django.contrib.auth.decorators import login_required
from django.utils.text import slugify
from django.core.exceptions import PermissionDenied

from blog.forms import CommentForm, PostForm
from blog.models import Post, Tag


def index(request):
    query = request.GET.get("q")

    posts = Post.objects.filter(published_at__lte=timezone.now())
    if query:
        posts = posts.filter(Q(title__icontains=query) | Q(content__icontains=query))
    posts = posts.order_by("-published_at")

    paginator = Paginator(posts, 5)  # 5 postausta per sivu
    page_obj = paginator.get_page(request.GET.get("page"))

    return render(request, "blog/index.html", {"page_obj": page_obj, "query": query})


def post_detail(request, slug):
    post = get_object_or_404(Post, slug=slug)

    if request.user.is_active:
        if request.method == "POST":
            comment_form = CommentForm(request.POST)

            if comment_form.is_valid():
                comment = comment_form.save(commit=False)
                comment.content_object = post
                comment.creator = request.user
                comment.save()
                return redirect(request.path_info)
        else:
            comment_form = CommentForm()
    else:
        comment_form = None

    return render(
        request,
        "blog/post-detail.html",
        {"post": post, "comment_form": comment_form},
    )


@login_required
def post_create(request):
    if request.method == "POST":
        form = PostForm(request.POST)
        if form.is_valid():
            post = form.save(commit=False)
            post.author = request.user
            post.published_at = timezone.now()
            base = slugify(post.title)[:40] or "post"
            slug, n = base, 2
            while Post.objects.filter(slug=slug).exists():
                slug = f"{base}-{n}"
                n += 1
            post.slug = slug
            post.save()
            _save_tags(post, form.cleaned_data["tags_text"])
            messages.success(request, "Your post was published!")
            return redirect("blog-post-detail", slug=post.slug)
    else:
        form = PostForm()
    return render(request, "blog/post-form.html", {"form": form, "title": "New post"})


def _save_tags(post, tags_text):
    names = {t.strip() for t in tags_text.split(",") if t.strip()}
    tags = []
    for name in names:
        tags.append(
            Tag.objects.filter(value__iexact=name).first()
            or Tag.objects.create(value=name)
        )
    post.tags.set(tags)


def _get_own_post(request, slug):
    post = get_object_or_404(Post, slug=slug)
    if post.author != request.user and not request.user.is_superuser:
        raise PermissionDenied
    return post


@login_required
def post_edit(request, slug):
    post = _get_own_post(request, slug)
    if request.method == "POST":
        form = PostForm(request.POST, instance=post)
        if form.is_valid():
            post = form.save()
            _save_tags(post, form.cleaned_data["tags_text"])
            messages.success(request, "Post updated!")
            return redirect("blog-post-detail", slug=post.slug)
    else:
        form = PostForm(instance=post)
    return render(request, "blog/post-form.html", {"form": form, "title": "Edit post"})


@login_required
def post_delete(request, slug):
    post = _get_own_post(request, slug)
    if request.method == "POST":
        post.delete()
        messages.success(request, "Post deleted.")
        return redirect("/")
    return render(request, "blog/post-confirm-delete.html", {"post": post})


def hello_world(request):
    return HttpResponse("Hello, world!")


class HelloWorldView(View):
    def get(self, request):
        context = {"message": "Hello, world!"}
        return render(request, "hello.html", context)


def register(request):
    if request.method == "POST":
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            form.save()
            username = form.cleaned_data.get("username")
            messages.success(request, f"Account created for {username}!")
            return redirect("login")
    else:
        form = UserRegisterForm()
    return render(request, "users/register.html", {"form": form})


class PostViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = PostSerializer

    def get_queryset(self):
        return Post.objects.filter(published_at__lte=timezone.now()).order_by(
            "-published_at"
        )
