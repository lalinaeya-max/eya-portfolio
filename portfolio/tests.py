from django.test import Client, TestCase
from django.urls import reverse

from .models import ContactMessage, Project, ToolkitItem


class PortfolioTests(TestCase):
    def setUp(self) -> None:
        self.client = Client()

    def test_home_page_renders_all_sections_and_assets(self) -> None:
        response = self.client.get(reverse("portfolio:home"))
        self.assertEqual(response.status_code, 200)
        html = response.content.decode("utf-8")

        # Owner info & intro
        self.assertIn("Lalina M. Eya", html)
        self.assertIn("Palawan State University", html)
        self.assertIn("Punta Baja, Rizal, Palawan", html)
        self.assertIn("09672075799", html)
        self.assertIn("lalinaeya@gmail.com", html)

        # Profile photo & static assets
        self.assertIn("portfolio/img/lalina-portrait.jpg", html)
        self.assertIn("portfolio/css/styles.css", html)
        self.assertIn("portfolio/js/main.js", html)

        # Hobbies
        self.assertIn("Bible Study", html)
        self.assertIn("Cooking", html)

        # All 7 toolkit tools & recognizable SVG labels
        for tool_name in [
            "Figma",
            "Photoshop",
            "Video Editing",
            "Django",
            "JavaScript",
            "HTML",
            "CSS",
        ]:
            self.assertIn(tool_name, html)

        self.assertEqual(ToolkitItem.objects.count(), 7)
        self.assertEqual(Project.objects.count(), 4)

    def test_health_endpoint(self) -> None:
        response = self.client.get(reverse("portfolio:health_check"))
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["status"], "ok")
        self.assertEqual(data["toolkit_count"], 7)
        self.assertEqual(data["project_count"], 4)

    def test_contact_form_ajax_valid_submission(self) -> None:
        response = self.client.post(
            reverse("portfolio:contact_submit"),
            data={
                "name": "Maria Clara",
                "email": "maria@example.com",
                "subject": "Website Design Inquiry",
                "message": "Hi Lalina, I would love to collaborate on a UI project!",
            },
            HTTP_X_REQUESTED_WITH="XMLHttpRequest",
        )
        self.assertEqual(response.status_code, 201)
        payload = response.json()
        self.assertTrue(payload["ok"])
        self.assertEqual(ContactMessage.objects.count(), 1)
        msg = ContactMessage.objects.first()
        self.assertEqual(msg.name, "Maria Clara")
        self.assertEqual(msg.email, "maria@example.com")

    def test_contact_form_rejects_invalid_and_honeypot(self) -> None:
        bad_resp = self.client.post(
            reverse("portfolio:contact_submit"),
            data={
                "name": "A",
                "email": "not-an-email",
                "message": "short",
            },
            HTTP_X_REQUESTED_WITH="XMLHttpRequest",
        )
        self.assertEqual(bad_resp.status_code, 400)
        self.assertFalse(bad_resp.json()["ok"])
        self.assertEqual(ContactMessage.objects.count(), 0)

        spam_resp = self.client.post(
            reverse("portfolio:contact_submit"),
            data={
                "name": "Bot User",
                "email": "bot@example.com",
                "message": "This is a legitimate-looking spam message.",
                "website": "https://spam.example",
            },
            HTTP_X_REQUESTED_WITH="XMLHttpRequest",
        )
        self.assertEqual(spam_resp.status_code, 400)
        self.assertEqual(ContactMessage.objects.count(), 0)

    def test_contact_form_standard_post_redirect(self) -> None:
        response = self.client.post(
            reverse("portfolio:contact_submit"),
            data={
                "name": "Juan Dela Cruz",
                "email": "juan@example.com",
                "subject": "Hello",
                "message": "Testing standard form fallback submission to SQLite.",
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response["Location"], "/#contact")
        self.assertEqual(ContactMessage.objects.count(), 1)
