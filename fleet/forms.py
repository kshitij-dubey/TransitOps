from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User

class CustomUserCreationForm(UserCreationForm):
    # We restrict the choices so people can't randomly sign up as a 'Manager'
    PUBLIC_ROLES = [
        ('Passenger', 'Passenger'),
        ('Driver', 'Driver'),
    ]
    role = forms.ChoiceField(choices=PUBLIC_ROLES, widget=forms.RadioSelect)
    phone_number = forms.CharField(max_length=15, required=True)

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ('username', 'phone_number', 'role')