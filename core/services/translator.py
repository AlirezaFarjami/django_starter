TRANSLATIONS = {"email": "ایمیل", "phone": "شماره"}


def translator(value: str) -> str:
    return TRANSLATIONS.get(value, value)
