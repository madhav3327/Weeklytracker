from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

class RegisterForm(forms.Form):
    username = forms.CharField(max_length=32, min_length=3)
    password = forms.CharField(widget=forms.PasswordInput, min_length=6)

class LoginForm(forms.Form):
    username = forms.CharField(max_length=32)
    password = forms.CharField(widget=forms.PasswordInput)

class AddItemForm(forms.Form):
    name = forms.CharField(max_length=64)
    goal = forms.IntegerField(min_value=1, required=False, help_text="Optional weekly target")


class CustomUserCreationForm(UserCreationForm):
    class Meta:
        model = User
        fields = ("username",)
        help_texts = {  # remove the long default help texts
            "username": None,
            "password1": None,
            "password2": None,
        }
        labels = {
            "username": "Username",
            "password1": "Password",
            "password2": "Password confirmation",
        }

    # add placeholders / classes to widgets
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["username"].widget.attrs.update({
            "placeholder": "Choose a username",
            "autocomplete": "username",
        })
        self.fields["password1"].widget.attrs.update({
            "placeholder": "Create a password",
            "autocomplete": "new-password",
            "id": "id_password1",
        })
        self.fields["password2"].widget.attrs.update({
            "placeholder": "Confirm password",
            "autocomplete": "new-password",
            "id": "id_password2",
        })