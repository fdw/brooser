import pytest

from tests.fakes import FakePopen

CONFIGURATION = """
[work]
command = "firefox -P work %url"
urls = [
  "https://.*\\\\.work\\\\.com.*"
]

[default]
command = "firefox %url"
"""


@pytest.fixture
def config_directory(tmp_path, monkeypatch):
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path))
    (tmp_path / "brooser.conf").write_text(CONFIGURATION)
    return tmp_path


@pytest.fixture
def browser_launcher(monkeypatch) -> FakePopen:
    """Replaces subprocess.Popen in brooser.__main__ with a recording fake."""
    popen = FakePopen()
    monkeypatch.setattr("brooser.__main__.subprocess.Popen", popen)
    return popen
