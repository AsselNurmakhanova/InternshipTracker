from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from .models import Internship

class TrackerViewTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username="student",
            password="test-password",
        )
        self.client.force_login(self.user) #
        
    def add_intern(self):
        response = self.client.post(
            reverse("tracker"),
            {"company": "example", "role": "example dev", "status": "applied", "date_applied": "2026-12-14", "job_url": "https://example.com", "notes": "i'm tired :(",},)
        self.assertRedirects(response, reverse("tracker"))
        internship = Internship.objects.get()
        self.assertEqual(internship.user, self.user)
        self.assertEqual(internship.company, "example")

    def invalid_intern(self):
        response = self.client.post(
            reverse("tracker"),
            {"company": "", "role": "", "status": "saved", "date_applied": "", "job_url": "", "notes": "",},)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Internship.objects.count(), 0)

    def redirect_to_login(self):
        self.client.logout()
        response = self.client.get(reverse("tracker"))
        self.assertRedirects(response, reverse("login"))

    def search_filters_internships(self):
        Internship.objects.create(
            user=self.user,
            company="other1",
            role="backend intern",
            status="applied",
        )
        Internship.objects.create(
            user=self.user,
            company="other2",
            role="full stack intern",
            status="saved",
        )
        response = self.client.get(reverse("tracker"), {"q": "other1"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "other1")
        self.assertNotContains(response, "other2")
