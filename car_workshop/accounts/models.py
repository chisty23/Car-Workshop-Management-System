from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    ROLE_CHOICES = (
        ('admin', 'Admin'),
        ('manager', 'Manager'),
        ('receptionist', 'Receptionist'),
        ('mechanic', 'Mechanic'),
        ('customer', 'Customer'),
    )

    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='receptionist', db_index=True)

    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"

    class Meta:
        permissions = [
            ("can_view_admin_dashboard", "Can view admin dashboard"),
            ("can_view_manager_dashboard", "Can view manager dashboard"),
            ("can_view_receptionist_dashboard", "Can view receptionist dashboard"),
            ("can_view_mechanic_dashboard", "Can view mechanic dashboard"),
            ("can_view_customer_dashboard", "Can view customer dashboard"),
        ]
