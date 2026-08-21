from django.db.models.signals import post_migrate
from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType
from django.dispatch import receiver
from .models import User

@receiver(post_migrate)
def create_groups_and_permissions(sender, **kwargs):
    if sender.name == 'accounts':
        # Create groups
        groups_data = {
            'Admin': ['can_view_admin_dashboard'],
            'Manager': ['can_view_manager_dashboard'],
            'Receptionist': ['can_view_receptionist_dashboard'],
            'Mechanic': ['can_view_mechanic_dashboard'],
        }
        content_type = ContentType.objects.get_for_model(User)
        for group_name, perm_codenames in groups_data.items():
            group, _ = Group.objects.get_or_create(name=group_name)
            for codename in perm_codenames:
                try:
                    perm = Permission.objects.get(codename=codename, content_type=content_type)
                    group.permissions.add(perm)
                except Permission.DoesNotExist:
                    pass