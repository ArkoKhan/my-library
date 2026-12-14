from django.urls import path

from .views import *


urlpatterns = [
    path('add-book/', addBook, name='addBook'),
    path('delete-book/<int:pk>', delete_book, name='delete_book'),
    path('search/', searchBooks, name='searchBooks'),
    path('show-books/<str:category>/', showBooks, name='showBooks'),
    path('lend-book/', lendBook, name='lendBook'),
    path('return-book/<int:pk>/', returnBook, name='returnBook'),
    path('show-bookshelf/', show_bookshelf, name='show_bookshelf'),
    path('add-shelf/', add_shelf, name='add_shelf'),
    path('add-item/<int:shelf_id>/', add_item, name='add_item'),
    path('delete-shelf-item/<int:pk>', delete_shelf_item, name='delete_shelf_item'),
    path('delete-shelf/<int:pk>', delete_shelf, name='delete_shelf'),
]