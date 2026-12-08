from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views import View
from django.contrib import messages
from blog.forms import UserRegisterForm
from django.core.paginator import Paginator
from django.db.models import Q

from blog.forms import CommentForm
from blog.models import Post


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
