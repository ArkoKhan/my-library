from django.urls import path
from django.contrib.auth import views as auth_views
from django.urls import reverse_lazy

from .views import *


urlpatterns = [
    path('', home, name='home'),
    path('login/', logIn, name='login'),
    path('logout/', logOut, name='logout'),
    path('signup/', signUp, name='signup'),
    path('library-card/', library_card, name='library_card'),
    path('account-details/', accountDetails, name='accountDetails'),
    path('change-password/', change_password, name='change_password'),
    path('forgot-password/', forgot_password, name='forgot_password'),
]