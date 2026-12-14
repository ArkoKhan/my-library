from django.db import models
from django.contrib.auth.models import User
from auth_system.models import Customer, CustomerStatus
# Create your models here.

class Books(models.Model):
    
    BOOK_CERAGORY = (
        ('NOVEL', 'Novel'),
        ('SHORT', 'Short Stories'),
        ('STORY', 'Stories'),
        ('ESSAY', 'Essays'),
        ('OTHER', 'Others'),
    )
    
    
    title= models.CharField(max_length=200)
    author= models.CharField(max_length=200)
    book_type= models.CharField(max_length=50, choices=BOOK_CERAGORY)
    book_serial= models.CharField(max_length=30)
    shelf = models.CharField(max_length=200, default='Not on the Shelf')
    is_lended= models.BooleanField(default=False)
    lender_name = models.CharField(max_length=100, default='Name')
    lender_serial = models.CharField(max_length=30, default='user')
    lender_phone = models.CharField(max_length=50, default='Phone')
    
    
    def __str__(self):
        return f'{self.title} by {self.author}'
    

class BorrowedBooks(models.Model):
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE)
    user= models.ForeignKey(User, on_delete=models.CASCADE)
    book = models.OneToOneField(Books, on_delete=models.CASCADE)
    is_returned = models.BooleanField(default=False)
    
    def __str__(self):
        return f"{self.book.title} is borrowed by{self.user.username}"
    
    
    
    
class BookShelf(models.Model):
    shelf_number = models.IntegerField()
    shelf_name = models.CharField(max_length=100)
    
    def __str__(self):
        return f'{self.shelf_name}'
    
class ShelfItem(models.Model):
    book_shelf = models.ForeignKey(BookShelf, on_delete=models.CASCADE)
    book = models.OneToOneField(Books, on_delete=models.CASCADE)
    
    def __str__(self):
        return f'{self.book.title} on the {self.book_shelf.shelf_name}'