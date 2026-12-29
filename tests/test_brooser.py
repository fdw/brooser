import pytest

from brooser.__main__ import main, read_config, select_command

WORK: dict[str, str | list[str]] = {"command": "firefox -P work %url", "urls": ["https://.*\\.work\\.com.*"]}
DEFAULT: dict[str, str | list[str]] = {"command": "firefox %url"}
DEFAULT_FIRST: dict[str, dict[str, str | list[str]]] = {
    "default": {"command": "firefox %url", "urls": ["https://.*"]},
    "work": {"command": "other %url", "urls": WORK["urls"]},
}


def test_read_config_uses_xdg_config_home(config_directory):
    assert read_config() == {"work": WORK, "default": DEFAULT}


def test_read_config_falls_back_to_home_directory(tmp_path, monkeypatch):
    monkeypatch.delenv("XDG_CONFIG_HOME", raising=False)
    monkeypatch.setenv("HOME", str(tmp_path))
    (tmp_path / ".config").mkdir()
    (tmp_path / ".config" / "brooser.conf").write_text('[default]\ncommand = "firefox %url"\n')

    assert read_config() == {"default": DEFAULT}


def test_select_command_returns_the_matching_profiles_command():
    assert select_command("https://team.work.com/jira", {"work": WORK, "default": DEFAULT}) == [
        "firefox",
        "-P",
        "work",
        "%url",
    ]


def test_select_command_falls_back_to_default():
    assert select_command("https://example.com", {"work": WORK, "default": DEFAULT}) == ["firefox", "%url"]


def test_select_command_treats_patterns_as_regular_expressions():
    profiles: dict[str, dict[str, str | list[str]]] = {
        "work": {"command": "other %url", "urls": ["https://.work\\.com"]},
        "default": DEFAULT,
    }

    assert select_command("https://xwork.com", profiles) == ["other", "%url"]


def test_select_command_never_matches_the_default_section():
    assert select_command("https://team.work.com/jira", DEFAULT_FIRST) == ["other", "%url"]


def test_select_command_falls_back_to_default_listed_first():
    assert select_command("https://example.com", DEFAULT_FIRST) == ["firefox", "%url"]


@pytest.mark.parametrize(
    ("url", "expected"),
    [
        ("https://team.work.com/jira", ["firefox", "-P", "work", "https://team.work.com/jira"]),
        ("https://example.com", ["firefox", "https://example.com"]),
    ],
)
def test_main_launches_the_selected_browser(url, expected, config_directory, browser_launcher, monkeypatch):
    monkeypatch.setattr("sys.argv", ["brooser", url])

    main()

    assert browser_launcher.commands == [expected]
