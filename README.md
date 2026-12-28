# Self-healing network

A virtual network that finds its own faults and repairs them. It runs three real routers in containers, shows them on a live map, and fixes broken links and bad settings without help.

![Network map with one link down](map.png)

## What it does

- Reroutes traffic around a cut link using OSPF
- Shows every link on a live map, where you can click a link to cut or repair it
- Detects a link that has been down for 15 seconds and turns its port back on
- Compares each affected router with its known good config, then removes wrong settings and restores missing ones

Example, after OSPF was turned off on one port:

```
00:20:46 repairing r1 <-> r3
  r1: restoring 'ip ospf area 0' under interface eth2
```

## How to run it

Needs Linux or WSL2, Docker, Containerlab and Python 3.10 or later.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
clab deploy -t stadium.clab.yml
python app.py
```

Open http://localhost:5000. In a second terminal, start the healer:

```bash
source .venv/bin/activate
python healer.py
```

## How it works

- `stadium.clab.yml`: the routers and the links between them
- `r1`, `r2`, `r3`: the known good config for each router
- `collector.py`: asks each router who it can see and works out which links are up
- `drift.py`: compares a router's live config with its good copy
- `healer.py`: watches the links and makes repairs
- `app.py` and `static/`: the live map

## Limits

- It only checks a router's config when one of its links goes down
- It assumes the saved config is always right, so it would undo a deliberate change

## Next

- [ ] Grow it into a full stadium layout
- [ ] Find the root cause when many devices go offline
- [ ] Detect attacks and isolate the source