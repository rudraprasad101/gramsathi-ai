"""
Management command: setup_admin
================================
Creates the default admin superuser (admin / admin123) if it doesn't exist.
Also creates default Scheme entries so the apply form works out of the box.
Run once after first migration:
    python manage.py setup_admin
"""
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model


class Command(BaseCommand):
    help = 'Create default admin superuser and sample schemes for local dev'

    def handle(self, *args, **options):
        User = get_user_model()

        # ── Create superuser ──────────────────────────────────────────────
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser(
                username='admin',
                email='admin@gramsathi.local',
                password='admin123',
            )
            self.stdout.write(self.style.SUCCESS(
                '[OK] Superuser created: admin / admin123'
            ))
        else:
            # Ensure password and flags are always correct
            u = User.objects.get(username='admin')
            u.set_password('admin123')
            u.is_active = True
            u.is_staff = True
            u.is_superuser = True
            u.save()
            self.stdout.write(self.style.SUCCESS(
                '[OK] Superuser "admin" verified and password set to admin123.'
            ))

        # ── Create default Schemes if none exist ──────────────────────────
        try:
            from schemes.models import Scheme
            if not Scheme.objects.exists():
                schemes = [
                    {
                        'name': 'PM Awas Yojana',
                        'description': 'Pradhan Mantri Awas Yojana — housing assistance for BPL families.',
                        'eligibility': 'BPL families without a pucca house',
                        'is_active': True,
                    },
                    {
                        'name': 'PM Kisan Samman Nidhi',
                        'description': 'Direct income support of ₹6,000/year to small and marginal farmers.',
                        'eligibility': 'Small/marginal farmers with landholding ≤2 hectares',
                        'is_active': True,
                    },
                    {
                        'name': 'Ayushman Bharat',
                        'description': 'Health insurance cover of ₹5 lakh/year per family for secondary & tertiary care.',
                        'eligibility': 'SECC database beneficiaries',
                        'is_active': True,
                    },
                    {
                        'name': 'PM Ujjwala Yojana',
                        'description': 'Free LPG connection to women from BPL households.',
                        'eligibility': 'Women from BPL households not already holding LPG connection',
                        'is_active': True,
                    },
                    {
                        'name': 'MGNREGA',
                        'description': 'Guaranteed 100 days of wage employment per year to rural households.',
                        'eligibility': 'Any rural household whose adult members volunteer to do unskilled manual work',
                        'is_active': True,
                    },
                ]
                for s in schemes:
                    Scheme.objects.create(**s)
                self.stdout.write(self.style.SUCCESS(
                    f'[OK] Created {len(schemes)} default schemes.'
                ))
            else:
                count = Scheme.objects.count()
                self.stdout.write(self.style.WARNING(
                    f'[SKIP] {count} scheme(s) already exist.'
                ))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'[ERROR] Error creating schemes: {e}'))
