import json
import re
from urllib.parse import urlparse

from django import forms
from django.contrib.auth import get_user_model
from django.core.paginator import Paginator

User = get_user_model()

PAGINATE_BY = 12
AUTOCOMPLETE_LIMIT = 10


def parse_payload(request):
    """Извлекает данные из тела запроса: JSON или обычный POST."""
    if request.content_type == "application/json":
        try:
            return json.loads(request.body or "{}")
        except json.JSONDecodeError:
            return {}
    return request.POST


def paginate(queryset, request, per_page=PAGINATE_BY):
    """Возвращает объект страницы для пагинации."""
    paginator = Paginator(queryset, per_page)
    page_number = request.GET.get("page")
    return paginator.get_page(page_number)


def validate_phone(phone, exclude_user_pk=None):
    if not phone:
        return phone
    phone = phone.replace(' ', '').replace('-', '')
    if not re.match(r'^(\+7|8)\d{10}$', phone):
        raise forms.ValidationError(
            "Телефон должен начинаться с 8 или +7 и содержать 10 цифр."
        )
    if phone.startswith('8'):
        phone = '+7' + phone[1:]
    queryset = User.objects.filter(phone=phone)
    if exclude_user_pk is not None:
        queryset = queryset.exclude(pk=exclude_user_pk)
    if queryset.exists():
        raise forms.ValidationError(
            "Пользователь с таким номером телефона уже существует."
        )
    return phone


def validate_github_url(url):
    if not url:
        return url
    parsed = urlparse(url)
    if not parsed.scheme or not parsed.netloc:
        raise forms.ValidationError("Некорректный URL.")
    host = parsed.netloc.lower().replace('www.', '')
    if host != 'github.com':
        raise forms.ValidationError(
            "Ссылка должна вести именно на GitHub (github.com)."
        )
    return url
