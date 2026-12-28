import yaml

from stadium.network import LINKS, PORTS, PROJECT, ROUTER_IDS, ROUTERS

IMAGE = "quay.io/frrouting/frr:containerlab-10.7.1"


def interface(port: str, address: str) -> str:
    """Return the config for one port."""
    return (
        f"interface {port}\n"
        f" ip address {address}\n"
        " ip ospf area 0\n"
        " ip ospf network point-to-point\n"
        "!\n"
    )


def router_config(router: str) -> str:
    """Return the full config for one router."""
    router_id = ROUTER_IDS[router]
    config = f"interface lo\n ip address {router_id}/32\n ip ospf area 0\n!\n"

    for n, (a, b) in enumerate(LINKS, start=1):
        port_a, port_b = PORTS[(a, b)]
        if router == a:
            config += interface(port_a, f"10.0.{n}.1/24")
        if router == b:
            config += interface(port_b, f"10.0.{n}.2/24")

    return config + f"router ospf\n ospf router-id {router_id}\n"


def lab() -> dict:
    """Return the Containerlab file as a dictionary."""
    return {
        "name": "stadium",
        "topology": {
            "kinds": {"frr": {"image": IMAGE, "daemons": ["ospfd"]}},
            "nodes": {
                router: {"kind": "frr", "startup-config": f"configs/{router}/frr.conf"}
                for router in ROUTERS
            },
            "links": [
                {"endpoints": [f"{a}:{PORTS[(a, b)][0]}", f"{b}:{PORTS[(a, b)][1]}"]}
                for a, b in LINKS
            ],
        },
    }


if __name__ == "__main__":
    for router in ROUTERS:
        folder = PROJECT / "configs" / router
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "frr.conf").write_text(router_config(router))

    (PROJECT / "stadium.clab.yml").write_text(yaml.safe_dump(lab(), sort_keys=False))
    print(f"Wrote {len(ROUTERS)} routers and {len(LINKS)} links")