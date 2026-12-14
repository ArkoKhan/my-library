from django.db import models
from django.contrib.auth.models import User

# Create your models here.

class Customer(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    phone= models.CharField(max_length=20)
    userSerial= models.CharField(max_length=10)
    
    
    def __str__(self):
        return f"{self.user.username}'s Mandatory details"
    
    
class CustomerStatus(models.Model):
    mandatoryDetail = models.OneToOneField(Customer, on_delete=models.CASCADE)
    borrowed = models.IntegerField(default=0)
    returned = models.IntegerField(default=0)

    @property
    def total(self):
        return self.borrowed + self.returned
    
    def __str__(self):
        return f"{self.mandatoryDetail.user.username}'s Additional details"