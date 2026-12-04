from django.core.management.base import BaseCommand
from django.contrib.auth.models import Group, Permission

DEPARTMENTS = {
    'packages': ('Package Operations Manager', 'packagebooking'),
    'flights': ('Flight Transit Manager', 'flightbooking'),
    'hotels': ('Hotel Logistics Manager', 'hotelbooking'),
    'visas': ('Visa Support Manager', 'visaapplication'),
}


class Command(BaseCommand):
    help = 'Create groups for scoped access to the operations API.'

    def handle(self, *args, **options):
        for app, (name, model) in DEPARTMENTS.items():
            group, _ = Group.objects.get_or_create(name=name)
            perms = Permission.objects.filter(content_type__app_label=app,
                codename__in=[f'view_{model}', f'change_{model}'])
            group.permissions.set(perms)
            self.stdout.write(name)
