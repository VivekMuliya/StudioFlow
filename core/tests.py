from datetime import timedelta

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from accounts.models import User
from appointments.models import Appointment
from core.models import ContactInquiry
from customers.models import CustomerProfile
from services.models import Service, ServiceCategory
from staff.models import StaffProfile


class StudioFlowTests(TestCase):
    def setUp(self):
        self.category_hair = ServiceCategory.objects.create(
            name="Hair Studio", description="Cuts and styling", display_order=1
        )
        self.category_skin = ServiceCategory.objects.create(
            name="Skin & Facial", description="Facials and glow", display_order=2
        )
        self.service_cut = Service.objects.create(
            category=self.category_hair,
            name="Signature Haircut",
            description="Tailored haircut and blowout finish.",
            duration_minutes=60,
            price="1200.00",
            is_featured=True,
            is_active=True,
        )
        self.service_facial = Service.objects.create(
            category=self.category_skin,
            name="Radiance Facial",
            description="Hydrating botanical facial.",
            duration_minutes=45,
            price="2400.00",
            is_featured=False,
            is_active=True,
        )
        self.service_inactive = Service.objects.create(
            category=self.category_skin,
            name="Archived Treatment",
            description="Not currently available.",
            duration_minutes=45,
            price="999.00",
            is_active=False,
        )
        self.staff_user = User.objects.create_user(
            username="ananya_stylist",
            email="stylist1@studioflow.local",
            password="StrongTestPassword!9",
            first_name="Ananya",
            last_name="Mehta",
            role=User.Role.STAFF,
        )
        self.staff_profile = StaffProfile.objects.create(
            user=self.staff_user,
            title="Creative Director",
            specialty="Precision cuts",
            bio="Experienced stylist focused on effortless shapes.",
            experience_years=8,
            is_available=True,
        )
        self.customer_user = User.objects.create_user(
            username="client1",
            email="client1@studioflow.local",
            password="StrongTestPassword!9",
            first_name="Priya",
            last_name="Shah",
            role=User.Role.CUSTOMER,
        )
        self.customer_profile = CustomerProfile.objects.create(user=self.customer_user)
        self.admin_user = User.objects.create_user(
            username="studioadmin",
            email="admin@studioflow.local",
            password="StrongTestPassword!9",
            first_name="Admin",
            role=User.Role.ADMIN,
        )

    # ---- Public pages & Week 2 navigation/layout ----
    def test_public_pages_return_200(self):
        urls = [
            reverse("core:home"),
            reverse("core:about"),
            reverse("core:contact"),
            reverse("services:list"),
            reverse("services:detail", kwargs={"slug": self.service_cut.slug}),
            reverse("staff:list"),
            reverse("staff:detail", kwargs={"pk": self.staff_profile.pk}),
            reverse("accounts:login"),
            reverse("accounts:register"),
        ]
        for url in urls:
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertEqual(response.status_code, 200)

    def test_home_layout_navigation_images_and_schedule(self):
        response = self.client.get(reverse("core:home"))
        self.assertContains(response, "StudioFlow")
        self.assertContains(response, self.service_cut.name)
        self.assertContains(response, 'name="viewport"')
        self.assertContains(response, "images/hero-studio.jpg")
        self.assertContains(response, "images/service-haircut.jpg")
        self.assertContains(response, "Skip to main content")
        self.assertContains(response, reverse("appointments:book"))
        self.assertContains(response, "Tuesday – Friday")
        self.assertContains(response, "tel:+919800000000")

    def test_about_and_staff_pages_render_salon_info_and_booking_links(self):
        about_resp = self.client.get(reverse("core:about"))
        self.assertContains(about_resp, "What Guides Every Visit")
        self.assertContains(about_resp, "Opening Hours")

        staff_resp = self.client.get(reverse("staff:list"))
        self.assertContains(staff_resp, self.staff_profile.display_name)
        self.assertContains(staff_resp, f"?staff={self.staff_profile.pk}")
        self.assertContains(staff_resp, "images/service-haircut.jpg")

        detail_resp = self.client.get(
            reverse("staff:detail", kwargs={"pk": self.staff_profile.pk})
        )
        self.assertContains(detail_resp, self.staff_profile.bio)
        self.assertContains(detail_resp, f"?staff={self.staff_profile.pk}")

    def test_inactive_service_detail_returns_404(self):
        response = self.client.get(
            reverse("services:detail", kwargs={"slug": self.service_inactive.slug})
        )
        self.assertEqual(response.status_code, 404)

    def test_service_filtering_sorting_and_invalid_params(self):
        response = self.client.get(
            reverse("services:list"), {"category": self.category_hair.slug}
        )
        self.assertContains(response, self.service_cut.name)
        self.assertContains(response, "All (2)")

        # Price descending puts Radiance Facial (2400) before Signature Haircut (1200)
        desc = self.client.get(reverse("services:list"), {"sort": "price_desc"})
        content = desc.content.decode("utf-8")
        self.assertLess(content.index("Radiance Facial"), content.index("Signature Haircut"))

        # Duration ascending puts Radiance Facial (45m) before Signature Haircut (60m)
        dur = self.client.get(reverse("services:list"), {"sort": "duration"})
        dur_content = dur.content.decode("utf-8")
        self.assertLess(dur_content.index("Radiance Facial"), dur_content.index("Signature Haircut"))

        # Unknown sort key falls back safely
        bad_sort = self.client.get(reverse("services:list"), {"sort": "invalid_key"})
        self.assertEqual(bad_sort.status_code, 200)

        response_search = self.client.get(reverse("services:list"), {"q": "nonexistent"})
        self.assertContains(response_search, "No matching services found")

        response_unknown_cat = self.client.get(
            reverse("services:list"), {"category": "does-not-exist"}
        )
        self.assertContains(response_unknown_cat, "No matching services found")

    # ---- Contact form validation (including Week 2 topic & phone) ----
    def test_contact_form_valid_and_invalid(self):
        invalid = self.client.post(
            reverse("core:contact"),
            {
                "name": "A",
                "email": "not-an-email",
                "phone": "abc-123",
                "topic": "booking",
                "subject": "Hello",
                "message": "Short",
            },
        )
        self.assertEqual(invalid.status_code, 200)
        self.assertContains(invalid, "valid phone number")
        self.assertEqual(ContactInquiry.objects.count(), 0)

        valid = self.client.post(
            reverse("core:contact"),
            {
                "name": "Test User",
                "email": "test@example.com",
                "phone": "+91 98765 43210",
                "topic": ContactInquiry.Topic.BOOKING,
                "subject": "Booking inquiry",
                "message": "I would like to know your weekend availability.",
            },
        )
        self.assertRedirects(valid, reverse("core:contact"))
        self.assertEqual(ContactInquiry.objects.count(), 1)
        inquiry = ContactInquiry.objects.first()
        self.assertEqual(inquiry.topic, ContactInquiry.Topic.BOOKING)
        self.assertEqual(inquiry.phone, "+91 98765 43210")

    # ---- Booking pre-selection via query params ----
    def test_booking_preselects_service_and_staff_safely(self):
        self.client.force_login(self.customer_user)
        resp = self.client.get(
            reverse("appointments:book"),
            {"service": self.service_cut.slug, "staff": str(self.staff_profile.pk)},
        )
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.context["form"].initial["service"], self.service_cut)
        self.assertEqual(resp.context["form"].initial["staff_member"], self.staff_profile)

        # Invalid non-numeric staff param must not crash
        bad = self.client.get(reverse("appointments:book"), {"staff": "not-a-number"})
        self.assertEqual(bad.status_code, 200)

    # ---- Accounts & auth ----
    def test_registration_assigns_customer_role_and_blocks_duplicate_email(self):
        dup = self.client.post(
            reverse("accounts:register"),
            {
                "username": "newuser1",
                "first_name": "New",
                "last_name": "User",
                "email": "CLIENT1@STUDIOFLOW.LOCAL",
                "phone": "9999999999",
                "password1": "ComplexPass!2026",
                "password2": "ComplexPass!2026",
            },
        )
        self.assertEqual(dup.status_code, 200)
        self.assertFalse(User.objects.filter(username="newuser1").exists())

        ok = self.client.post(
            reverse("accounts:register"),
            {
                "username": "newuser2",
                "first_name": "Kavya",
                "last_name": "Rao",
                "email": "kavya@example.com",
                "phone": "9876543210",
                "password1": "ComplexPass!2026",
                "password2": "ComplexPass!2026",
            },
        )
        self.assertRedirects(ok, reverse("accounts:profile"))
        user = User.objects.get(username="newuser2")
        self.assertEqual(user.role, User.Role.CUSTOMER)
        self.assertTrue(CustomerProfile.objects.filter(user=user).exists())

    def test_logout_requires_post(self):
        self.client.force_login(self.customer_user)
        get_resp = self.client.get(reverse("accounts:logout"))
        self.assertEqual(get_resp.status_code, 405)

        post_resp = self.client.post(reverse("accounts:logout"))
        self.assertRedirects(post_resp, reverse("core:home"))

    def test_profile_rejects_invalid_avatar_content_type(self):
        self.client.force_login(self.customer_user)
        fake_file = SimpleUploadedFile("note.txt", b"hello", content_type="text/plain")
        resp = self.client.post(
            reverse("accounts:profile"),
            {
                "first_name": "Priya",
                "last_name": "Shah",
                "email": "client1@studioflow.local",
                "phone": "9876543210",
                "avatar": fake_file,
            },
        )
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Upload a valid image")

    # ---- Permissions & access control ----
    def test_protected_routes_redirect_anonymous_users(self):
        protected = [
            reverse("accounts:profile"),
            reverse("customers:dashboard"),
            reverse("appointments:list"),
            reverse("appointments:book"),
            reverse("admin_management:dashboard"),
        ]
        for url in protected:
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertEqual(response.status_code, 302)
                self.assertIn(reverse("accounts:login"), response["Location"])

    def test_admin_management_denies_customer_and_staff(self):
        for user in (self.customer_user, self.staff_user):
            self.client.force_login(user)
            response = self.client.get(reverse("admin_management:dashboard"))
            self.assertEqual(response.status_code, 403)

    def test_admin_management_allows_studio_admin(self):
        self.client.force_login(self.admin_user)
        response = self.client.get(reverse("admin_management:dashboard"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "StudioFlow Admin Management")

    # ---- Appointments validation & scoping ----
    def test_appointment_booking_rejects_past_date_and_accepts_future(self):
        self.client.force_login(self.customer_user)
        past = timezone.localdate() - timedelta(days=2)
        bad = self.client.post(
            reverse("appointments:book"),
            {
                "service": self.service_cut.pk,
                "staff_member": self.staff_profile.pk,
                "appointment_date": past.isoformat(),
                "appointment_time": "11:00",
                "notes": "Morning slot please",
            },
        )
        self.assertEqual(bad.status_code, 200)
        self.assertContains(bad, "today or a future date")
        self.assertEqual(Appointment.objects.count(), 0)

        future = timezone.localdate() + timedelta(days=2)
        good = self.client.post(
            reverse("appointments:book"),
            {
                "service": self.service_cut.pk,
                "staff_member": self.staff_profile.pk,
                "appointment_date": future.isoformat(),
                "appointment_time": "11:00",
                "notes": "Morning slot please",
            },
        )
        self.assertRedirects(good, reverse("appointments:list"))
        self.assertEqual(Appointment.objects.count(), 1)
        appt = Appointment.objects.first()
        self.assertEqual(appt.customer, self.customer_profile)
        self.assertEqual(appt.status, Appointment.Status.PENDING)
