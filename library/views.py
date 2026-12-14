from django.contrib import messages
from django.db import transaction
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.http import url_has_allowed_host_and_scheme

from auth_system.models import Customer, CustomerStatus

from .forms import AddBookForm, LendBookForm, ShelfItemForm
from .models import Books, BorrowedBooks, BookShelf, ShelfItem


def addBook(request):
    if not request.user.is_superuser:
        return redirect("home")

    if request.method == "POST":
        form = AddBookForm(request.POST)
        if form.is_valid():
            book = form.save(commit=False)
            serial_prefixes = {
                "NOVEL": "nv",
                "STORY": "st",
                "SHORT": "ss",
                "ESSAY": "es",
                "OTHER": "ot",
            }
            prefix = serial_prefixes[book.book_type]
            book_count = Books.objects.filter(book_type=book.book_type).count() + 1
            book.book_serial = f"{prefix}{book_count:04d}"
            book.save()
            messages.success(request, "Book added successfully.")
            return redirect("addBook")
    else:
        form = AddBookForm()

    return render(request, "library_temp/addbook.html", {"form": form})


def delete_book(request, pk):
    book=Books.objects.get(pk=pk)
    book.delete()
    return redirect('showBooks','All Books' )


def showBooks(request, category):
    books = Books.objects.all()
    if category != "All Books":
        book_types = {
            "Novel": "NOVEL",
            "Stories": "STORY",
            "Short Stories": "SHORT",
            "Essays": "ESSAY",
            "Others": "OTHER",
        }
        books = books.filter(book_type=book_types.get(category, category))

    book_forms = [
        (book, LendBookForm(initial={"book_pk": book.pk}))
        for book in books
    ]
    return render(
        request,
        "library_temp/booklist.html",
        {
            "book_forms": book_forms,
            "title": category,
            "count": books.count(),
        },
    )


def searchBooks(request):
    query = request.GET.get("q", "").strip()
    books = Books.objects.all()

    if query:
        search_filter = (
            Q(title__icontains=query)
            | Q(author__icontains=query)
            | Q(book_type__icontains=query)
            | Q(book_serial__icontains=query)
        )
        for book_type, label in Books.BOOK_CERAGORY:
            if query.casefold() in label.casefold():
                search_filter |= Q(book_type=book_type)
        books = books.filter(search_filter)

    return render(
        request,
        "library_temp/booklist.html",
        {
            "book_forms": [
                (book, LendBookForm(initial={"book_pk": book.pk}))
                for book in books
            ],
            "title": f'Search results for "{query}"' if query else "All Books",
            "count": books.count(),
            "search_query": query,
        },
    )


def _lending_redirect(request):
    next_url = request.POST.get("next", "")
    if next_url and url_has_allowed_host_and_scheme(
        next_url,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure(),
    ):
        return redirect(next_url)
    return redirect("showBooks", category="All Books")


def lendBook(request):
    if not request.user.is_superuser:
        return redirect("home")
    if request.method != "POST":
        return redirect("showBooks", category="All Books")

    form = LendBookForm(request.POST)
    if not form.is_valid():
        messages.error(request, "Enter a valid member serial, phone number, and book.")
        return _lending_redirect(request)

    with transaction.atomic():
        book = Books.objects.select_for_update().filter(pk=form.cleaned_data["book_pk"]).first()
        if book is None:
            messages.error(request, "That book could not be found.")
            return _lending_redirect(request)
        if book.is_lended:
            messages.error(request, "That book is no longer available.")
            return _lending_redirect(request)

        customer = (
            Customer.objects.select_related("user")
            .filter(
                userSerial=form.cleaned_data["lender_serial"],
                phone=form.cleaned_data["lender_phone"],
            )
            .first()
        )
        if customer is None:
            messages.error(request, "No member matches that serial and phone number.")
            return _lending_redirect(request)

        customer_status = CustomerStatus.objects.select_for_update().filter(
            mandatoryDetail=customer
        ).first()
        if customer_status is None:
            messages.error(request, "The member's library status could not be found.")
            return _lending_redirect(request)

        borrowed_book = BorrowedBooks.objects.select_for_update().filter(book=book).first()
        if borrowed_book is None:
            BorrowedBooks.objects.create(
                customer=customer,
                user=customer.user,
                book=book,
            )
        else:
            borrowed_book.customer = customer
            borrowed_book.user = customer.user
            borrowed_book.is_returned = False
            borrowed_book.save(update_fields=["customer", "user", "is_returned"])

        customer_status.borrowed += 1
        customer_status.save(update_fields=["borrowed"])

        book.is_lended = True
        book.lender_name = customer.user.get_full_name() or customer.user.username
        book.lender_serial = customer.userSerial
        book.lender_phone = customer.phone
        book.save(
            update_fields=[
                "is_lended",
                "lender_name",
                "lender_serial",
                "lender_phone",
            ]
        )

    messages.success(request, "Book lent successfully.")
    return _lending_redirect(request)


def returnBook(request, pk):
    book = Books.objects.get(pk=pk)
    book.is_lended = False
    book.save()
    borrowed_book = BorrowedBooks.objects.get(book=book)
    borrowed_book.is_returned = True
    borrowed_book.save()
    customer_status = CustomerStatus.objects.get(mandatoryDetail= borrowed_book.customer)
    customer_status.borrowed -= 1
    customer_status.returned += 1
    customer_status.save()
    
    return redirect('showBooks', 'All Books')




def show_bookshelf(request):
    bookshelves = BookShelf.objects.prefetch_related("shelfitem_set__book").order_by(
        "shelf_number"
    )
    return render(
        request,
        "library_temp/bookshelf.html",
        {
            "bookshelves": bookshelves,
            "shelf_forms": [
                (shelf, ShelfItemForm(auto_id=f"book-serial-{shelf.pk}-%s"))
                for shelf in bookshelves
            ],
        },
    )


def add_shelf(request):
    if not request.user.is_superuser:
        return redirect("home")
    if request.method != "POST":
        return redirect("show_bookshelf")

    shelf_number = (BookShelf.objects.order_by("-shelf_number").values_list(
        "shelf_number", flat=True
    ).first() or 0) + 1
    BookShelf.objects.create(
        shelf_number=shelf_number,
        shelf_name=f"Shelf{shelf_number:03d}",
    )
    messages.success(request, "Shelf added successfully.")
    return redirect("show_bookshelf")


def add_item(request, shelf_id):
    if not request.user.is_superuser:
        return redirect("home")
    if request.method != "POST":
        return redirect("show_bookshelf")

    shelf = get_object_or_404(BookShelf, pk=shelf_id)
    form = ShelfItemForm(request.POST)
    if not form.is_valid():
        messages.error(request, "Enter a valid book serial.")
        return redirect("show_bookshelf")

    with transaction.atomic():
        book = Books.objects.select_for_update().filter(
            book_serial=form.cleaned_data["book_serial"]
        ).first()
        if book is None:
            messages.error(request, "No book matches that serial.")
            return redirect("show_bookshelf")
        if book.is_lended:
            messages.error(request, "A lent book cannot be placed on a shelf.")
            return redirect("show_bookshelf")
        if ShelfItem.objects.filter(book=book).exists():
            messages.error(request, "That book is already assigned to a shelf.")
            return redirect("show_bookshelf")

        ShelfItem.objects.create(book_shelf=shelf, book=book)
        book.shelf = shelf.shelf_name
        book.save(update_fields=["shelf"])

    messages.success(request, f"{book.title} added to {shelf.shelf_name}.")
    return redirect("show_bookshelf")



def delete_shelf(request, pk):
    shelf=BookShelf.objects.get(pk=pk)
    shelf_items = ShelfItem.objects.filter(book_shelf=shelf)
    for item in shelf_items:
        book=Books.objects.get(book_serial=item.book.book_serial)
        book.shelf='Not on the Shelf'
        book.save()
    shelf.delete()
    return redirect('show_bookshelf')


def delete_shelf_item(request, pk):
    item= ShelfItem.objects.get(pk=pk)
    book = Books.objects.get(book_serial=item.book.book_serial)
    book.shelf='Not on the Shelf'
    book.save()
    item.delete()
    return redirect('show_bookshelf')