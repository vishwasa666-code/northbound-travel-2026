from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.management import call_command
from django.test import TestCase
from rest_framework.test import APIClient
from packages.models import Destination, TourPackage
from core.models import Wishlist, Feedback

class EnterpriseChecks(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command('setup_roles')
        cls.user = get_user_model().objects.create_user('customer', password='Test-only-12345')
        cls.other = get_user_model().objects.create_user('other', password='Test-only-12345')
        cls.manager = get_user_model().objects.create_user('manager', password='Test-only-12345')
        cls.manager.groups.add(Group.objects.get(name='Package Operations Manager'))
        dest=Destination.objects.create(name='Demo',country='India')
        cls.package=TourPackage.objects.create(destination=dest,title='Demo tour',summary='Sample',duration_days=2,price=5000)
    def test_anonymous_protected(self):
        for url in ['/api/dashboard/','/api/wishlist/','/api/feedback/','/api/ops/packages/']:
            self.assertIn(self.client.get(url).status_code,(401,403))
    def test_department_scope(self):
        self.client.force_login(self.manager)
        self.assertEqual(self.client.get('/api/ops/packages/').status_code,200)
        self.assertEqual(self.client.get('/api/ops/flights/').status_code,403)
    def test_wishlist_isolation(self):
        client=APIClient();client.force_authenticate(self.user)
        for _ in range(2):
            self.assertEqual(client.post('/api/wishlist/',{'package':self.package.pk},format='json').status_code,201)
        self.assertEqual(Wishlist.objects.count(),1)
        self.assertEqual(len(client.get('/api/wishlist/').data),1)
        client.force_authenticate(self.other)
        self.assertEqual(client.get('/api/wishlist/').data,[])
        self.assertEqual(client.delete(f'/api/wishlist/{self.package.pk}/').status_code,404)
        client.force_authenticate(self.user)
        self.assertEqual(client.delete(f'/api/wishlist/{self.package.pk}/').status_code,204)
    def test_feedback_validation(self):
        client=APIClient();client.force_authenticate(self.user)
        self.assertEqual(client.post('/api/feedback/',{'rating':6,'message':'test'},format='json').status_code,400)
        self.assertEqual(client.post('/api/feedback/',{'rating':5,'message':'test'},format='json').status_code,201)
        self.assertEqual(Feedback.objects.filter(user=self.user).count(),1)
    def test_csrf(self):
        client=APIClient(enforce_csrf_checks=True);client.force_login(self.user)
        self.assertEqual(client.post('/api/feedback/',{'rating':5,'message':'test'},format='json').status_code,403)
