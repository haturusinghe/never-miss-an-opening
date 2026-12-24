from django.contrib.auth import get_user_model
from django.test import Client, TestCase
from django.urls import reverse
from django.utils import timezone

from catalogue.models import Follow, Source, WatchPage


class FollowingTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.student = get_user_model().objects.create_user(username="mira")
        cls.other = get_user_model().objects.create_user(username="adam")
        cls.source = Source.objects.create(name="Example Lab", kind=Source.Kind.LAB)
        cls.url = reverse("follow_source", args=[cls.source.pk])

    def test_new_pages_reach_existing_followers(self):
        WatchPage.objects.create(source=self.source, url="https://example.org/jobs")
        for user in (self.student, self.other):
            self.client.force_login(user)
            self.client.post(self.url, {"action": "follow"})
        WatchPage.objects.create(
            source=self.source, url="https://example.org/news", last_successful_check=timezone.now()
        )
        for user in (self.student, self.other):
            self.client.force_login(user)
            response = self.client.get("/following/")
            self.assertContains(response, 'href="https://example.org/jobs"')
            self.assertContains(response, 'href="https://example.org/news"')
            self.assertContains(response, "Last checked")
            self.assertContains(response, "Not scanned yet")
            self.assertEqual(list(response.context["watchlist"]), [self.source])
            self.assertEqual(response.context["explore"], [])
        self.assertEqual(Follow.objects.count(), 2)

    def test_private_idempotent_follow_and_unfollow(self):
        self.client.force_login(self.student)
        for _ in range(2):
            page = self.client.post(self.url, {"action": "follow"}, follow=True)
            self.assertRedirects(page, "/following/")
            self.assertContains(page, 'value="unfollow"')
        self.assertEqual(Follow.objects.count(), 1)
        self.client.force_login(self.other)
        page = self.client.get("/following/")
        self.assertContains(page, "Your watchlist is empty")
        self.assertContains(page, 'value="follow"')
        self.client.post(self.url, {"action": "follow"})
        for _ in range(2):
            self.client.post(self.url, {"action": "unfollow", "user": self.student.pk})
        self.assertEqual(Follow.objects.get().user, self.student)

    def test_access_controls(self):
        self.assertRedirects(self.client.get("/following/"), "/login/?next=/following/")
        self.assertEqual(self.client.post(self.url, {"action": "follow"}).status_code, 302)
        self.client.force_login(self.student)
        self.assertContains(self.client.get("/dashboard/"), 'href="/following/"')
        self.assertEqual(self.client.get(self.url).status_code, 405)
        self.assertEqual(self.client.post(self.url, {}).status_code, 400)
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.student)
        self.assertEqual(client.post(self.url, {"action": "follow"}).status_code, 403)
        self.assertFalse(Follow.objects.exists())
