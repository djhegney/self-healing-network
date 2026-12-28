from stadium.diagnosis import diagnose
from stadium.network import LINKS


def status(*down):
    return [{"a": a, "b": b, "up": (a, b) not in down} for a, b in LINKS]


def test_healthy_network_has_no_faults():
    assert diagnose(status()) == []


def test_one_cut_link_is_not_a_failed_router():
    assert diagnose(status(("core1", "north"))) == [
        "the link from core1 to north is down"
    ]


def test_dead_router_is_one_fault_not_three():
    links = status(("core1", "north"), ("core2", "north"), ("north", "north-wifi"))

    assert diagnose(links) == [
        "north has failed",
        "north-wifi is cut off as a result",
    ]