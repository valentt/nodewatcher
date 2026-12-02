import os
import secrets

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db import transaction

from nodewatcher.core.allocation.ip import models as ip_models
from nodewatcher.modules.administration.projects import models as project_models

# Project = country network; the project itself is always Otvorena mreža (Valent 02.12.2026).
DEMO_PROJECT = "Croatia"
DEMO_NETWORK = "10.73.0.0"
DEMO_PREFIX = 16
DEMO_NODE_PREFIX = 27


class Command(BaseCommand):
    help = (
        "Creates a ready-to-use demo network (project + IPv4 pool %s/%d, /%d per node) "
        "if the database has no projects yet. Safe to run on every start." % (DEMO_NETWORK, DEMO_PREFIX, DEMO_NODE_PREFIX)
    )

    def add_arguments(self, parser):
        parser.add_argument('--force', action='store_true', help="Create the demo even if other projects exist.")

    @transaction.atomic
    def handle(self, *args, **options):
        if os.environ.get('NW_DEMO', '1') == '0' and not options['force']:
            self.stdout.write("nw_demo: skipped (NW_DEMO=0).")
            return

        if project_models.Project.objects.exists() and not options['force']:
            self.stdout.write("nw_demo: projects already exist, nothing to do.")
            return

        pool = ip_models.IpPool.objects.filter(parent=None, network=DEMO_NETWORK, prefix_length=DEMO_PREFIX).first()
        if pool is None:
            pool = ip_models.IpPool.objects.create(
                family='ipv4',
                network=DEMO_NETWORK,
                prefix_length=DEMO_PREFIX,
                prefix_length_default=DEMO_NODE_PREFIX,
                description="Demo mreža",
            )

        project, _ = project_models.Project.objects.get_or_create(
            name=DEMO_PROJECT,
            defaults={'description': "Zadana demo mreža, napravljena pri instalaciji.", 'is_default': True},
        )
        project.ip_pools.add(pool)
        project.default_ip_pool = pool
        project.is_default = True
        project.save()

        self._ensure_admin()
        self.stdout.write("nw_demo: project '%s' with pool %s/%d ready." % (project.name, DEMO_NETWORK, DEMO_PREFIX))

    def _ensure_admin(self):
        User = get_user_model()
        if User.objects.filter(is_superuser=True).exists():
            return
        password = os.environ.get('NW_DEMO_ADMIN_PASSWORD') or secrets.token_urlsafe(12)
        User.objects.create_superuser('admin', 'admin@example.invalid', password)
        if os.environ.get('NW_DEMO_ADMIN_PASSWORD'):
            self.stdout.write("nw_demo: superuser 'admin' created (password from NW_DEMO_ADMIN_PASSWORD).")
        else:
            self.stdout.write("nw_demo: superuser 'admin' created, password: %s (change it after login)." % password)
