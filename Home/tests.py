from django.test import TestCase


class ProductionSmokeTests(TestCase):
    """Verify core pages work on a freshly migrated database."""

    def test_home_page_renders(self):
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)

    def test_gallery_page_renders(self):
        response = self.client.get('/gallery/')
        self.assertEqual(response.status_code, 200)

    def test_health_endpoint(self):
        response = self.client.get('/health/')
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn('status', data)
        self.assertIn(data['status'], ['healthy', 'degraded', 'unhealthy'])
