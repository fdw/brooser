import argparse
import os
import re
import subprocess
import tomllib
from pathlib import Path


def extract_url(argv: list[str] | None = None) -> str:
    parser = argparse.ArgumentParser(description="Choosing your browser for you.")
    parser.add_argument("url", type=str, nargs=1)
    return parser.parse_args(argv).url[0]


def read_config() -> dict[str, dict[str, str | list[str]]]:
    config_path = Path(os.environ.get("XDG_CONFIG_HOME", "~/.config")).expanduser() / "brooser.conf"
    with open(config_path, "rb") as f:
        return tomllib.load(f)


def select_command(url: str, profiles: dict[str, dict[str, str | list[str]]]) -> list[str]:
    profile = profiles["default"]
    for name, candidate in profiles.items():
        if name != "default" and any(re.match(pattern, url) for pattern in candidate.get("urls", [])):
            profile = candidate
            break
    command = profile["command"]
    assert isinstance(command, str)
    return command.split(" ")


def main() -> None:
    url = extract_url()
    subprocess.Popen([argument.replace("%url", url) for argument in select_command(url, read_config())])


if __name__ == "__main__":
    main()
