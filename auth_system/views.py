from django.shortcuts import render, redirect
from django.middleware.csrf import get_token
from .forms import *
from django.contrib import messages
from django.contrib.auth.models import User, auth
from django.contrib.auth import login, logout
from .models import*
from library.models import BorrowedBooks, Books
from .utils import card_png
from django.http import HttpResponse
from quotes_api import Quote
from django.contrib.auth import update_session_auth_hash

# Create your views here.

def home(request):
    quote = Quote()
    if request.user.is_authenticated:
        context = {}
        if request.user.is_superuser:
            booksCount = Books.objects.all().count()
            booksLendedCount = Books.objects.filter(is_lended=True).count()
            booksLended = Books.objects.filter(is_lended=True)
            
            context= {
                'booksCount': booksCount,
                'booksLendedCount': booksLendedCount,
                'booksLended': booksLended,
                'bookAvailableCount': booksCount-booksLendedCount,
                'novels_count': Books.objects.filter(book_type='NOVEL').count(),
                'short_stories_count': Books.objects.filter(book_type='SHORT').count(),
                'stories_count': Books.objects.filter(book_type='STORY').count(),
                'essays_count': Books.objects.filter(book_type='ESSAY').count(),
                'others_count': Books.objects.filter(book_type='OTHER').count(),
                'quote': quote.quotation(),
                'quote_author': quote.author(),
                
            }
        else:
            booksCount = Books.objects.all().count()
            customer = Customer.objects.get(user=request.user)
            customerStatus = CustomerStatus.objects.get(mandatoryDetail=customer)
            
            booksReturned = BorrowedBooks.objects.filter(customer =customer, is_returned=True)
            booksBorrowed = BorrowedBooks.objects.filter(customer=customer, is_returned=False)
            
            context= {
                'booksCount': booksCount,
                'booksBorrowedCount': customerStatus.borrowed,
                'booksReturnedCount': customerStatus.returned,
                'booksReturned': booksReturned,
                'booksBorrowed':booksBorrowed,
                'quote': quote.quotation(),
                'quote_author': quote.author(),
            }
        
        
        return render(request, 'index.html', context)
    else:
        return redirect('login')
    


def accountDetails(request):
    if request.user.is_authenticated:
        context = {
            'books_count': Books.objects.all().count(),
            'novels_count': Books.objects.filter(book_type='NOVEL').count(),
            'short_stories_count': Books.objects.filter(book_type='SHORT').count(),
            'stories_count': Books.objects.filter(book_type='STORY').count(),
            'essays_count': Books.objects.filter(book_type='ESSAY').count(),
            'others_count': Books.objects.filter(book_type='OTHER').count(),
        }
        if not request.user.is_superuser:
            customer = Customer.objects.get(user=request.user)
            customer_status = CustomerStatus.objects.get(mandatoryDetail=customer)
            context['customer'] = customer
            context['customer_status']=customer_status
            
        return render(request, 'accountdetails.html', context)
    else:
        return redirect('login')


def logIn(request):
    if request.user.is_authenticated:
        return redirect('home')
    else:
        if request.method == 'POST':
            form = LoginForm(request.POST)
            if form.is_valid():
                username = request.POST.get('username')
                password = request.POST.get('password')
                
                if User.objects.filter(username = username).exists():
                    user = auth.authenticate(username=username, password=password)
                    
                    if user:
                        login(request, user)
                        return redirect('home')
                    else:
                        messages.error(request, 'Wrong password')
                    
                elif User.objects.filter(email = username).exists():
                    name = User.objects.get(email= username).username
                    user = auth.authenticate(username = name, password=password)
                    if user:
                        login(request, user)
                        return redirect('home')
                    else:
                        messages.error(request, 'Wrong password')
                    
                else:
                    messages.error(request, 'User does not exist')
                

        else:
            form = LoginForm()
            
        context={
            'form': form,
            'csrf_token': get_token(request),
        }
        
        return render(request, 'login.html', context)
    
    
    
def logOut(request):
    logout(request)
    return redirect('home')


def signUp(request):
    if request.user.is_authenticated:
        return redirect('home')
    else:
        if request.method == 'POST':
            form = SignUpForm(request.POST)
            if form.is_valid():
                username= request.POST.get('username')
                firstName = request.POST.get('firstName')
                lastName = request.POST.get('lastName')
                email =  request.POST.get('email')
                email_confirm =  request.POST.get('email_confirm')
                phone = request.POST.get('phone')
                password = request.POST.get('password')
                password_confirm = request.POST.get('password_confirm')
                
                if email == email_confirm:
                     if password == password_confirm:
                        if User.objects.filter(username=username).exists():
                            messages.error(request, 'Username already exists')
                        elif User.objects.filter(email=email).exists():
                            messages.error(request, 'Email already exists')
                        else:
                            user = User.objects.create_user(
                                username=username,
                                email=email,
                                password=password,
                                first_name=firstName,
                                last_name=lastName,
                            )
                            mandatory = Customer.objects.create(user= user, phone=phone)
                            userLength = Customer.objects.count()
                            mandatory.userSerial = f'u{str(userLength).zfill(3)}'
                            mandatory.save()
                            additional = CustomerStatus.objects.create(mandatoryDetail= mandatory)
                            additional.save()
                            login(request, user)
                            # messages.success(request, 'Account created successfully')
                            return redirect('home')
                         
                     else:
                         messages.error(request, 'Passwords do not match')
                else:
                     messages.error(request, 'Emails do not match')
                
        else:
            form = SignUpForm()
            
        context = {
            'form': form,
            'csrf_token': get_token(request),
        }
        
        return render(request, 'signup.html', context)
    
    
    
def change_password(request):
    if request.user.is_authenticated:
        user = request.user
        if request.method == 'POST':
            form = ChangePasswordForm(request.POST)
            if form.is_valid():
                current_pass= request.POST.get('password_current')
                new_pass= request.POST.get('password_new')
                confirm_new_pass= request.POST.get('password_new_confirm')
                if user.check_password(current_pass):
                    if new_pass == confirm_new_pass:
                        user.set_password(new_pass)
                        user.save()
                        update_session_auth_hash(request, user)
                        messages.success(request, 'Password changed successfully!')
                        return redirect('home')
                    else:
                        messages.error(request, 'Type same passowrd both time')
                    
                else:
                    messages.error(request,"Wrong Password")
        else:
            form = ChangePasswordForm()
        context={
            'form': form
        }
        return render(request, 'changepass.html', context)
    else:
        return redirect('login')
    
    
def forgot_password(request):
    if request.method == 'POST':
        form= ForgotPasswordForm(request.POST)
        if form.is_valid():
            username= request.POST.get('username')
            firstName= request.POST.get('firstName')
            lastName= request.POST.get('lastName')
            email= request.POST.get('email')
            password_new= request.POST.get('password_new')
            password_new_confirm= request.POST.get('password_new_confirm')
            if User.objects.filter(username=username, email=email, first_name=firstName, last_name=lastName).exists():
                if password_new == password_new_confirm:
                    user = User.objects.get(username=username, email=email)
                    user.set_password(password_new)
                    user.save()
                    login(request, user)
                    return redirect('home')
                    
                else:
                    messages.error(request, 'Type same password both time.')
                
            else:
                messages.error(request, "User does no Exist.")
                
    else:
        form = ForgotPasswordForm()
    
    context={
        'form':form
    }
    return render(request, 'forgotpass.html', context)
    
def library_card(request):
    customer = Customer.objects.get(user=request.user)

    context = {
        'firstName': request.user.first_name,
        'lastName': request.user.last_name,
        'username': request.user.username,
        'email': request.user.email,
        'phone': customer.phone,
        'serial': customer.userSerial
    }

    png = card_png(
        'card.html',
        context
    )

    response = HttpResponse(
        png,
        content_type='image/png'
    )

    response['Content-Disposition'] = (
        f'attachment; filename="{request.user.username}_library_card.png"'
    )

    return response