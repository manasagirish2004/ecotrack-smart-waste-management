from django.test import TestCase
from django.urls import reverse

from .models import SmartBin, WasteCategory


class WasteCategoryModelTests(TestCase):
    def setUp(self):
        self.category = WasteCategory.objects.create(name='Organic', code='org', is_recyclable=False)

    def test_str(self):
        self.assertEqual(str(self.category), 'Organic')


class SmartBinTests(TestCase):
    def setUp(self):
        self.category = WasteCategory.objects.create(name='Recyclable', code='rec', is_recyclable=True)
        self.bin = SmartBin.objects.create(
            bin_code='BIN-001', category=self.category, location_name='MG Road',
            area='Central', current_fill_level=85,
        )

    def test_fill_status_label_urgent(self):
        self.assertEqual(self.bin.fill_status_label, 'Urgent')

    def test_bin_list_view(self):
        response = self.client.get(reverse('waste:bin_list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'BIN-001')

    def test_bin_detail_view(self):
        response = self.client.get(reverse('waste:bin_detail', args=[self.bin.pk]))
        self.assertEqual(response.status_code, 200)

    def test_bin_search_filter(self):
        response = self.client.get(reverse('waste:bin_list'), {'q': 'MG Road'})
        self.assertContains(response, 'BIN-001')
        response = self.client.get(reverse('waste:bin_list'), {'q': 'Nonexistent'})
        self.assertNotContains(response, 'BIN-001')
