from django.core.management import BaseCommand
from django.contrib.auth.models import User, Group, Permission


class Command(BaseCommand):
    def handle(self, *args, **options):
        user = User.objects.get(pk=4)
        # получаем или создаем группу (таблица auth_group)
        group, created = Group.objects.get_or_create(name="profile_manager")
        # получить права на просмотр модели Profile
        permisson_profile = Permission.objects.get(codename="view_profile")
        permission_logentry = Permission.objects.get(codename="view_logentry")
        # все члены группы profile_manager получают права на view_profile и view_logentry
        group.permissions.add(permisson_profile)
        # юзер становится членом группы
        user.groups.add(group)
        # индивидуальное разрешение юзеру на view_logentry, при этом он не становится членом группы
        user.user_permissions.add(permission_logentry)
        group.save()
        user.save()
