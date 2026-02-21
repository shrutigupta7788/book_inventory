import re
from datetime import date

ISBN10_REGEX = r"^(?:\d{9}X|\d{10})$"
ISBN13_REGEX = r"^(?:\d{13})$"


def validate_isbn(isbn: str) -> bool:
    isbn = isbn.replace("-", "").replace(" ", "")
    return bool(re.match(ISBN10_REGEX, isbn) or re.match(ISBN13_REGEX, isbn))


def validate_published_date(published_date: date) -> bool:
    return published_date <= date.today()