from django.contrib import admin
from .models import *

# Register your models here.
admin.site.register(Books)
admin.site.register(BorrowedBooks)
admin.site.register(BookShelf)
admin.site.register(ShelfItem)

