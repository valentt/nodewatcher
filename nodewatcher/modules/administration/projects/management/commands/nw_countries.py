from django.core.management.base import BaseCommand
from django.db import transaction

from nodewatcher.core.allocation.ip import models as ip_models
from nodewatcher.modules.administration.projects import models as project_models

# Country networks with IPv4 pools by phone code (Valent 02.12.2026):
# former Yugoslavia (+38x) -> 10.<last digit>, two-digit codes -> 10.<code>, +1 -> 10.100/10.101, Uganda -> 10.25.
# 10.0.0.0/16 is not used (Comcast Xfinity home routers), 10.255.0.0/16 is kept for infrastructure.
COUNTRIES = [
    ('Serbia', '10.1.0.0'),
    ('Montenegro', '10.2.0.0'),
    ('Kosovo', '10.3.0.0'),
    ('Croatia', '10.5.0.0'),
    ('Slovenia', '10.6.0.0'),
    ('Bosnia and Herzegovina', '10.7.0.0'),
    ('North Macedonia', '10.9.0.0'),
    ('Uganda', '10.25.0.0'),
    ('Netherlands', '10.31.0.0'),
    ('Belgium', '10.32.0.0'),
    ('Hungary', '10.36.0.0'),
    ('Austria', '10.43.0.0'),
    ('United Kingdom', '10.44.0.0'),
    ('Germany', '10.49.0.0'),
    ('Mexico', '10.52.0.0'),
    ('United States', '10.100.0.0'),
    ('Canada', '10.101.0.0'),
]
COUNTRY_PREFIX = 16
NODE_PREFIX = 27
DEFAULT_COUNTRY = 'Croatia'


class Command(BaseCommand):
    help = "Creates country projects with their IPv4 pools (/%d per country, /%d per node). Safe to run again." % (COUNTRY_PREFIX, NODE_PREFIX)

    @transaction.atomic
    def handle(self, *args, **options):
        has_default = project_models.Project.objects.filter(is_default=True).exists()
        for name, network in COUNTRIES:
            pool = ip_models.IpPool.objects.filter(parent=None, network=network, prefix_length=COUNTRY_PREFIX).first()
            if pool is None:
                pool = ip_models.IpPool.objects.create(
                    family='ipv4',
                    network=network,
                    prefix_length=COUNTRY_PREFIX,
                    prefix_length_default=NODE_PREFIX,
                    description=name,
                )
            project, created = project_models.Project.objects.get_or_create(name=name)
            project.ip_pools.add(pool)
            # Existing nodes keep their old pools; new nodes get the country pool.
            project.default_ip_pool = pool
            if name == DEFAULT_COUNTRY and not has_default:
                project.is_default = True
            project.save()
            self.stdout.write("nw_countries: %s %s/%d%s" % (name, network, COUNTRY_PREFIX, ' (new)' if created else ''))
