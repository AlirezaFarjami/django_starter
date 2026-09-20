from django.core.validators import RegexValidator

from config import constants


class PhoneValidator(RegexValidator):
    regex = constants.PHONE_REGEX
    message = "Phone number is not valid."


validate_phone = PhoneValidator()
