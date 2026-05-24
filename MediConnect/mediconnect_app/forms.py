from django import forms
from .models import *
from django.contrib.auth.forms import UserCreationForm

class AppointmentForm(forms.ModelForm):
    class Meta:
        model = Appointment
        exclude = ['status']

class DoctorLoginForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['username'].help_text = None
    date_joined = forms.DateField(disabled=True, widget=forms.DateInput(attrs={'type': 'date'}))
    password = forms.CharField(widget = forms.PasswordInput)
    class Meta:
        model = User
        fields = ['first_name','last_name', 'email','date_joined', 'username','password']


class DoctorProfessionalForm(forms.ModelForm):
    class Meta:
        model = Doctor
        exclude = ['user']


class SlotForm(forms.ModelForm):
    class Meta:
        model = Slot
        exclude =[' is_booked']

   