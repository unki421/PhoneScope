from core.telegram_username import public_profile_link


def test_username_with_at_sign():
    assert public_profile_link("@example_user") == "https://t.me/example_user"


def test_username_without_at_sign():
    assert public_profile_link("example123") == "https://t.me/example123"


def test_rejects_short_username():
    assert public_profile_link("@abc") is None


def test_rejects_invalid_characters():
    assert public_profile_link("@bad-name") is None
