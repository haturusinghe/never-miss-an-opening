from django.contrib.auth import get_user_model
from django.test import Client, TestCase
from django.urls import reverse

from catalogue.models import Opportunity
from discovery.models import Bookmark


class BookmarkTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.student = get_user_model().objects.create_user(username="mira")
        cls.other = get_user_model().objects.create_user(username="adam")
        cls.listing = Opportunity.objects.create(
            title="Research internship", organization="Example", url="https://example.org/"
        )
        cls.url = reverse("bookmark", args=[cls.listing.pk])

    def test_repeat_save_and_private_removal(self):
        self.client.force_login(self.student)
        for _ in range(2):
            response = self.client.post(self.url, {"action": "save"}, follow=True)
            self.assertContains(response, 'value="unsave"')
        self.assertEqual(Bookmark.objects.count(), 1)

        self.client.force_login(self.other)
        self.assertContains(self.client.get("/dashboard/"), 'value="save"')
        self.client.post(self.url, {"action": "save"})
        self.assertEqual(Bookmark.objects.count(), 2)
        for _ in range(2):
            response = self.client.post(
                self.url, {"action": "unsave", "user": self.student.pk}, follow=True
            )
            self.assertContains(response, 'value="save"')
        self.assertEqual(Bookmark.objects.get().user, self.student)

    def test_requires_authenticated_post_and_valid_action(self):
        self.assertEqual(self.client.post(self.url, {"action": "save"}).status_code, 302)
        self.client.force_login(self.student)
        self.assertEqual(self.client.get(self.url).status_code, 405)
        self.assertEqual(self.client.post(self.url, {}).status_code, 400)
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.student)
        self.assertEqual(client.post(self.url, {"action": "save"}).status_code, 403)
        self.assertFalse(Bookmark.objects.exists())

    def test_saved_list_is_private_and_requires_login(self):
        self.assertRedirects(self.client.get("/saved/"), "/login/?next=/saved/")
        self.client.force_login(self.student)
        self.client.post(self.url, {"action": "save"})
        self.client.force_login(self.other)
        response = self.client.get("/saved/")
        self.assertNotContains(response, self.listing.title)
        self.assertContains(response, "Browse opportunities")

    def test_unsaving_returns_to_saved_page(self):
        self.client.force_login(self.student)
        self.client.post(self.url, {"action": "save"})
        page = self.client.get("/saved/")
        self.assertContains(page, self.listing.title)
        self.assertContains(page, 'name="origin" value="saved"')
        self.assertContains(page, 'value="unsave"')
        response = self.client.post(self.url, {"action": "unsave", "origin": "saved"}, follow=True)
        self.assertRedirects(response, "/saved/")
        self.assertNotContains(response, self.listing.title)
        self.assertContains(response, "Browse opportunities")
