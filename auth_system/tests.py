from django.test import TestCase
from django.contrib.auth.models import User
from django.core import mail
from django.test import override_settings
from django.urls import reverse
from django.template.loader import render_to_string
from urllib.parse import urlsplit
from unittest.mock import patch

from library.models import Books, BorrowedBooks

from .models import Customer, CustomerStatus


class DashboardTests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_user(
            username="admin",
            password="test-password",
            is_superuser=True,
        )
        self.member_user = User.objects.create_user(
            username="reader",
            password="test-password",
            first_name="Avery",
        )
        self.member = Customer.objects.create(
            user=self.member_user,
            userSerial="u001",
            phone="5550100",
        )
        self.member_status = CustomerStatus.objects.create(
            mandatoryDetail=self.member,
            borrowed=1,
            returned=1,
        )
        self.lent_book = Books.objects.create(
            title="The Lantern",
            author="A. Writer",
            book_type="NOVEL",
            book_serial="nv0001",
            is_lended=True,
            lender_name="Avery",
            lender_serial=self.member.userSerial,
            lender_phone=self.member.phone,
        )
        self.returned_book = Books.objects.create(
            title="River Notes",
            author="B. Writer",
            book_type="ESSAY",
            book_serial="es0001",
        )
        BorrowedBooks.objects.create(
            customer=self.member,
            user=self.member_user,
            book=self.lent_book,
        )
        BorrowedBooks.objects.create(
            customer=self.member,
            user=self.member_user,
            book=self.returned_book,
            is_returned=True,
        )

    def test_admin_dashboard_shows_book_details(self):
        self.client.force_login(self.admin)

        response = self.client.get(reverse("home"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "The Lantern")
        self.assertContains(response, "Novel")
        self.assertContains(response, "nv0001")
        self.assertContains(response, "Avery")

    def test_member_dashboard_shows_borrowing_activity(self):
        self.client.force_login(self.member_user)

        response = self.client.get(reverse("home"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "The Lantern")
        self.assertContains(response, "River Notes")
        self.assertContains(response, "Novel")
        self.assertContains(response, "nv0001")
        self.assertContains(response, "Returned")


class AccountDetailsTests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_user(
            username="catalog-admin",
            password="test-password",
            is_superuser=True,
        )
        self.member_user = User.objects.create_user(
            username="account-reader",
            password="test-password",
            first_name="Morgan",
            last_name="Reader",
        )
        self.member = Customer.objects.create(
            user=self.member_user,
            userSerial="u021",
            phone="5550121",
        )
        self.member_status = CustomerStatus.objects.create(
            mandatoryDetail=self.member,
            borrowed=2,
            returned=3,
        )
        Books.objects.create(
            title="Novel One",
            author="A. Writer",
            book_type="NOVEL",
            book_serial="nv0001",
        )
        Books.objects.create(
            title="Story One",
            author="B. Writer",
            book_type="STORY",
            book_serial="st0001",
        )

    def test_admin_account_details_renders_category_counts(self):
        self.client.force_login(self.admin)

        response = self.client.get(reverse("accountDetails"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Library collection")
        self.assertContains(response, "All books")
        self.assertContains(response, "Novels")
        self.assertContains(response, "Stories")
        self.assertEqual(response.context["books_count"], 2)
        self.assertEqual(response.context["novels_count"], 1)
        self.assertEqual(response.context["stories_count"], 1)

    def test_member_account_details_renders_profile_and_activity(self):
        self.client.force_login(self.member_user)

        response = self.client.get(reverse("accountDetails"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Morgan Reader")
        self.assertContains(response, self.member.userSerial)
        self.assertContains(response, self.member.phone)
        self.assertContains(response, reverse("library_card"))
        self.assertContains(response, "Change password")
        self.assertEqual(response.context["customer_status"], self.member_status)

    def test_anonymous_account_details_redirects_to_login(self):
        response = self.client.get(reverse("accountDetails"))

        self.assertRedirects(response, reverse("login"))


class PasswordChangeTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="password-reader",
            password="Original-Strong-Password-834!",
        )
        self.client.force_login(self.user)

    def test_password_change_updates_password_and_keeps_session(self):
        response = self.client.post(
            reverse("change_password"),
            {
                "password_current": "Original-Strong-Password-834!",
                "password_new": "Updated-Strong-Password-735!",
                "password_new_confirm": "Updated-Strong-Password-735!",
            },
        )

        self.assertEqual(response.status_code, 302)
        self.assertEqual(response["Location"], reverse("home"))
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password("Updated-Strong-Password-735!"))
        self.assertEqual(self.client.get(reverse("change_password")).status_code, 200)

    def test_password_change_rejects_mismatched_confirmation(self):
        response = self.client.post(
            reverse("change_password"),
            {
                "password_current": "Original-Strong-Password-834!",
                "password_new": "Updated-Strong-Password-735!",
                "password_new_confirm": "Different-Strong-Password-735!",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "The new passwords do not match.")
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password("Original-Strong-Password-834!"))


class PasswordResetTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="reset-reader",
            email="reset-reader@example.com",
            password="Original-Strong-Password-834!",
        )

    @override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
    def test_email_reset_link_sets_new_password(self):
        response = self.client.post(
            reverse("forgot_password"),
            {"email": self.user.email},
        )

        self.assertRedirects(response, reverse("password_reset_done"))
        self.assertEqual(len(mail.outbox), 1)
        reset_link = next(
            line for line in mail.outbox[0].body.splitlines()
            if "/password-reset/" in line
        )
        reset_path = urlsplit(reset_link).path

        response = self.client.get(reset_path, follow=True)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Choose a new password")
        reset_path = response.wsgi_request.path

        response = self.client.post(
            reset_path,
            {
                "new_password1": "Reset-Strong-Password-946!",
                "new_password2": "Reset-Strong-Password-946!",
            },
        )

        self.assertRedirects(response, reverse("password_reset_complete"))
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password("Reset-Strong-Password-946!"))

    @override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
    def test_unknown_email_gets_same_confirmation_page_without_sending_email(self):
        response = self.client.post(
            reverse("forgot_password"),
            {"email": "not-registered@example.com"},
        )

        self.assertRedirects(response, reverse("password_reset_done"))
        self.assertEqual(len(mail.outbox), 0)


class LibraryCardTests(TestCase):
    def test_library_card_includes_member_email_and_policies(self):
        user = User.objects.create_user(
            username="card-reader",
            password="test-password",
            first_name="Casey",
            email="casey@example.com",
        )
        customer = Customer.objects.create(
            user=user,
            userSerial="u031",
            phone="5550131",
        )
        self.client.force_login(user)

        with patch("auth_system.views.card_png", return_value=b"test-image") as card_png:
            response = self.client.get(reverse("library_card"))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Content-Type"], "image/png")
        template_name, context = card_png.call_args.args
        self.assertEqual(context["email"], user.email)

        rendered_card = render_to_string(template_name, context)
        self.assertIn(user.email, rendered_card)
        self.assertIn("14 days", rendered_card)
        self.assertIn("৳2.50 per book, per day", rendered_card)
        self.assertIn("3 books at a time", rendered_card)
        self.assertIn("৳20", rendered_card)
        self.assertIn("any lost or damaged books", rendered_card)
        self.assertIn("non-transferable", rendered_card)
        self.assertEqual(customer.userSerial, context["serial"])
