import os

from django.core.management.base import BaseCommand, CommandError

from accounts.models import User
from services.models import Service, ServiceCategory
from staff.models import StaffProfile


CATALOG = [
    {
        "name": "Hair Studio",
        "description": "Precision cuts, tailored styling, nourishing treatments, and botanical color.",
        "display_order": 1,
        "services": [
            (
                "Signature Haircut & Blowout",
                "Consultation, precision cut tailored to your face shape, scalp cleanse, and signature blowout finish.",
                60,
                "1200.00",
                True,
            ),
            (
                "Dimensional Balayage",
                "Hand-painted sun-kissed highlights blended smoothly with a bond-building gloss treatment.",
                150,
                "4800.00",
                True,
            ),
            (
                "Botanical Repair Ritual",
                "Deep-conditioning keratin and argan infusion to restore shine, elasticity, and softness.",
                45,
                "1600.00",
                False,
            ),
        ],
    },
    {
        "name": "Skin & Facial",
        "description": "Calm, results-driven facials crafted for hydration, radiance, and skin barrier health.",
        "display_order": 2,
        "services": [
            (
                "Radiance Hydraglow Facial",
                "Gentle exfoliation, lymphatic massage, and vitamin-rich hydration tailored to your skin type.",
                60,
                "2400.00",
                True,
            ),
            (
                "Clarifying Detox Facial",
                "Deep pore purification with clay therapy and soothing chamomile mist for balanced skin.",
                75,
                "2800.00",
                False,
            ),
        ],
    },
    {
        "name": "Nails & Spa",
        "description": "Unrushed manicures, restorative pedicures, and mindful aromatherapy relaxation.",
        "display_order": 3,
        "services": [
            (
                "Atelier Gel Manicure",
                "Detailed cuticle care, nail shaping, mineral soak, and chip-resistant gel polish.",
                45,
                "1100.00",
                True,
            ),
            (
                "Restorative Spa Pedicure",
                "Warm herbal soak, gentle exfoliation, nourishing foot mask, and relaxing lower-leg massage.",
                60,
                "1500.00",
                True,
            ),
            (
                "Aromatherapy Head & Shoulder Relief",
                "Slow-paced tension release using warm essential oils to ease neck, scalp, and shoulder fatigue.",
                45,
                "1400.00",
                True,
            ),
        ],
    },
]

DEMO_STAFF = [
    {
        "username": "ananya_stylist",
        "first_name": "Ananya",
        "last_name": "Mehta",
        "email": "ananya@studioflow.local",
        "title": "Creative Hair Director",
        "specialty": "Precision cuts & dimensional color",
        "bio": "Specializes in effortless, low-maintenance cuts and warm, natural color blends.",
        "experience_years": 8,
        "working_days": "Tue – Sat",
    },
    {
        "username": "rohan_therapist",
        "first_name": "Rohan",
        "last_name": "Patel",
        "email": "rohan@studioflow.local",
        "title": "Lead Skin Specialist",
        "specialty": "Barrier-first facials & scalp therapy",
        "bio": "Combines clinical skin diagnostics with restorative facial massage techniques.",
        "experience_years": 6,
        "working_days": "Wed – Sun",
    },
    {
        "username": "meera_artist",
        "first_name": "Meera",
        "last_name": "Desai",
        "email": "meera@studioflow.local",
        "title": "Nail & Spa Curator",
        "specialty": "Minimalist gel artistry & spa rituals",
        "bio": "Focuses on healthy natural nails, clean botanical care, and calm client experiences.",
        "experience_years": 5,
        "working_days": "Tue – Sun",
    },
]


class Command(BaseCommand):
    help = "Seed StudioFlow service categories and services (and optionally demo staff with env password)."

    def add_arguments(self, parser):
        parser.add_argument(
            "--create-demo-staff",
            action="store_true",
            help="Also create demo staff profiles using STUDIOFLOW_DEMO_PASSWORD from the environment.",
        )

    def handle(self, *args, **options):
        cat_count = 0
        svc_count = 0
        for cat_data in CATALOG:
            category, created = ServiceCategory.objects.update_or_create(
                name=cat_data["name"],
                defaults={
                    "description": cat_data["description"],
                    "display_order": cat_data["display_order"],
                },
            )
            if created:
                cat_count += 1
            for name, desc, duration, price, featured in cat_data["services"]:
                _, svc_created = Service.objects.update_or_create(
                    category=category,
                    name=name,
                    defaults={
                        "description": desc,
                        "duration_minutes": duration,
                        "price": price,
                        "is_featured": featured,
                        "is_active": True,
                    },
                )
                if svc_created:
                    svc_count += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Catalog seeded: {cat_count} new categories, {svc_count} new services."
            )
        )

        if options["create_demo_staff"]:
            demo_password = os.getenv("STUDIOFLOW_DEMO_PASSWORD", "").strip()
            if not demo_password:
                raise CommandError(
                    "Set STUDIOFLOW_DEMO_PASSWORD in your local environment before using --create-demo-staff."
                )
            staff_count = 0
            for item in DEMO_STAFF:
                user, created = User.objects.get_or_create(
                    username=item["username"],
                    defaults={
                        "first_name": item["first_name"],
                        "last_name": item["last_name"],
                        "email": item["email"],
                        "role": User.Role.STAFF,
                    },
                )
                if created:
                    user.set_password(demo_password)
                    user.save()
                StaffProfile.objects.update_or_create(
                    user=user,
                    defaults={
                        "title": item["title"],
                        "specialty": item["specialty"],
                        "bio": item["bio"],
                        "experience_years": item["experience_years"],
                        "working_days": item["working_days"],
                        "is_available": True,
                    },
                )
                if created:
                    staff_count += 1
            self.stdout.write(self.style.SUCCESS(f"Demo staff seeded: {staff_count} new staff accounts."))
