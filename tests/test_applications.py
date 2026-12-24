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
