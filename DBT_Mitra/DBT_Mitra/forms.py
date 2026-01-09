from django import forms
from django.contrib.auth.models import User


class RegistrationForm(forms.ModelForm):
    phone_number = forms.CharField(widget=forms.TextInput(attrs={
        'placeholder': 'Enter Phone Number',
        'class': 'form-control',
    }))
    password = forms.CharField(widget=forms.PasswordInput(attrs={
        'placeholder': 'Enter Password',
        'class': 'form-control',
    }))
    confirm_password = forms.CharField(widget=forms.PasswordInput(attrs={
        'placeholder': 'Confirm Password',
        'class': 'form-control',
    }))

    class Meta:
        # There is no custom `Account` model in this project; use Django's
        # built-in `User` model for registration fields. If you later add a
        # custom Account model, update this Meta.model accordingly.
        model = User
        fields = ['first_name', 'last_name', 'email', 'password']

    def __init__(self, *args, **kwargs):
        super(RegistrationForm, self).__init__(*args, **kwargs)
        # Some fields may not exist on the chosen model; set placeholders
        # defensively.
        if 'first_name' in self.fields:
            self.fields['first_name'].widget.attrs['placeholder'] = 'Enter First Name'
        if 'last_name' in self.fields:
            self.fields['last_name'].widget.attrs['placeholder'] = 'Enter Last Name'
        if 'email' in self.fields:
            self.fields['email'].widget.attrs['placeholder'] = 'Enter Email Address'

        for field in self.fields:
            self.fields[field].widget.attrs['class'] = 'form-control'

    def clean(self):
        cleaned_data = super(RegistrationForm, self).clean()
        password = cleaned_data.get('password')
        confirm_password = cleaned_data.get('confirm_password')

        if not password:
            raise forms.ValidationError("Password is required.")
        if not confirm_password:
            raise forms.ValidationError("Password confirmation is required.")
        
        if password and confirm_password and password != confirm_password:
            raise forms.ValidationError("Passwords do not match")
             
        return cleaned_data




