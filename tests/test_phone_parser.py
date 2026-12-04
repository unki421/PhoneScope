from core.phone_parser import parse_phone


def test_ukraine_number():
    result = parse_phone("+380501234567")
    assert result is not None
    assert result["country"] == "UA"
    assert result["e164"] == "+380501234567"


def test_belarus_number():
    result = parse_phone("+375291234567")
    assert result is not None
    assert result["country"] == "BY"


def test_invalid_text():
    assert parse_phone("not a phone number") is None
