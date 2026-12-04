from core.telegram_username import public_profile_link
from sources.telegram_public import _OpenGraphParser


def test_username_with_at_sign():
    assert public_profile_link("@example_user") == "https://t.me/example_user"


def test_username_without_at_sign():
    assert public_profile_link("example123") == "https://t.me/example123"


def test_rejects_short_username():
    assert public_profile_link("@abc") is None


def test_rejects_invalid_characters():
    assert public_profile_link("@bad-name") is None


def test_open_graph_parser_reads_public_title_and_description():
    parser = _OpenGraphParser()
    parser.feed(
        '<meta property="og:title" content="Public Channel">'
        '<meta property="og:description" content="News and updates">'
    )
    assert parser.values["og:title"] == "Public Channel"
    assert parser.values["og:description"] == "News and updates"


def test_open_graph_parser_ignores_unrelated_metadata():
    parser = _OpenGraphParser()
    parser.feed('<meta property="og:image" content="https://example.com/image.jpg">')
    assert parser.values == {}
