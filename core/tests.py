from django.contrib.auth.models import User
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse


class HomePageTests(TestCase):
    def test_home_loads(self):
        response = self.client.get(reverse('core:home'))
        self.assertEqual(response.status_code, 200)

    def test_robots_txt(self):
        response = self.client.get(reverse('robots_txt'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Sitemap')

    def test_sitemap(self):
        response = self.client.get('/sitemap.xml')
        self.assertEqual(response.status_code, 200)


class DashboardRoleTests(TestCase):
    def setUp(self):
        self.resident = User.objects.create_user(username='res1', password='pass12345')

    def test_dashboard_requires_login(self):
        response = self.client.get(reverse('core:dashboard'))
        self.assertEqual(response.status_code, 302)

    def test_resident_dashboard(self):
        self.client.login(username='res1', password='pass12345')
        response = self.client.get(reverse('core:dashboard'))
        self.assertEqual(response.status_code, 200)


class SeedDataCommandTests(TestCase):
    def test_seed_command_runs(self):
        call_command('seed_data')
        from waste.models import SmartBin
        self.assertGreater(SmartBin.objects.count(), 0)
