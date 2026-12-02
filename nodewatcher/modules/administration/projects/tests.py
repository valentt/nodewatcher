from django.core.management import call_command
from django.test import TestCase

from nodewatcher.core.allocation.ip import models as ip_models
from nodewatcher.modules.administration.projects import models


class CountryProjectsTest(TestCase):
    """Valent 02.12.2026: ready country projects with IPv4 pools by phone code."""

    def run_command(self):
        call_command('nw_countries', stdout=open('/dev/null', 'w'))

    def test_creates_countries_with_pools_and_is_idempotent(self):
        self.run_command()
        self.run_command()
        expected = {'Croatia': '10.5.0.0', 'Slovenia': '10.6.0.0', 'Serbia': '10.1.0.0', 'Bosnia and Herzegovina': '10.7.0.0',
                    'North Macedonia': '10.9.0.0', 'Montenegro': '10.2.0.0', 'Kosovo': '10.3.0.0', 'Germany': '10.49.0.0',
                    'Austria': '10.43.0.0', 'Hungary': '10.36.0.0', 'Netherlands': '10.31.0.0', 'Belgium': '10.32.0.0',
                    'United Kingdom': '10.44.0.0', 'Uganda': '10.25.0.0', 'United States': '10.100.0.0',
                    'Canada': '10.101.0.0', 'Mexico': '10.52.0.0'}
        self.assertEqual(models.Project.objects.count(), len(expected))
        self.assertEqual(ip_models.IpPool.objects.filter(parent=None).count(), len(expected))
        for name, network in expected.items():
            project = models.Project.objects.get(name=name)
            self.assertEqual((project.default_ip_pool.network, project.default_ip_pool.prefix_length), (network, 16), name)
            self.assertEqual(project.default_ip_pool.prefix_length_default, 27)
        self.assertEqual(list(models.Project.objects.filter(is_default=True).values_list('name', flat=True)), ['Croatia'])

    def test_node_subnet_comes_from_country_range(self):
        self.run_command()
        subnet = models.Project.objects.get(name='Croatia').default_ip_pool.allocate_subnet()
        self.assertTrue(str(subnet.network).startswith('10.5.'), subnet.network)
        self.assertEqual(subnet.prefix_length, 27)

    def test_existing_croatia_keeps_old_pool_and_gets_new_default(self):
        old = ip_models.IpPool.objects.create(family='ipv4', network='10.73.0.0', prefix_length=16, prefix_length_default=27)
        croatia = models.Project.objects.create(name='Croatia', is_default=True, default_ip_pool=old)
        croatia.ip_pools.add(old)
        self.run_command()
        croatia.refresh_from_db()
        self.assertEqual(croatia.default_ip_pool.network, '10.5.0.0')
        self.assertIn(old, croatia.ip_pools.all())
        self.assertTrue(croatia.is_default)
