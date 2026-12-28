from collections import Counter

from stadium.collector import get_link_status
from stadium.network import LAYOUT, ROUTERS


def failed_routers(links: list[dict]) -> list[str]:
    """Return routers with two or more links where every link is down."""
    total = Counter()
    down = Counter()

    for link in links:
        for router in (link["a"], link["b"]):
            total[router] += 1
            if not link["up"]:
                down[router] += 1

    return [r for r in ROUTERS if total[r] >= 2 and down[r] == total[r]]


def cut_off_routers(links: list[dict], failed: list[str]) -> list[str]:
    """Return working routers that can no longer reach a core."""
    reached = {core for core in LAYOUT[0] if core not in failed}

    for _ in ROUTERS:  # enough passes to cross the whole network
        for link in links:
            if link["up"] and (link["a"] in reached or link["b"] in reached):
                reached |= {link["a"], link["b"]}

    return [r for r in ROUTERS if r not in reached and r not in failed]


def diagnose(links: list[dict]) -> list[str]:
    """Explain what is wrong in as few lines as possible."""
    failed = failed_routers(links)
    report = [f"{router} has failed" for router in failed]

    for link in links:
        if not link["up"] and link["a"] not in failed and link["b"] not in failed:
            report.append(f"the link from {link['a']} to {link['b']} is down")

    for router in cut_off_routers(links, failed):
        report.append(f"{router} is cut off as a result")

    return report


if __name__ == "__main__":
    links = get_link_status()
    alarms = sum(not link["up"] for link in links)
    print(f"{alarms} links down")
    for line in diagnose(links) or ["no faults found"]:
        print(f"- {line}")