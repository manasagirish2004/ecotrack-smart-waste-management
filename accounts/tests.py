from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import Profile


class ProfileSignalTests(TestCase):
    def test_profile_created_automatically(self):
        user = User.objects.create_user(username='alice', password='pass12345')
        self.assertTrue(Profile.objects.filter(user=user).exists())
        self.assertEqual(user.profile.role, Profile.Role.RESIDENT)


class RegistrationViewTests(TestCase):
    def test_register_page_loads(self):
        response = self.client.get(reverse('accounts:register'))
        self.assertEqual(response.status_code, 200)

    def test_user_can_register(self):
        response = self.client.post(reverse('accounts:register'), {
            'username': 'bob',
            'first_name': 'Bob',
            'last_name': 'Builder',
            'email': 'bob@example.com',
            'role': Profile.Role.RESIDENT,
            'phone': '9998887777',
            'address': '12 Green Street',
            'city': 'Bengaluru',
            'area': 'Indiranagar',
            'password1': 'StrongPass123',
            'password2': 'StrongPass123',
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(User.objects.filter(username='bob').exists())


class ProfileViewTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='carol', password='pass12345')

    def test_profile_requires_login(self):
        response = self.client.get(reverse('accounts:profile'))
        self.assertEqual(response.status_code, 302)

    def test_profile_accessible_when_logged_in(self):
        self.client.login(username='carol', password='pass12345')
        response = self.client.get(reverse('accounts:profile'))
        self.assertEqual(response.status_code, 200)
