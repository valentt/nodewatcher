from django.core.management import call_command
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from nodewatcher.core import models as core_models
from nodewatcher.core.allocation.ip import models as ip_models
from nodewatcher.modules.administration.projects import models as project_models


class Command(BaseCommand):
    help = "Deletes all nodes, projects and IP pools, so the network starts empty. Users are kept."

    def add_arguments(self, parser):
        parser.add_argument('--yes', action='store_true', help="Required: confirms deletion of everything.")
        parser.add_argument('--demo', action='store_true', help="Recreate the demo network after deletion.")

    def handle(self, *args, **options):
        if not options['yes']:
            raise CommandError("This deletes all nodes, projects and IP pools. Run again with --yes.")

        with transaction.atomic():
            nodes = core_models.Node.objects.count()
            for node in core_models.Node.objects.all():
                node.delete()
            projects = project_models.Project.objects.count()
            project_models.Project.objects.all().delete()
            pools = ip_models.IpPool.objects.filter(parent=None).count()
            for pool in ip_models.IpPool.objects.filter(parent=None):
                pool.delete()

        self.stdout.write("nw_reset: deleted %d nodes, %d projects, %d top-level IP pools." % (nodes, projects, pools))

        if options['demo']:
            call_command('nw_demo', force=True, stdout=self.stdout)
