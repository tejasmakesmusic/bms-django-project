from django import forms
from django.contrib.auth.models import User
from django.forms import widgets
from .models import *
import json

class DateInput(forms.DateInput)
    input_type = 'date'

Class UserLoginForm(forms.ModelForm):

    class Meta:
        model=User
        fields=['username','password']

