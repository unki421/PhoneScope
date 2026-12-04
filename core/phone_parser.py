import phonenumbers
from phonenumbers import carrier, geocoder, number_type


TYPE_NAMES = {
    phonenumbers.PhoneNumberType.MOBILE: "Мобильный",
    phonenumbers.PhoneNumberType.FIXED_LINE: "Стационарный",
    phonenumbers.PhoneNumberType.FIXED_LINE_OR_MOBILE: "Стационарный или мобильный",
    phonenumbers.PhoneNumberType.TOLL_FREE: "Бесплатный вызов",
    phonenumbers.PhoneNumberType.PREMIUM_RATE: "Платный сервисный",
    phonenumbers.PhoneNumberType.VOIP: "VoIP",
    phonenumbers.PhoneNumberType.UNKNOWN: "Не определён",
}


def parse_phone(raw: str) -> dict | None:
    candidate = raw.strip()
    if not candidate:
        return None
    try:
        number = phonenumbers.parse(candidate, None)
    except phonenumbers.NumberParseException:
        return None

    if not phonenumbers.is_possible_number(number):
        return None

    region = phonenumbers.region_code_for_number(number) or "Не определена"
    location = geocoder.description_for_number(number, "ru") or "Нет данных"
    # Carrier metadata describes the original numbering assignment and can be stale
    # after number portability; it is not proof of the current carrier.
    original_carrier = carrier.name_for_number(number, "ru") or "Нет данных"
    kind = TYPE_NAMES.get(number_type(number), "Не определён")

    return {
        "e164": phonenumbers.format_number(number, phonenumbers.PhoneNumberFormat.E164),
        "international": phonenumbers.format_number(number, phonenumbers.PhoneNumberFormat.INTERNATIONAL),
        "national": phonenumbers.format_number(number, phonenumbers.PhoneNumberFormat.NATIONAL),
        "country": region,
        "location": location,
        "original_carrier": original_carrier,
        "number_type": kind,
        "valid": phonenumbers.is_valid_number(number),
        "possible": phonenumbers.is_possible_number(number),
    }
