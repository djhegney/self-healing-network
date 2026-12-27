import json
import subprocess

ROUTERS = ["r1", "r2", "r3"]
ROUTER_IDS = {"r1": "10.255.0.1", "r2": "10.255.0.2", "r3": "10.255.0.3"}
LINKS = [("r1", "r2"), ("r1", "r3"), ("r2", "r3")]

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
    answer = ask_router(router, "show ip ospf neighbor")
    connected = set()

    for neighbour_id, sessions in answer.get("neighbors", {}).items():
        for session in sessions:
            if session["converged"] == "Full":
                connected.add(neighbour_id)

    return connected


def link_is_up(a: str, b: str, neighbours: dict[str, set[str]]) -> bool:
    """A link is up only if both routers can see each other."""
    return ROUTER_IDS[b] in neighbours[a] and ROUTER_IDS[a] in neighbours[b]


if __name__ == "__main__":
    neighbours = {router: get_neighbours(router) for router in ROUTERS}

    for a, b in LINKS:
        status = "UP" if link_is_up(a, b, neighbours) else "DOWN"
        print(f"{a} <-> {b}: {status}")