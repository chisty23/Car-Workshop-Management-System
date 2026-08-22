from decimal import Decimal
from django.core.management.base import BaseCommand
from django.utils import timezone
from accounts.models import User
from customers.models import Customer
from vehicles.models import Vehicle
from services.models import Service
from inventory.models import Part
from jobcards.models import JobCard


class Command(BaseCommand):
    help = 'Seeds default system accounts and initial data if database is empty.'

    def handle(self, *args, **options):
        self.stdout.write("Checking and seeding default system accounts...")

        # 1. Admin Superuser
        admin_user, created = User.objects.get_or_create(
            username='admin',
            defaults={
                'email': 'admin@workshop.com',
                'first_name': 'System',
                'last_name': 'Admin',
                'role': 'admin',
                'is_staff': True,
                'is_superuser': True,
            }
        )
        admin_user.set_password('admin123')
        admin_user.role = 'admin'
        admin_user.is_staff = True
        admin_user.is_superuser = True
        admin_user.save()
        self.stdout.write(self.style.SUCCESS("  [+] Admin user ready (admin / admin123)"))

        # 2. Manager Account (chisty)
        manager_user, created = User.objects.get_or_create(
            username='chisty',
            defaults={
                'email': 'chisty@workshop.com',
                'first_name': 'Chisty',
                'last_name': 'Rahman',
                'role': 'manager',
                'is_staff': True,
            }
        )
        manager_user.set_password('amd5566amd.')
        manager_user.role = 'manager'
        manager_user.is_staff = True
        manager_user.save()
        self.stdout.write(self.style.SUCCESS("  [+] Manager user ready (chisty / amd5566amd.)"))

        # 3. Receptionist Account
        rec_user, created = User.objects.get_or_create(
            username='receptionist',
            defaults={
                'email': 'reception@workshop.com',
                'first_name': 'Sarah',
                'last_name': 'Reception',
                'role': 'receptionist',
                'is_staff': True,
            }
        )
        rec_user.set_password('reception123')
        rec_user.role = 'receptionist'
        rec_user.is_staff = True
        rec_user.save()
        self.stdout.write(self.style.SUCCESS("  [+] Receptionist user ready (receptionist / reception123)"))

        # 4. Mechanic Account (sushanta)
        mech_user, created = User.objects.get_or_create(
            username='sushanta',
            defaults={
                'email': 'sushanta@workshop.com',
                'first_name': 'Sushanta',
                'last_name': 'Paul',
                'role': 'mechanic',
                'is_staff': True,
            }
        )
        mech_user.set_password('mechanic123')
        mech_user.role = 'mechanic'
        mech_user.is_staff = True
        mech_user.save()
        self.stdout.write(self.style.SUCCESS("  [+] Mechanic user ready (sushanta / mechanic123)"))

        # 5. Customer Account
        cust_user, created = User.objects.get_or_create(
            username='customer',
            defaults={
                'email': 'customer@workshop.com',
                'first_name': 'John',
                'last_name': 'Doe',
                'role': 'customer',
                'is_staff': False,
            }
        )
        cust_user.set_password('customer123')
        cust_user.role = 'customer'
        cust_user.save()
        self.stdout.write(self.style.SUCCESS("  [+] Customer user ready (customer / customer123)"))


        # 6. Default Customer Profile
        customer_profile, created = Customer.objects.get_or_create(
            portal_user=cust_user,
            defaults={
                'full_name': 'John Doe',
                'phone_number': '555-0199',
                'email': 'customer@workshop.com',
                'address': '123 Workshop Blvd, Dhaka',
            }
        )

        # 7. Seed Initial Services if empty
        if not Service.objects.exists():
            services = [
                Service(code='SRV-OIL', name='Full Synthetic Oil Change & Filter', standard_price=Decimal('75.00'), description='High-performance engine oil change with OEM filter.'),
                Service(code='SRV-BRK', name='Brake Pad Replacement & Rotor Resurfacing', standard_price=Decimal('180.00'), description='Ceramic brake pads replacement front and rear.'),
                Service(code='SRV-ALN', name='Computerized 4-Wheel Alignment', standard_price=Decimal('95.00'), description='Laser wheel alignment and suspension balance check.'),
                Service(code='SRV-ENG', name='Engine Diagnostic & OBD-II Scan', standard_price=Decimal('60.00'), description='Full electronic powertrain scan and fault code clearing.'),
                Service(code='SRV-AC', name='A/C System Recharge & Sanitization', standard_price=Decimal('120.00'), description='R134a/R1234yf refrigerant flush and leak test.'),
            ]
            Service.objects.bulk_create(services)
            self.stdout.write(self.style.SUCCESS(f"  [+] Seeded {len(services)} standard services."))

        # 8. Seed Initial Parts if empty
        if not Part.objects.exists():
            parts = [
                Part(part_number='PRT-OIL-5W30', name='Synthetic Engine Oil 5W-30 (1L)', quantity_on_hand=48, reorder_level=15, unit_cost=Decimal('12.50'), description='High viscosity premium synthetic motor oil'),
                Part(part_number='PRT-FLT-OIL-TY', name='Oil Filter - Toyota / Universal', quantity_on_hand=30, reorder_level=10, unit_cost=Decimal('8.00'), description='OEM grade spin-on filter'),
                Part(part_number='PRT-BRK-FRT', name='Front Ceramic Brake Pads Set', quantity_on_hand=18, reorder_level=8, unit_cost=Decimal('45.00'), description='Low dust high friction ceramic pads'),
                Part(part_number='PRT-SPK-IRID', name='Iridium Spark Plug (Pack of 4)', quantity_on_hand=24, reorder_level=12, unit_cost=Decimal('28.00'), description='Long life iridium spark plugs'),
                Part(part_number='PRT-BAT-12V', name='Heavy Duty 12V 65Ah Car Battery', quantity_on_hand=8, reorder_level=4, unit_cost=Decimal('110.00'), description='Maintenance free starter battery'),
            ]
            Part.objects.bulk_create(parts)
            self.stdout.write(self.style.SUCCESS(f"  [+] Seeded {len(parts)} inventory parts."))

        # 9. Seed Sample Vehicle if empty
        if not Vehicle.objects.exists() and customer_profile:
            veh = Vehicle.objects.create(
                customer=customer_profile,
                registration_number='DHK-GA-2451',
                brand='Toyota',
                model_name='Corolla Altis',
                manufacture_year=2021,
                fuel_type='petrol',
                color='Pearl White',
            )
            self.stdout.write(self.style.SUCCESS(f"  [+] Seeded sample vehicle: {veh.registration_number}"))

        self.stdout.write(self.style.SUCCESS("[OK] System accounts and initial data are ready!"))
