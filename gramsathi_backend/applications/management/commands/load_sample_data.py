"""
Management command to load sample data for demo/testing.
Usage: python manage.py load_sample_data
"""
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from schemes.models import Scheme
from users.models import Villager
from applications.models import Application
import hashlib


class Command(BaseCommand):
    help = 'Load sample data for GramSathi demo'

    def handle(self, *args, **options):
        self.stdout.write("🌱 Loading GramSathi sample data...\n")

        # 1. Create admin superuser
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser(
                username='admin',
                email='admin@gramsathi.in',
                password='admin123',
                is_staff=True,
            )
            self.stdout.write("✅ Admin user created (admin / admin123)")
        else:
            self.stdout.write("⏩ Admin user already exists")

        # 2. Create schemes
        schemes_data = [
            {
                'name': 'PM Awas Yojana (PMAY)',
                'description': 'Housing for All — provides financial assistance for construction of pucca houses to eligible rural households.',
                'eligibility': 'Households with no pucca house, BPL families, SC/ST/OBC minorities.',
            },
            {
                'name': 'PM Kisan Samman Nidhi',
                'description': 'Direct income support of ₹6,000 per year in three installments to all farmer families.',
                'eligibility': 'All farmer families with cultivable land.',
            },
            {
                'name': 'MGNREGA Job Card',
                'description': 'Mahatma Gandhi National Rural Employment Guarantee — 100 days guaranteed employment per year.',
                'eligibility': 'Any rural adult willing to do unskilled manual work.',
            },
            {
                'name': 'Ration Card (NFSA)',
                'description': 'Subsidized food grains under National Food Security Act at ₹1-3/kg.',
                'eligibility': 'BPL families, Antyodaya households.',
            },
            {
                'name': 'Ujjwala Yojana',
                'description': 'Free LPG connection for women from BPL households.',
                'eligibility': 'Women from BPL families who do not have LPG connection.',
            },
        ]

        for data in schemes_data:
            scheme, created = Scheme.objects.get_or_create(
                name=data['name'],
                defaults=data,
            )
            status_icon = "✅" if created else "⏩"
            self.stdout.write(f"{status_icon} Scheme: {scheme.name}")

        # 3. Create sample villagers
        villagers_data = [
            {'name': 'Ramesh Pradhan', 'phone': '9876543210', 'aadhaar': '123456789012', 'village': 'Sundarpur'},
            {'name': 'Sita Kumari', 'phone': '8765432109', 'aadhaar': '234567890123', 'village': 'Chandanpur'},
            {'name': 'Balaram Sahu', 'phone': '7654321098', 'aadhaar': '345678901234', 'village': 'Nilgiri'},
            {'name': 'Laxmi Dei', 'phone': '6543210987', 'aadhaar': '456789012345', 'village': 'Gopinathpur'},
        ]

        villager_objects = []
        for data in villagers_data:
            hashed = hashlib.sha256(data['aadhaar'].encode()).hexdigest()
            villager, created = Villager.objects.get_or_create(
                hashed_aadhaar=hashed,
                defaults={
                    'name': data['name'],
                    'phone': data['phone'],
                    'village': data['village'],
                }
            )
            villager_objects.append(villager)
            status_icon = "✅" if created else "⏩"
            self.stdout.write(f"{status_icon} Villager: {villager.name}")

        # 4. Create sample applications
        schemes = list(Scheme.objects.all())
        if schemes and villager_objects:
            apps_data = [
                {'villager': villager_objects[0], 'scheme': schemes[0], 'status': 'Pending'},
                {'villager': villager_objects[1], 'scheme': schemes[1], 'status': 'Approved', 'remarks': 'All documents verified.'},
                {'villager': villager_objects[2], 'scheme': schemes[2], 'status': 'Rejected', 'remarks': 'Incomplete documents. Please resubmit.'},
                {'villager': villager_objects[3], 'scheme': schemes[3], 'status': 'Pending'},
                {'villager': villager_objects[0], 'scheme': schemes[4], 'status': 'Approved', 'remarks': 'Eligible under BPL category.'},
            ]

            for data in apps_data:
                app, created = Application.objects.get_or_create(
                    villager=data['villager'],
                    scheme=data['scheme'],
                    defaults={
                        'status': data['status'],
                        'remarks': data.get('remarks', ''),
                    }
                )
                status_icon = "✅" if created else "⏩"
                self.stdout.write(
                    f"{status_icon} Application: {app.villager.name} → {app.scheme.name} [{app.status}] | Tracking: {app.tracking_id}"
                )

        self.stdout.write(self.style.SUCCESS("\n🎉 Sample data loaded successfully!"))
        self.stdout.write(self.style.SUCCESS("   Admin login: admin / admin123"))
