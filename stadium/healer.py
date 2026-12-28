import time
from datetime import datetime

from stadium.collector import get_link_status, set_link
from stadium.drift import find_missing, restore, find_extra, remove

WAIT = 15  # seconds a link must be down before we step in


def links_to_repair(links: list[dict], down_since: dict, now: float) -> list[tuple]:
    """Return the links that have been down for too long."""
    due = []

    for link in links:
        name = (link["a"], link["b"])

        if link["up"]:
            down_since.pop(name, None)  # it's fine, so forget any timer
            continue

        down_since.setdefault(name, now)  # start a timer if there isn't one

        if now - down_since[name] >= WAIT:
            due.append(name)
            down_since[name] = now

    return due


def main() -> None:
    down_since = {}
    print("Watching the network")

    while True:
        for a, b in links_to_repair(get_link_status(), down_since, time.monotonic()):
            print(f"{datetime.now():%H:%M:%S} repairing {a} <-> {b}")
            set_link(a, b, True)
            for router in (a, b):
                for block, setting in find_extra(router):
                    print(f"  {router}: removing '{setting}' under {block}")
                    remove(router, block, setting)
                for block, setting in find_missing(router):
                    print(f"  {router}: restoring '{setting}' under {block}")
                    restore(router, block, setting)
        time.sleep(1)


if __name__ == "__main__":
    main()