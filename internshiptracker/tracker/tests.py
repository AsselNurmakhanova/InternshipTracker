from django.test import TestCase 
from django.contrib.auth import get_user_model 
from django.urls import reverse  
from .models import Internship 

class TrackerViewTests(TestCase):  
    def set_up(self):
        self.user = get_user_model().objects.create_user(username="student", password="test-password")
        self.client.force_login(self.user)
    def test_form(self): 
        response = self.client.get(reverse("tracker")) 
        self.assertEqual(response.status_code, 200)  
        self.assertContains(response, 'name="company"')  
        self.assertContains(response, 'name="role"') 
        self.assertContains(response, 'name="status"')  
        self.assertContains(response, 'name="date_applied"')
    def test_add_ok(self):  # valid post saves item
        response = self.client.post(reverse("tracker"),
            {"company": "example", "role": "software dev",  "status": "applied", "date_applied": "2026-12-14", "job_url": "https://youtu.be/Aq5WXmQQooo?si=3Bmwj6FlKGRYlBSv", "notes": "i'm bored",},)
        self.assertRedirects(response, reverse("tracker"))
        internship = Internship.objects.get()
        self.assertEqual(internship.user, self.user) 
        self.assertEqual(internship.company, "example")
    def test_add_bad(self): 
        response = self.client.post(reverse("tracker"), {"company": "", "role": "", "status": "saved", "date_applied": "", "job_url": "", "notes": ""},) 
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context["show_add_modal"])  # check modal stays open
        self.assertEqual(Internship.objects.count(), 0)
    def test_anon_redir(self):  # check guest redirects to login
        self.client.logout()
        response = self.client.get(reverse("tracker"))  # request tracker as guest
        self.assertRedirects(response, f"{reverse('login')}?next={reverse('tracker')}")  # check login redirect
    def test_search(self):  # check search filters rows
        Internship.objects.create(user=self.user, company="other1", role="backend intern", status="applied")  
        Internship.objects.create(user=self.user, company="other2", role="full stack", status="saved")  
        response = self.client.get(reverse("tracker"), {"q": "other1"})  # search for other1
        self.assertEqual(response.status_code, 200)  
        self.assertContains(response, "other1")  
        self.assertNotContains(response, "other2")  
        self.assertContains(response, 'hx-select="#internship-rows"')  # check htmx target attr
        self.assertContains(response, "htmx.org@2.0.4")  # check htmx script tag