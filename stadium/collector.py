import json
import subprocess
from concurrent.futures import ThreadPoolExecutor

from stadium.network import LINKS, PORTS, ROUTER_IDS, ROUTERS


def ask_router(router: str, command: str) -> dict:
    """Run a command on a router and return its answer as a dictionary."""
    result = subprocess.run(
        ["docker", "exec", f"clab-stadium-{router}", "vtysh", "-c", f"{command} json"],
        capture_output=True,
        text=True,
        check=True,
    )
    return json.loads(result.stdout)


def get_neighbours(router: str) -> set[str]:
    """Return the IDs of the routers this one is fully connected to."""
    try:
        answer = ask_router(router, "show ip ospf neighbor")
    except subprocess.CalledProcessError:
        return set()  # no answer, so treat it as having no neighbours
    connected = set()

    for neighbour_id, sessions in answer.get("neighbors", {}).items():
        for session in sessions:
            if session["converged"] == "Full":
                connected.add(neighbour_id)

    return connected


def link_is_up(a: str, b: str, neighbours: dict[str, set[str]]) -> bool:
    """A link is up only if both routers can see each other."""
    return ROUTER_IDS[b] in neighbours[a] and ROUTER_IDS[a] in neighbours[b]


def get_link_status() -> list[dict]:
    """Return every link and whether it is up."""
    with ThreadPoolExecutor() as pool:
        neighbours = dict(zip(ROUTERS, pool.map(get_neighbours, ROUTERS)))

    return [{"a": a, "b": b, "up": link_is_up(a, b, neighbours)} for a, b in LINKS]


def set_link(a: str, b: str, up: bool) -> None:
    """Cut or repair a link by switching the port at both ends."""
    state = "up" if up else "down"

    for router, port in zip((a, b), PORTS[(a, b)]):
        subprocess.run(
            ["docker", "exec", f"clab-stadium-{router}", "ip", "link", "set", port, state],
            check=True,
        )


def is_frozen(router: str) -> bool:
    """Check whether a router has been frozen."""
    result = subprocess.run(
        ["docker", "inspect", "-f", "{{.State.Paused}}", f"clab-stadium-{router}"],
        capture_output=True,
        text=True,
        check=True,
    )
    return result.stdout.strip() == "true"


def unfreeze(router: str) -> None:
    """Bring a frozen router back."""
    subprocess.run(
        ["docker", "unpause", f"clab-stadium-{router}"],
        capture_output=True,
        check=True,
    )


if __name__ == "__main__":
    for link in get_link_status():
        print(f"{link['a']} <-> {link['b']}: {'UP' if link['up'] else 'DOWN'}")