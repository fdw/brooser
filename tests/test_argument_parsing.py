import pytest

from brooser.__main__ import extract_url


def test_extract_url_returns_url():
    assert extract_url(["https://example.com"]) == "https://example.com"


def test_extract_url_without_url_exits():
    with pytest.raises(SystemExit):
        extract_url([])
