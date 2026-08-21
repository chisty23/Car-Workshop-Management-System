from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType
from django.db.models.signals import post_migrate
from django.dispatch import receiver

from .models import User


@receiver(post_migrate)
def create_groups_and_permissions(sender, **kwargs):
    if sender.name != 'accounts':
        return

    content_type = ContentType.objects.get_for_model(User)
    groups_data = {
        'Admin': ['can_view_admin_dashboard'],
        'Manager': ['can_view_manager_dashboard'],
        'Receptionist': ['can_view_receptionist_dashboard'],
        'Mechanic': ['can_view_mechanic_dashboard'],
        'Customer': ['can_view_customer_dashboard'],
    }

    for group_name, perm_codenames in groups_data.items():
        group, _ = Group.objects.get_or_create(name=group_name)
        permissions = []
        for codename in perm_codenames:
            permission = Permission.objects.filter(codename=codename, content_type=content_type).first()
            if permission:
                permissions.append(permission)
        if permissions:
            group.permissions.set(permissions)