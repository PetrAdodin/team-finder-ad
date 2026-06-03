import re
from urllib.parse import urlparse

from django.core.exceptions import ValidationError

PHONE_LENGTH = 11
LOCAL_PHONE_PREFIX = "8"
INTERNATIONAL_PHONE_PREFIX = "+7"
PHONE_PATTERN = re.compile(r"^(\+7\d{10}|8\d{10})$")
GITHUB_HOSTS = ("github.com", "www.github.com")
URL_SCHEMES = ("http", "https")


def normalize_phone(phone):
    if not phone:
        return phone

    phone = phone.strip().replace(" ", "").replace("-", "")

    if phone.startswith(LOCAL_PHONE_PREFIX) and len(phone) == PHONE_LENGTH:
        return INTERNATIONAL_PHONE_PREFIX + phone[1:]

    return phone


def validate_phone_format(phone):
    normalized = normalize_phone(phone)

    if not normalized or not PHONE_PATTERN.match(normalized):
        raise ValidationError("Введите телефон в формате 8XXXXXXXXXX или +7XXXXXXXXXX.")

    return normalized


def validate_github_url(url):
    if not url:
        return url

    parsed = urlparse(url)
    host = parsed.netloc.lower()

    if parsed.scheme not in URL_SCHEMES:
        raise ValidationError("Ссылка должна начинаться с http:// или https://.")

    if host not in GITHUB_HOSTS:
        raise ValidationError("Ссылка должна вести на GitHub.")

    return url
