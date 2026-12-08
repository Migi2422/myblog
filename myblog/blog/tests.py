from django.test import TestCase

# Create your tests here.
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from blog.models import Post

User = get_user_model()


class PostViewTest(TestCase):
    def setUp(self):
        author = User.objects.create_user(username="testaaja", password="salasana123")
        Post.objects.create(
            author=author,
            title="First Post",
            slug="first-post",
            summary="Eka tiivistelmä",
            content="Ensimmäinen sisältö.",
            published_at=timezone.now(),
        )

    def test_index_returns_200(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)

    def test_index_uses_correct_template(self):
        response = self.client.get("/")
        self.assertTemplateUsed(response, "blog/index.html")

    def test_index_displays_posts(self):
        response = self.client.get("/")
        self.assertContains(response, "First Post")

    def test_post_detail(self):
        response = self.client.get(reverse("blog-post-detail", args=["first-post"]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Ensimmäinen sisältö.")

    def test_missing_post_returns_404(self):
        response = self.client.get(reverse("blog-post-detail", args=["ei-ole"]))
        self.assertEqual(response.status_code, 404)
