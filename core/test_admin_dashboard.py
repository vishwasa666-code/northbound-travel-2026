from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from core.models import Payment


class NorthboundAdminDashboardTests(TestCase):
    def setUp(self):
        User = get_user_model()
        self.admin = User.objects.create_superuser('testadmin', 'admin@example.com', 'test-pass-12345')
        self.staff = User.objects.create_user('teststaff', password='test-pass-12345', is_staff=True)
        Payment.objects.create(user=self.staff, reference='TEST-001', amount='1500.00', status='paid')

    def test_superuser_sees_database_metrics(self):
        self.client.force_login(self.admin)
        response = self.client.get(reverse('admin:index'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Northbound Travel')
        self.assertContains(response, 'Total bookings')
        self.assertContains(response, '1,500.00')
        self.assertContains(response, 'Package operations')

    def test_staff_cannot_see_global_metrics(self):
        self.client.force_login(self.staff)
        response = self.client.get(reverse('admin:index'))
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, 'Total bookings')
        self.assertNotContains(response, '1,500.00')
        self.assertNotContains(response, 'Package operations')

    def test_guest_redirected_to_admin_login(self):
        response = self.client.get(reverse('admin:index'))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse('admin:login'), response.url)
