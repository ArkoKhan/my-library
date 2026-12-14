from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse

from auth_system.models import Customer, CustomerStatus

from .models import Books, BorrowedBooks, BookShelf, ShelfItem


class LendingTests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_user(
            username="admin",
            password="test-password",
            is_staff=True,
            is_superuser=True,
        )
        self.member_user = User.objects.create_user(
            username="reader",
            password="test-password",
            first_name="Avery",
            last_name="Reader",
        )
        self.member = Customer.objects.create(
            user=self.member_user,
            userSerial="u001",
            phone="5550100",
        )
        self.status = CustomerStatus.objects.create(mandatoryDetail=self.member)
        self.book = Books.objects.create(
            title="A Test Book",
            author="A. Writer",
            book_type="NOVEL",
            book_serial="nv0000",
        )
        self.client.force_login(self.admin)

    def test_book_list_renders_a_book_specific_lend_form(self):
        response = self.client.get(
            reverse("showBooks", kwargs={"category": "All Books"})
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(
            response,
            f'name="book_pk" value="{self.book.pk}"',
            html=False,
        )
        self.assertContains(response, self.book.book_serial)
        self.assertContains(response, "Novel")
        self.assertContains(response, 'class="flex flex-wrap items-end gap-3"', html=False)
        self.assertContains(
            response,
            f'href="#" aria-label="Delete {self.book.title}"',
            html=False,
        )

    def test_book_category_uses_the_model_choice_value(self):
        response = self.client.get(
            reverse("showBooks", kwargs={"category": "Novel"})
        )

        self.assertContains(response, self.book.title)
        self.assertEqual(response.context["count"], 1)

    def test_search_finds_books_by_title_author_serial_and_book_type(self):
        short_story = Books.objects.create(
            title="A Different Title",
            author="B. Reader",
            book_type="SHORT",
            book_serial="ss0042",
        )

        for query in ("Test Book", "Writer", "nv0000", "NOVEL"):
            with self.subTest(query=query):
                response = self.client.get(reverse("searchBooks"), {"q": query})
                self.assertEqual(response.status_code, 200)
                self.assertContains(response, self.book.title)
                self.assertEqual(response.context["count"], 1)

        response = self.client.get(reverse("searchBooks"), {"q": "Short Stories"})
        self.assertContains(response, short_story.title)
        self.assertEqual(response.context["count"], 1)

    def test_search_form_is_available_on_shared_pages_and_keeps_query(self):
        response = self.client.get(reverse("searchBooks"), {"q": self.book.title})

        self.assertContains(response, 'method="GET"', html=False)
        self.assertContains(response, f'action="{reverse("searchBooks")}"', html=False)
        self.assertContains(response, 'name="q"', html=False)
        self.assertContains(response, f'value="{self.book.title}"', html=False)

    def test_empty_search_lists_all_books(self):
        response = self.client.get(reverse("searchBooks"))

        self.assertContains(response, self.book.title)
        self.assertEqual(response.context["count"], 1)

    def test_add_book_saves_a_serial_from_its_category(self):
        response = self.client.post(
            reverse("addBook"),
            {
                "title": "Another Book",
                "author": "B. Writer",
                "book_type": "NOVEL",
            },
        )

        self.assertRedirects(response, reverse("addBook"))
        self.assertTrue(
            Books.objects.filter(title="Another Book", book_serial="nv0001").exists()
        )

    def test_lending_updates_the_book_and_member_status(self):
        response = self.client.post(
            reverse("lendBook"),
            {
                "book_pk": self.book.pk,
                "lender_serial": self.member.userSerial,
                "lender_phone": self.member.phone,
                "next": reverse("showBooks", kwargs={"category": "All Books"}),
            },
            follow=True,
        )

        self.assertEqual(response.status_code, 200)
        self.book.refresh_from_db()
        self.status.refresh_from_db()
        self.assertTrue(self.book.is_lended)
        self.assertEqual(self.book.lender_name, "Avery Reader")
        self.assertEqual(self.book.lender_serial, self.member.userSerial)
        self.assertEqual(self.book.lender_phone, self.member.phone)
        self.assertEqual(self.status.borrowed, 1)
        self.assertTrue(BorrowedBooks.objects.filter(book=self.book, customer=self.member).exists())
        self.assertContains(response, "Avery Reader")

    def test_available_book_with_an_existing_loan_can_be_lent_again(self):
        previous_loan = BorrowedBooks.objects.create(
            customer=self.member,
            user=self.member_user,
            book=self.book,
            is_returned=True,
        )
        new_user = User.objects.create_user(
            username="new-reader",
            password="test-password",
            first_name="Jordan",
            last_name="Reader",
        )
        new_member = Customer.objects.create(
            user=new_user,
            userSerial="u002",
            phone="5550101",
        )
        new_status = CustomerStatus.objects.create(mandatoryDetail=new_member)

        response = self.client.post(
            reverse("lendBook"),
            {
                "book_pk": self.book.pk,
                "lender_serial": new_member.userSerial,
                "lender_phone": new_member.phone,
                "next": reverse("showBooks", kwargs={"category": "All Books"}),
            },
            follow=True,
        )

        self.assertEqual(response.status_code, 200)
        self.book.refresh_from_db()
        previous_loan.refresh_from_db()
        new_status.refresh_from_db()
        self.assertTrue(self.book.is_lended)
        self.assertEqual(self.book.lender_name, "Jordan Reader")
        self.assertEqual(self.book.lender_serial, new_member.userSerial)
        self.assertEqual(self.book.lender_phone, new_member.phone)
        self.assertEqual(previous_loan.customer, new_member)
        self.assertFalse(previous_loan.is_returned)
        self.assertEqual(BorrowedBooks.objects.filter(book=self.book).count(), 1)
        self.assertEqual(new_status.borrowed, 1)

    def test_return_button_is_visible_only_to_admin_for_lent_books(self):
        self.book.is_lended = True
        self.book.save(update_fields=["is_lended"])

        admin_response = self.client.get(
            reverse("showBooks", kwargs={"category": "All Books"})
        )
        self.assertContains(admin_response, "Return")

        self.client.force_login(self.member_user)
        member_response = self.client.get(
            reverse("showBooks", kwargs={"category": "All Books"})
        )
        self.assertNotContains(member_response, "Return")


class BookshelfTests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_user(
            username="shelf-admin",
            password="test-password",
            is_superuser=True,
        )
        self.book = Books.objects.create(
            title="A Shelf Book",
            author="A. Writer",
            book_type="NOVEL",
            book_serial="nv0001",
        )
        self.shelf = BookShelf.objects.create(shelf_number=1, shelf_name="Shelf001")
        self.client.force_login(self.admin)

    def test_bookshelf_page_lists_books_and_add_form(self):
        ShelfItem.objects.create(book_shelf=self.shelf, book=self.book)

        response = self.client.get(reverse("show_bookshelf"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.shelf.shelf_name)
        self.assertContains(response, self.book.title)
        self.assertContains(response, reverse("add_item", args=[self.shelf.pk]))
        self.assertContains(response, f'id="book-serial-{self.shelf.pk}-book_serial"')
        self.assertContains(
            response,
            f'href="#" aria-label="Delete {self.shelf.shelf_name}"',
            html=False,
        )
        self.assertContains(
            response,
            f'href="#" aria-label="Remove {self.book.title} from {self.shelf.shelf_name}"',
            html=False,
        )

    def test_add_shelf_creates_a_padded_shelf_name(self):
        response = self.client.post(reverse("add_shelf"))

        self.assertRedirects(response, reverse("show_bookshelf"))
        self.assertTrue(
            BookShelf.objects.filter(shelf_number=2, shelf_name="Shelf002").exists()
        )

    def test_get_add_shelf_does_not_create_a_shelf(self):
        response = self.client.get(reverse("add_shelf"))

        self.assertRedirects(response, reverse("show_bookshelf"))
        self.assertEqual(BookShelf.objects.count(), 1)

    def test_add_item_assigns_book_to_shelf_and_updates_book_name(self):
        response = self.client.post(
            reverse("add_item", args=[self.shelf.pk]),
            {"book_serial": self.book.book_serial},
        )

        self.assertRedirects(response, reverse("show_bookshelf"))
        self.assertTrue(
            ShelfItem.objects.filter(book=self.book, book_shelf=self.shelf).exists()
        )
        self.book.refresh_from_db()
        self.assertEqual(self.book.shelf, self.shelf.shelf_name)

    def test_add_item_rejects_an_unknown_book_serial(self):
        response = self.client.post(
            reverse("add_item", args=[self.shelf.pk]),
            {"book_serial": "unknown"},
            follow=True,
        )

        self.assertContains(response, "No book matches that serial.")
        self.assertEqual(ShelfItem.objects.count(), 0)

    def test_add_item_rejects_a_book_that_is_already_shelved(self):
        other_shelf = BookShelf.objects.create(shelf_number=2, shelf_name="Shelf002")
        ShelfItem.objects.create(book_shelf=self.shelf, book=self.book)

        response = self.client.post(
            reverse("add_item", args=[other_shelf.pk]),
            {"book_serial": self.book.book_serial},
            follow=True,
        )

        self.assertContains(response, "That book is already assigned to a shelf.")
        self.assertEqual(ShelfItem.objects.filter(book=self.book).count(), 1)

    def test_add_item_rejects_a_lent_book(self):
        self.book.is_lended = True
        self.book.save(update_fields=["is_lended"])

        response = self.client.post(
            reverse("add_item", args=[self.shelf.pk]),
            {"book_serial": self.book.book_serial},
            follow=True,
        )

        self.assertContains(response, "A lent book cannot be placed on a shelf.")
        self.assertFalse(ShelfItem.objects.filter(book=self.book).exists())
        self.book.refresh_from_db()
        self.assertEqual(self.book.shelf, "Not on the Shelf")
