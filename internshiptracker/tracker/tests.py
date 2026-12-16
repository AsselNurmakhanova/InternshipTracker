import base64
import json
from unittest.mock import patch

from django.conf import settings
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
        self.client.force_login(self.user)

    def test_tracker_shows_internship_form(self):
        response = self.client.get(reverse("tracker"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'name="company"')
        self.assertContains(response, 'name="role"')
        self.assertContains(response, 'name="status"')
        self.assertContains(response, 'name="date_applied"')

    def test_add_internship(self):
        response = self.client.post(
            reverse("tracker"),
            {
                "company": "Example",
                "role": "Software developer",
                "status": "applied",
                "date_applied": "2026-12-14",
                "job_url": "https://example.com/job",
                "notes": "Follow up next week",
            },
        )

        self.assertRedirects(response, reverse("tracker"))
        internship = Internship.objects.get()
        self.assertEqual(internship.user, self.user)
        self.assertEqual(internship.company, "Example")

    def test_invalid_internship_keeps_form_open(self):
        response = self.client.post(
            reverse("tracker"),
            {
                "company": "",
                "role": "",
                "status": "saved",
                "date_applied": "",
                "job_url": "",
                "notes": "",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context["show_add_modal"])
        self.assertEqual(Internship.objects.count(), 0)

    def test_guest_is_redirected_to_login(self):
        self.client.logout()

        response = self.client.get(reverse("tracker"))

        self.assertRedirects(
            response,
            f"{reverse('login')}?next={reverse('tracker')}",
        )

    def test_search_filters_internships(self):
        Internship.objects.create(
            user=self.user,
            company="Other One",
            role="Backend intern",
            status="applied",
        )
        Internship.objects.create(
            user=self.user,
            company="Other Two",
            role="Full stack intern",
            status="saved",
        )

        response = self.client.get(reverse("tracker"), {"q": "Other One"})

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Other One")
        self.assertNotContains(response, "Other Two")

    def test_tracker_shows_webpush_button_and_valid_public_key(self):
        response = self.client.get(reverse("tracker"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'id="webpush-subscribe-button"')
        self.assertContains(response, "Subscribe to notifications")

        encoded_key = settings.WEBPUSH_SETTINGS["VAPID_PUBLIC_KEY"]
        padded_key = encoded_key + "=" * (-len(encoded_key) % 4)
        decoded_key = base64.urlsafe_b64decode(padded_key)
        self.assertEqual(len(decoded_key), 65)
        self.assertEqual(decoded_key[0], 4)

    @patch("tracker.views.send_notification_to_user")
    def test_subscription_sends_confirmation(self, send_notification):
        response = self.client.post(reverse("send_notification_confirmation"))

        self.assertEqual(response.status_code, 200)
        send_notification.assert_called_once()

        sent_user, sent_payload = send_notification.call_args.args
        self.assertEqual(sent_user.pk, self.user.pk)
        self.assertEqual(
            sent_payload,
            json.dumps(
                {
                    "head": "Notifications enabled",
                    "body": "You're all set to receive InternTrack updates.",
                }
            ),
        )
        self.assertEqual(send_notification.call_args.kwargs["ttl"], 60)

    def test_confirmation_requires_login(self):
        self.client.logout()

        response = self.client.post(reverse("send_notification_confirmation"))

        self.assertRedirects(
            response,
            f"{reverse('login')}?next={reverse('send_notification_confirmation')}",
        )

    def test_confirmation_accepts_post_only(self):
        response = self.client.get(reverse("send_notification_confirmation"))

        self.assertEqual(response.status_code, 405)
