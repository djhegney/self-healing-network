from pathlib import Path

import yaml

PROJECT = Path(__file__).parent.parent

_design = yaml.safe_load((PROJECT / "network.yml").read_text())

ROUTERS = _design["routers"]
LINKS = [tuple(link) for link in _design["links"]]
LAYOUT = _design["layout"]
ROUTER_IDS = {router: f"10.255.0.{n}" for n, router in enumerate(ROUTERS, start=1)}


def number_ports() -> dict[tuple, tuple]:
    """Give both ends of every link the next free port on their router."""
    used = {router: 0 for router in ROUTERS}
    ports = {}

    for a, b in LINKS:
        used[a] += 1
        used[b] += 1
        ports[(a, b)] = (f"eth{used[a]}", f"eth{used[b]}")

    return ports


PORTS = number_ports()