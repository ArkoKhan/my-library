from django import forms

class LoginForm(forms.Form):
    username = forms.CharField(
        label="Username or Email",
        max_length=150,
        widget=forms.TextInput(attrs={
            'placeholder': 'Email or username',
            'class': 'w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent transition duration-200 text-gray-900',
        })
    )
    
    password = forms.CharField(
        label="Password",
        max_length=150,
        widget=forms.PasswordInput(attrs={
            'placeholder': 'Password',
            'class': 'w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent transition duration-200 text-gray-900',
        })
    )
    
    
class SignUpForm(forms.Form):
    
    username = forms.CharField(
        label="Username",
        max_length=150,
        widget=forms.TextInput(attrs={
            'placeholder': 'username',
            'class': 'w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent transition duration-200 text-gray-900',
        })
    )
    
    firstName = forms.CharField(
        label="First Name",
        max_length=150,
        widget=forms.TextInput(attrs={
            'placeholder': 'First Name',
            'class': 'w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent transition duration-200 text-gray-900',
        })
    )
    
    lastName = forms.CharField(
        label="Last Name",
        max_length=150,
        widget=forms.TextInput(attrs={
            'placeholder': 'Last Name',
            'class': 'w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent transition duration-200 text-gray-900',
        })
    )
    
    email = forms.EmailField(
        label= 'Email',
        max_length=150,
        widget=forms.EmailInput(attrs={
            'placeholder': 'confirm email',
            'class': 'w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent transition duration-200 text-gray-900',
        })
    )
    
    
    email_confirm = forms.EmailField(
        label= 'Confirm Email',
        max_length=150,
        widget=forms.EmailInput(attrs={
            'placeholder': 'confirm email',
            'class': 'w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent transition duration-200 text-gray-900',
        })
    )
    phone = forms.CharField(
        label='Phone',
        max_length=20,
        widget=forms.TextInput(attrs={
            'placeholder': 'confirm email',
            'class': 'w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent transition duration-200 text-gray-900',
        })
    )

    password = forms.CharField(
        label='Password',
        max_length=150,
        widget=forms.PasswordInput(attrs={
            'placeholder': 'password',
            'class': 'w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent transition duration-200 text-gray-900',
        })
    )
    password_confirm = forms.CharField(
        label='Confirm Password',
        max_length=150,
        widget=forms.PasswordInput(attrs={
            'placeholder': 'confirm password',
            'class': 'w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent transition duration-200 text-gray-900',
        })
    )
    
    
    
class ChangePasswordForm(forms.Form):
    password_current = forms.CharField(
        label='Current Password',
        max_length=150,
        widget=forms.PasswordInput(attrs={
            'placeholder': 'confirm password',
            'class': 'w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent transition duration-200 text-gray-900',
        })
    )
    password_new = forms.CharField(
        label='New Password',
        max_length=150,
        widget=forms.PasswordInput(attrs={
            'placeholder': 'confirm password',
            'class': 'w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent transition duration-200 text-gray-900',
        })
    )
    password_new_confirm = forms.CharField(
        label='Confirm New Password',
        max_length=150,
        widget=forms.PasswordInput(attrs={
            'placeholder': 'confirm password',
            'class': 'w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent transition duration-200 text-gray-900',
        })
    )
    
    
class ForgotPasswordForm(forms.Form):
    username = forms.CharField(
        label="Username",
        max_length=150,
        widget=forms.TextInput(attrs={
            'placeholder': 'username',
            'class': 'w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent transition duration-200 text-gray-900',
        })
    )
    
    firstName = forms.CharField(
        label="First Name",
        max_length=150,
        widget=forms.TextInput(attrs={
            'placeholder': 'First Name',
            'class': 'w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent transition duration-200 text-gray-900',
        })
    )
    
    lastName = forms.CharField(
        label="Last Name",
        max_length=150,
        widget=forms.TextInput(attrs={
            'placeholder': 'Last Name',
            'class': 'w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent transition duration-200 text-gray-900',
        })
    )
    
    email = forms.EmailField(
        label= 'Email',
        max_length=150,
        widget=forms.EmailInput(attrs={
            'placeholder': 'confirm email',
            'class': 'w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent transition duration-200 text-gray-900',
        })
    )
    
    password_new = forms.CharField(
        label='New Password',
        max_length=150,
        widget=forms.PasswordInput(attrs={
            'placeholder': 'confirm password',
            'class': 'w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent transition duration-200 text-gray-900',
        })
    )
    password_new_confirm = forms.CharField(
        label='Confirm New Password',
        max_length=150,
        widget=forms.PasswordInput(attrs={
            'placeholder': 'confirm password',
            'class': 'w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent transition duration-200 text-gray-900',
        })
    )