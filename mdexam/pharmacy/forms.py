from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import Account

class RegisterUser(UserCreationForm):
    email = forms.EmailField(required=True, max_length=105)
    dob=forms.DateField(widget=forms.DateInput(attrs={'type':'date'}))
    class Meta:
        model = Account

        fields = ['first_name', 'last_name', 'email','username', 'pharmacyId', 'accessLevel','password1', 'password2',]