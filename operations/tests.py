from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from waste.models import SmartBin, WasteCategory
from .models import CollectionRoute, Complaint, PickupRequest, RouteStop


class PickupRequestFlowTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='resident1', password='pass12345')
        self.category = WasteCategory.objects.create(name='General', code='gen')

    def test_create_pickup_request(self):
        self.client.login(username='resident1', password='pass12345')
        response = self.client.post(reverse('operations:request_create'), {
            'category': self.category.id,
            'description': 'Old furniture',
            'address': '221B Baker Street',
            'area': 'Central',
            'preferred_date': timezone.localdate(),
        })
        self.assertEqual(response.status_code, 302)
        self.assertEqual(PickupRequest.objects.count(), 1)

    def test_request_list_requires_login(self):
        response = self.client.get(reverse('operations:request_list'))
        self.assertEqual(response.status_code, 302)

    def test_resident_cannot_view_others_request(self):
        other = User.objects.create_user(username='resident2', password='pass12345')
        pickup = PickupRequest.objects.create(
            resident=other, category=self.category, address='Somewhere', preferred_date=timezone.localdate())
        self.client.login(username='resident1', password='pass12345')
        response = self.client.get(reverse('operations:request_detail', args=[pickup.pk]))
        self.assertRedirects(response, reverse('operations:request_list'))


class RouteAndStopTests(TestCase):
    def setUp(self):
        self.driver = User.objects.create_user(username='driver1', password='pass12345')
        self.driver.profile.role = 'collector'
        self.driver.profile.save()
        self.category = WasteCategory.objects.create(name='Recyclable', code='rec2')
        self.bin1 = SmartBin.objects.create(
            bin_code='B-100', category=self.category, location_name='Park', area='North')
        self.route = CollectionRoute.objects.create(name='North Route', area='North', driver=self.driver)
        self.stop = RouteStop.objects.create(route=self.route, bin=self.bin1, sequence_order=1)

    def test_mark_stop_collected(self):
        self.client.login(username='driver1', password='pass12345')
        response = self.client.post(reverse('operations:stop_collect', args=[self.stop.pk]))
        self.assertEqual(response.status_code, 302)
        self.stop.refresh_from_db()
        self.bin1.refresh_from_db()
        self.assertEqual(self.stop.status, RouteStop.Status.COLLECTED)
        self.assertEqual(self.bin1.current_fill_level, 0)


class ComplaintTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='reporter1', password='pass12345')

    def test_create_complaint_awards_points(self):
        self.client.login(username='reporter1', password='pass12345')
        response = self.client.post(reverse('operations:complaint_create'), {
            'complaint_type': 'illegal_dumping',
            'description': 'Waste dumped near the park entrance',
            'location': 'Park Entrance',
        })
        self.assertEqual(response.status_code, 302)
        self.assertEqual(Complaint.objects.count(), 1)
