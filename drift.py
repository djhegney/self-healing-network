import subprocess
from pathlib import Path

PROJECT = Path(__file__).parent


def vtysh(router: str, *commands: str) -> str:
    """Run one or more commands on a router and return what it prints."""
    args = ["docker", "exec", f"clab-stadium-{router}", "vtysh"]
    for command in commands:
        args += ["-c", command]
    return subprocess.run(args, capture_output=True, text=True, check=True).stdout


def parse_settings(text: str) -> set[tuple]:
    """Return every setting, paired with the block it belongs to."""
    settings = set()
    block = ""

    for line in text.splitlines():
        if line.startswith(" "):
            settings.add((block, line.strip()))
        else:
            block = line.strip()

    return settings


def find_missing(router: str) -> set[tuple]:
    """Return settings that are in the good config but not on the router."""
    wanted = parse_settings((PROJECT / router / "frr.conf").read_text())
    running = parse_settings(vtysh(router, "show running-config"))
    return wanted - running


def find_extra(router: str) -> set[tuple]:
    """Return settings that are in the good config but not on the router."""
    wanted = parse_settings((PROJECT / router / "frr.conf").read_text())
    running = parse_settings(vtysh(router, "show running-config"))
    return running - wanted


def restore(router: str, block: str, setting: str) -> None:
    """Put one missing setting back."""
    vtysh(router, "configure terminal", block, setting)


def remove(router: str, block: str, setting: str) -> None:
    """Take out one setting that shouldn't be there."""
    vtysh(router, "configure terminal", block, f"no {setting}")


if __name__ == "__main__":
    for router in ["r1", "r2", "r3"]:
        print(router, find_missing(router))