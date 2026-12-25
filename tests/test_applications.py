from datetime import timedelta

from django.urls import reverse
from django.utils import timezone
from django.contrib.auth import get_user_model
from django.db import IntegrityError, transaction
from django.test import TestCase

from catalogue.models import Opportunity
from discovery.models import Application
from discovery.services import set_bookmark


class ApplicationTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.student = get_user_model().objects.create_user(username="mira")
        cls.listing = Opportunity.objects.create(
            title="Research internship", organization="Example", url="https://example.org/"
        )

    def test_application_survives_unsaving(self):
        set_bookmark(user=self.student, opportunity=self.listing, saved=True)
        self.assertFalse(Application.objects.exists())
        application = Application.objects.create(
            user=self.student, opportunity=self.listing, status=Application.Status.APPLIED
        )
        set_bookmark(user=self.student, opportunity=self.listing, saved=False)
        application.refresh_from_db()
        self.assertEqual(application.status, Application.Status.APPLIED)

    def test_one_application_per_student_per_opportunity(self):
        other = get_user_model().objects.create_user(username="adam")
        Application.objects.create(user=self.student, opportunity=self.listing)
        Application.objects.create(user=other, opportunity=self.listing)
        with self.assertRaises(IntegrityError), transaction.atomic():
            Application.objects.create(user=self.student, opportunity=self.listing)

    def test_deadlines_and_status_changes(self):
        self.client.force_login(self.student)
        for days in (1, -1, 0, 5):
            item = Opportunity.objects.create(
                title=f"Due {days}", deadline=timezone.localdate() + timedelta(days=days)
            )
            set_bookmark(user=self.student, opportunity=item, saved=True)
        page = self.client.get("/dashboard/")
        self.assertNotContains(page, self.listing.title)
        self.assertContains(page, "Deadline passed")
        self.assertContains(page, "Due today")
        self.assertContains(page, "Due tomorrow")
        self.assertContains(page, "5 days left")
        self.assertEqual([x.days_left for x in page.context["sections"][0][1]], [0, 1, 5])
        url = reverse("update_status", args=[item.pk])
        page = self.client.post(url, {"status": "applied"}, follow=True)
        self.assertNotContains(page, "5 days left")
        self.assertContains(page, "Applications in progress")
        set_bookmark(user=self.student, opportunity=item, saved=False)
        page = self.client.post(url, {"status": "accepted"}, follow=True)
        self.assertContains(page, "Application history")
        self.assertEqual(Application.objects.get().status, "accepted")

    def test_private_status_and_no_deadline(self):
        user = self.student
        set_bookmark(user=user, opportunity=self.listing, saved=True)
        url = reverse("update_status", args=[self.listing.pk])
        self.client.force_login(user)
        self.assertContains(self.client.get("/dashboard/"), "Other saved opportunities")
        self.assertEqual(self.client.get(url).status_code, 405)
        self.assertEqual(self.client.post(url, {"status": "invalid"}).status_code, 400)
        page = self.client.post(url, {"status": "preparing"}, follow=True)
        self.assertContains(page, "Applications in progress")
        self.assertContains(page, "No deadline listed")
        self.client.force_login(get_user_model().objects.create_user(username="other"))
        self.assertNotContains(self.client.get("/dashboard/"), self.listing.title)
        self.assertEqual(self.client.post(url, {"status": "applied", "user": user.pk}).status_code, 404)
        self.assertEqual(Application.objects.get().status, "preparing")
