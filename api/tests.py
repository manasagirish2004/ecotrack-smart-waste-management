from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from waste.models import WasteCategory


class ApiSmokeTests(TestCase):
    def setUp(self):
        self.category = WasteCategory.objects.create(name='Organic', code='org-api')
        self.user = User.objects.create_user(username='apiuser', password='pass12345')

    def test_category_list_public(self):
        response = self.client.get('/api/categories/')
        self.assertEqual(response.status_code, 200)

    def test_pickup_requests_require_auth(self):
        response = self.client.get('/api/pickup-requests/')
        self.assertIn(response.status_code, (401, 403))

    def test_pickup_requests_authenticated(self):
        self.client.login(username='apiuser', password='pass12345')
        response = self.client.get('/api/pickup-requests/')
        self.assertEqual(response.status_code, 200)

    def test_create_pickup_request_via_api(self):
        self.client.login(username='apiuser', password='pass12345')
        response = self.client.post('/api/pickup-requests/', {
            'category_id': self.category.id,
            'description': 'Test pickup',
            'address': '1 Test Lane',
            'area': 'Central',
            'preferred_date': '2026-10-01',
        })
        self.assertEqual(response.status_code, 201)
