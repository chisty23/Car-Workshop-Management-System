from datetime import timedelta
from decimal import Decimal
from django.core.management.base import BaseCommand
from django.utils import timezone

from accounts.models import User
from customers.models import Customer
from vehicles.models import Vehicle
from services.models import Service
from inventory.models import Part, StockMovement
from jobcards.models import JobCard, JobCardStatusLog
from billing.models import Estimate, Invoice, InvoiceLine
from appointments.models import Appointment


class Command(BaseCommand):
    help = 'Seeds realistic, complete demo data and stakeholder accounts for Car Workshop System.'

    def handle(self, *args, **options):
        self.stdout.write("Initializing and seeding comprehensive workshop demo dataset...")

        now = timezone.now()
        today = now.date()

        # Check if database is already initialized with production data
        if User.objects.filter(is_superuser=True).exists() and Customer.objects.exists():
            self.stdout.write(self.style.SUCCESS("  [✓] Database already contains initialized data. Skipping seeding to preserve existing records."))
            return

        # ─── 1. STAKEHOLDER ACCOUNTS ─────────────────────────────────────────
        # Admin Superuser
        admin_user, created = User.objects.get_or_create(
            username='admin',
            defaults={'email': 'admin@workshop.com', 'first_name': 'System', 'last_name': 'Admin', 'role': 'admin', 'is_staff': True, 'is_superuser': True}
        )
        if created:
            admin_user.set_password('admin123')
            admin_user.role = 'admin'
            admin_user.is_staff = True
            admin_user.is_superuser = True
            admin_user.save()

        # Manager Account (chisty)
        manager_user, created = User.objects.get_or_create(
            username='chisty',
            defaults={'email': 'chisty@workshop.com', 'first_name': 'Chisty', 'last_name': 'Rahman', 'role': 'manager', 'is_staff': True}
        )
        if created:
            manager_user.set_password('amd5566amd.')
            manager_user.role = 'manager'
            manager_user.is_staff = True
            manager_user.save()

        # Receptionist Account
        rec_user, created = User.objects.get_or_create(
            username='receptionist',
            defaults={'email': 'reception@workshop.com', 'first_name': 'Sarah', 'last_name': 'Reception', 'role': 'receptionist', 'is_staff': True}
        )
        if created:
            rec_user.set_password('reception123')
            rec_user.role = 'receptionist'
            rec_user.is_staff = True
            rec_user.save()

        # Mechanic Account (sushanta)
        mech_user, created = User.objects.get_or_create(
            username='sushanta',
            defaults={'email': 'sushanta@workshop.com', 'first_name': 'Sushanta', 'last_name': 'Paul', 'role': 'mechanic', 'is_staff': True}
        )
        if created:
            mech_user.set_password('mechanic123')
            mech_user.role = 'mechanic'
            mech_user.is_staff = True
            mech_user.save()

        # Customer Portal Account
        cust_user, created = User.objects.get_or_create(
            username='customer',
            defaults={'email': 'customer@workshop.com', 'first_name': 'John', 'last_name': 'Doe', 'role': 'customer', 'is_staff': False}
        )
        if created:
            cust_user.set_password('customer123')
            cust_user.role = 'customer'
            cust_user.save()

        self.stdout.write(self.style.SUCCESS("  [+] All 5 stakeholder accounts configured & ready."))

        # ─── 2. CUSTOMERS ───────────────────────────────────────────────────
        c1, _ = Customer.objects.get_or_create(
            phone_number='555-0199',
            defaults={'portal_user': cust_user, 'full_name': 'John Doe', 'email': 'customer@workshop.com', 'address': '12 Gulshan Avenue, Dhaka'}
        )
        if not c1.portal_user:
            c1.portal_user = cust_user
            c1.save()

        c2, _ = Customer.objects.get_or_create(
            phone_number='+8801711223344',
            defaults={'full_name': 'Farhan Ahmed', 'email': 'farhan.a@gmail.com', 'address': '45 Banani Road 11, Dhaka'}
        )
        c3, _ = Customer.objects.get_or_create(
            phone_number='+8801819556677',
            defaults={'full_name': 'Anika Tabassum', 'email': 'anika.t@outlook.com', 'address': '88 Uttara Sector 4, Dhaka'}
        )
        c4, _ = Customer.objects.get_or_create(
            phone_number='+8801912334455',
            defaults={'full_name': 'Rahim Chowdhury', 'email': 'rahim.chowdhury@yahoo.com', 'address': '23 Dhanmondi 27, Dhaka'}
        )
        c5, _ = Customer.objects.get_or_create(
            phone_number='+8801614778899',
            defaults={'full_name': 'Sadia Karim', 'email': 'sadia.k@gmail.com', 'address': '10 Mirpur DOHS, Dhaka'}
        )

        self.stdout.write(self.style.SUCCESS("  [+] Customer profiles established."))

        # ─── 3. VEHICLES ────────────────────────────────────────────────────
        v1, _ = Vehicle.objects.get_or_create(
            registration_number='DHK-GA-2451',
            defaults={'customer': c1, 'brand': 'Toyota', 'model_name': 'Corolla Altis', 'manufacture_year': 2021, 'fuel_type': 'petrol', 'color': 'Pearl White'}
        )
        v2, _ = Vehicle.objects.get_or_create(
            registration_number='DHK-LA-7890',
            defaults={'customer': c2, 'brand': 'Honda', 'model_name': 'Civic Turbo', 'manufacture_year': 2022, 'fuel_type': 'petrol', 'color': 'Sonic Gray'}
        )
        v3, _ = Vehicle.objects.get_or_create(
            registration_number='DHK-CHA-1122',
            defaults={'customer': c3, 'brand': 'Hyundai', 'model_name': 'Tucson AWD', 'manufacture_year': 2023, 'fuel_type': 'hybrid', 'color': 'Phantom Black'}
        )
        v4, _ = Vehicle.objects.get_or_create(
            registration_number='DHK-EV-4455',
            defaults={'customer': c4, 'brand': 'Nissan', 'model_name': 'Leaf EV', 'manufacture_year': 2022, 'fuel_type': 'electric', 'color': 'Deep Blue'}
        )
        v5, _ = Vehicle.objects.get_or_create(
            registration_number='DHK-GHA-9988',
            defaults={'customer': c5, 'brand': 'Mitsubishi', 'model_name': 'Pajero Sport', 'manufacture_year': 2020, 'fuel_type': 'diesel', 'color': 'Titanium Gray'}
        )

        self.stdout.write(self.style.SUCCESS("  [+] Customer vehicles registered."))

        # ─── 4. SERVICES CATALOG ────────────────────────────────────────────
        services_data = [
            ('SRV-OIL', 'Full Synthetic Oil Change & Filter', Decimal('75.00'), 'High-performance engine oil change with OEM filter.'),
            ('SRV-BRK', 'Brake Pad Replacement & Rotor Resurfacing', Decimal('180.00'), 'Ceramic brake pads replacement front and rear.'),
            ('SRV-ALN', 'Computerized 4-Wheel Alignment', Decimal('95.00'), 'Laser wheel alignment and suspension balance check.'),
            ('SRV-ENG', 'Engine Diagnostic & OBD-II Scan', Decimal('60.00'), 'Full electronic powertrain scan and fault code clearing.'),
            ('SRV-AC', 'A/C System Recharge & Sanitization', Decimal('120.00'), 'R134a/R1234yf refrigerant flush and leak test.'),
            ('SRV-TRANS', 'Transmission Fluid Flush & Service', Decimal('150.00'), 'Complete automatic transmission fluid drain and refill.'),
            ('SRV-EV', 'EV Battery Diagnostics & Cooling Check', Decimal('110.00'), 'High-voltage cell balancing and thermal management scan.'),
        ]
        service_objs = {}
        for code, name, price, desc in services_data:
            srv, _ = Service.objects.get_or_create(code=code, defaults={'name': name, 'standard_price': price, 'description': desc})
            service_objs[code] = srv

        self.stdout.write(self.style.SUCCESS("  [+] Services catalog loaded."))

        # ─── 5. INVENTORY & STOCK MOVEMENTS ──────────────────────────────────
        parts_data = [
            ('PRT-OIL-5W30', 'Synthetic Engine Oil 5W-30 (1L)', 42, 15, Decimal('12.50'), 'High viscosity premium synthetic motor oil'),
            ('PRT-FLT-OIL-TY', 'Oil Filter - Toyota / Universal', 28, 10, Decimal('8.00'), 'OEM grade spin-on filter'),
            ('PRT-BRK-FRT', 'Front Ceramic Brake Pads Set', 4, 8, Decimal('45.00'), 'Low dust high friction ceramic pads (Low Stock)'),
            ('PRT-SPK-IRID', 'Iridium Spark Plug (Pack of 4)', 3, 10, Decimal('28.00'), 'Long life iridium spark plugs (Low Stock)'),
            ('PRT-BAT-12V', 'Heavy Duty 12V 65Ah Car Battery', 7, 4, Decimal('110.00'), 'Maintenance free starter battery'),
            ('PRT-FLT-AIR-KIT', 'Cabin & Engine Air Filter Kit', 18, 8, Decimal('22.00'), 'High efficiency particulate filtration kit'),
            ('PRT-FLD-DOT4', 'Synthetic DOT4 Brake Fluid (500ml)', 2, 6, Decimal('9.50'), 'High boiling point hydraulic fluid (Low Stock)'),
        ]
        part_objs = {}
        for pnum, name, qty, reorder, cost, desc in parts_data:
            part, _ = Part.objects.get_or_create(part_number=pnum, defaults={'name': name, 'quantity_on_hand': qty, 'reorder_level': reorder, 'unit_cost': cost, 'description': desc})
            part.quantity_on_hand = qty
            part.reorder_level = reorder
            part.unit_cost = cost
            part.save()
            part_objs[pnum] = part

        self.stdout.write(self.style.SUCCESS("  [+] Inventory catalog & low-stock triggers set."))

        # ─── 6. JOBCARDS (KANBAN & REPAIR WORKFLOW) ──────────────────────────
        if not JobCard.objects.exists():
            # Job 1: In Progress
            j1 = JobCard.objects.create(
                job_number='JOB-202608-001',
                customer=c1,
                vehicle=v1,
                assigned_mechanic=mech_user,
                created_by=rec_user,
                status=JobCard.STATUS_IN_PROGRESS,
                bay_number='bay_1',
                labor_hours=Decimal('2.5'),
                complaint='Front brakes squeal loudly at low speeds. Requesting 10,000 km regular service inspection.',
                diagnosis='Front brake pads worn down to 2mm. Rotors need light resurfacing. Engine oil ready for change.',
                work_notes='Pads removed, installing ceramic replacement. Oil drained.',
                estimated_cost=Decimal('255.00'),
                estimated_delivery=now + timedelta(hours=4),
            )
            j1.services.set([service_objs['SRV-OIL'], service_objs['SRV-BRK']])

            # Job 2: Pending Inspection
            j2 = JobCard.objects.create(
                job_number='JOB-202608-002',
                customer=c2,
                vehicle=v2,
                assigned_mechanic=mech_user,
                created_by=rec_user,
                status=JobCard.STATUS_PENDING,
                bay_number='bay_2',
                labor_hours=Decimal('1.5'),
                complaint='Check engine light illuminated intermittently on highway. Mild hesitation when accelerating.',
                diagnosis='Pending scan.',
                estimated_cost=Decimal('180.00'),
                estimated_delivery=now + timedelta(days=1),
            )
            j2.services.set([service_objs['SRV-ENG']])

            # Job 3: Waiting for Parts
            j3 = JobCard.objects.create(
                job_number='JOB-202608-003',
                customer=c3,
                vehicle=v3,
                assigned_mechanic=mech_user,
                created_by=manager_user,
                status=JobCard.STATUS_WAITING_PARTS,
                bay_number='lift_a',
                labor_hours=Decimal('3.0'),
                complaint='Steering wheel pulls slightly to right and vehicle vibrates around 80 km/h.',
                diagnosis='Tie rod end loose on passenger side. Awaiting shipment of replacement tie rod assembly.',
                estimated_cost=Decimal('340.00'),
                estimated_delivery=now + timedelta(days=2),
            )
            j3.services.set([service_objs['SRV-ALN']])

            # Job 4: Completed
            j4 = JobCard.objects.create(
                job_number='JOB-202608-004',
                customer=c4,
                vehicle=v4,
                assigned_mechanic=mech_user,
                created_by=rec_user,
                status=JobCard.STATUS_COMPLETED,
                bay_number='bay_3',
                labor_hours=Decimal('1.0'),
                complaint='EV routine safety diagnostics and cabin air sanitization before monsoon season.',
                diagnosis='Battery pack health is 98.4%. Cabin filter replaced, A/C evaporator sanitized.',
                work_notes='Completed full EV diagnostics and test drive. Customer notified for pickup.',
                estimated_cost=Decimal('230.00'),
                estimated_delivery=now - timedelta(hours=1),
            )
            j4.services.set([service_objs['SRV-EV'], service_objs['SRV-AC']])

            # Job 5: Delivered
            j5 = JobCard.objects.create(
                job_number='JOB-202608-005',
                customer=c5,
                vehicle=v5,
                assigned_mechanic=mech_user,
                created_by=manager_user,
                status=JobCard.STATUS_DELIVERED,
                bay_number='wash_bay',
                labor_hours=Decimal('2.0'),
                complaint='Comprehensive diesel oil change, transmission fluid replacement, and full detailing wash.',
                diagnosis='All fluids renewed to factory spec. No leaks detected.',
                estimated_cost=Decimal('420.00'),
                estimated_delivery=now - timedelta(days=2),
            )
            j5.services.set([service_objs['SRV-OIL'], service_objs['SRV-TRANS']])

            self.stdout.write(self.style.SUCCESS("  [+] Job cards & repair workflow initialized."))

            # ─── 7. ESTIMATES & BILLING ──────────────────────────────────────
            # Estimate for Job 2
            est1 = Estimate.objects.create(
                estimate_number='EST-2026-101',
                customer=c2,
                vehicle=v2,
                job_card=j2,
                status=Estimate.STATUS_PENDING_APPROVAL,
                parts_amount=Decimal('120.00'),
                labor_amount=Decimal('60.00'),
                tax_amount=Decimal('9.00'),
                subtotal=Decimal('180.00'),
                total=Decimal('189.00'),
                notes='Quotation for spark plug replacement and OBD-II electronic diagnostic calibration.',
                validity_date=today + timedelta(days=14),
            )
            est1.services.set([service_objs['SRV-ENG']])

            # Estimate for Job 3
            est2 = Estimate.objects.create(
                estimate_number='EST-2026-102',
                customer=c3,
                vehicle=v3,
                job_card=j3,
                status=Estimate.STATUS_SENT,
                parts_amount=Decimal('220.00'),
                labor_amount=Decimal('120.00'),
                tax_amount=Decimal('17.00'),
                subtotal=Decimal('340.00'),
                total=Decimal('357.00'),
                notes='Quotation for 4-wheel alignment and suspension tie-rod assembly.',
                validity_date=today + timedelta(days=10),
            )
            est2.services.set([service_objs['SRV-ALN']])

            # Invoices
            inv1 = Invoice.objects.create(
                invoice_number='INV-2026-501',
                job_card=j5,
                subtotal=Decimal('400.00'),
                tax_amount=Decimal('20.00'),
                total_amount=Decimal('420.00'),
                amount_paid=Decimal('420.00'),
                payment_method=Invoice.METHOD_CARD,
                payment_reference='POS-TXN-88741',
                status=Invoice.STATUS_PAID,
                notes='Full payment received via Visa Debit card.',
                paid_at=now - timedelta(days=2),
            )
            InvoiceLine.objects.create(invoice=inv1, line_type='service', description='Transmission Fluid Flush & Service', quantity=1, unit_price=Decimal('150.00'), service=service_objs['SRV-TRANS'])
            InvoiceLine.objects.create(invoice=inv1, line_type='service', description='Full Synthetic Oil Change & Filter', quantity=1, unit_price=Decimal('75.00'), service=service_objs['SRV-OIL'])
            InvoiceLine.objects.create(invoice=inv1, line_type='part', description='Synthetic Engine Oil 5W-30 (1L)', quantity=6, unit_price=Decimal('18.00'), part=part_objs['PRT-OIL-5W30'])
            InvoiceLine.objects.create(invoice=inv1, line_type='part', description='Oil Filter - Universal', quantity=1, unit_price=Decimal('12.00'), part=part_objs['PRT-FLT-OIL-TY'])
            InvoiceLine.objects.create(invoice=inv1, line_type='manual', description='Detailing & Express Engine Wash', quantity=1, unit_price=Decimal('55.00'))
            inv1.recalculate_totals()

            inv2 = Invoice.objects.create(
                invoice_number='INV-2026-502',
                job_card=j4,
                subtotal=Decimal('230.00'),
                tax_amount=Decimal('11.50'),
                total_amount=Decimal('241.50'),
                amount_paid=Decimal('241.50'),
                payment_method=Invoice.METHOD_BANK,
                payment_reference='EFT-ONLINE-29381',
                status=Invoice.STATUS_PAID,
                notes='Online bank transfer verified.',
                paid_at=now - timedelta(hours=1),
            )
            InvoiceLine.objects.create(invoice=inv2, line_type='service', description='EV Battery Diagnostics & Cooling Check', quantity=1, unit_price=Decimal('110.00'), service=service_objs['SRV-EV'])
            InvoiceLine.objects.create(invoice=inv2, line_type='service', description='A/C System Recharge & Sanitization', quantity=1, unit_price=Decimal('120.00'), service=service_objs['SRV-AC'])
            inv2.recalculate_totals()

            self.stdout.write(self.style.SUCCESS("  [+] Estimates, Invoices & Revenue lines recorded."))

        # ─── 8. APPOINTMENTS SCHEDULE ────────────────────────────────────────
        if not Appointment.objects.exists():
            Appointment.objects.create(
                appointment_number='APT-202608-01',
                customer=c2,
                vehicle=v2,
                appointment_date=today,
                appointment_time='10:00:00',
                reason='Check engine light diagnostic inspection and throttle body cleaning.',
                assigned_mechanic=mech_user,
                status=Appointment.STATUS_SCHEDULED,
                created_by=rec_user,
            )
            Appointment.objects.create(
                appointment_number='APT-202608-02',
                customer=c5,
                vehicle=v5,
                appointment_date=today,
                appointment_time='14:30:00',
                reason='Post-repair courtesy check and tire pressure monitoring sensor reset.',
                assigned_mechanic=mech_user,
                status=Appointment.STATUS_CONFIRMED,
                created_by=rec_user,
            )
            Appointment.objects.create(
                appointment_number='APT-202608-03',
                customer=c3,
                vehicle=v3,
                appointment_date=today + timedelta(days=1),
                appointment_time='11:00:00',
                reason='Scheduled tie-rod replacement and laser alignment installation.',
                assigned_mechanic=mech_user,
                status=Appointment.STATUS_CONFIRMED,
                created_by=rec_user,
            )

            self.stdout.write(self.style.SUCCESS("  [+] Active appointments scheduled."))

        self.stdout.write(self.style.SUCCESS("[OK] Full workshop demonstration dataset is ready and operational!"))
