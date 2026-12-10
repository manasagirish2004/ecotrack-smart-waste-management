from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import RewardItem, RewardTransaction


class RewardBalanceTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='ecouser', password='pass12345')

    def test_earning_points_updates_balance(self):
        RewardTransaction.objects.create(
            user=self.user, points=20, transaction_type=RewardTransaction.Type.EARNED, reason='Test')
        self.user.profile.refresh_from_db()
        self.assertEqual(self.user.profile.points_balance, 20)

    def test_redeem_item_view(self):
        RewardTransaction.objects.create(
            user=self.user, points=50, transaction_type=RewardTransaction.Type.EARNED, reason='Seed')
        item = RewardItem.objects.create(name='Eco Bag', points_required=30, stock=5)
        self.client.login(username='ecouser', password='pass12345')
        response = self.client.post(reverse('engagement:redeem_item', args=[item.pk]))
        self.assertEqual(response.status_code, 302)
        self.user.profile.refresh_from_db()
        self.assertEqual(self.user.profile.points_balance, 20)


class NotificationTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='notifyuser', password='pass12345')

    def test_notifications_page_requires_login(self):
        response = self.client.get(reverse('engagement:notifications'))
        self.assertEqual(response.status_code, 302)
