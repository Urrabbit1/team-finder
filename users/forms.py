from django import forms
from django.contrib.auth import authenticate, get_user_model

from team_finder.utils import validate_phone, validate_github_url

User = get_user_model()


class UserRegistrationForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput(), label="Пароль")
    password_confirm = forms.CharField(widget=forms.PasswordInput(),
                                       label="Подтвердите пароль")

    class Meta:
        model = User
        fields = ['name', 'surname', 'email']

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        password_confirm = cleaned_data.get("password_confirm")

        if password and password_confirm and password != password_confirm:
            raise forms.ValidationError("Пароли не совпадают!")
        return cleaned_data

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data["password"])
        if commit:
            user.save()
        return user


class UserLoginForm(forms.Form):
    email = forms.EmailField(label="Email",
                             widget=forms.EmailInput(attrs={'auto'
                                                            'focus': True}))
    password = forms.CharField(label="Пароль", widget=forms.PasswordInput())

    def clean(self):
        cleaned_data = super().clean()
        email = cleaned_data.get('email')
        password = cleaned_data.get('password')

        if email and password:
            self.user_cache = authenticate(email=email, password=password)
            if self.user_cache is None:
                raise forms.ValidationError("Неверный email или пароль.")
            elif not self.user_cache.is_active:
                raise forms.ValidationError("Этот аккаунт отключен.")
        return cleaned_data

    def get_user(self):
        return self.user_cache


class UserEditForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['name', 'surname', 'avatar', 'about', 'phone', 'github_url']

    def clean_phone(self):
        phone = self.cleaned_data.get('phone')
        return validate_phone(phone, exclude_user_pk=self.instance.pk)

    def clean_github_url(self):
        url = self.cleaned_data.get('github_url')
        return validate_github_url(url)
