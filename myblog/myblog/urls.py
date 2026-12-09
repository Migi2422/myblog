"""
URL configuration for myblog project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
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

from django.contrib import admin
from django.urls import path
from django.contrib.auth import views as auth_views
from blog.views import HelloWorldView
import blog.views
from django.urls import path, include
from rest_framework.routers import DefaultRouter

router = DefaultRouter()
router.register("posts", blog.views.PostViewSet, basename="post")

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", blog.views.index),
    path("hello/", HelloWorldView.as_view(), name="hello_world"),
    path("post/new/", blog.views.post_create, name="blog-post-create"),
    path("post/<slug>/edit/", blog.views.post_edit, name="blog-post-edit"),
    path("post/<slug>/delete/", blog.views.post_delete, name="blog-post-delete"),
    path("post/<slug>/", blog.views.post_detail, name="blog-post-detail"),
    path("register/", blog.views.register, name="register"),
    path(
        "login/",
        auth_views.LoginView.as_view(template_name="users/login.html"),
        name="login",
    ),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("api/", include(router.urls)),
]
