#!/usr/bin/env python3
"""Add Uptime Kuma monitors for all homelab services.

Skips any monitor whose URL already exists in Uptime Kuma.

Usage:
    pip install uptime-kuma-api
    python3 scripts/add-uptime-monitors.py

Prompts for Uptime Kuma credentials at runtime.
"""

import getpass
import json
import sys

try:
    from uptime_kuma_api import UptimeKumaApi, MonitorType
except ImportError:
    print("Install the API client first:  pip install uptime-kuma-api")
    sys.exit(1)


UPTIME_KUMA_URL = "https://status.khathepham.com"

MONITORS = [
    # Zoey services (via Traefik)
    {"name": "Actual Budget",    "url": "https://actual.khathepham.com/health"},
    {"name": "ActualTap",        "url": "https://actualtap.khathepham.com"},
    {"name": "Actual MCP",       "url": "https://actual-mcp.khathepham.com/health"},
    {"name": "Grafana",          "url": "https://grafana.khathepham.com/api/health"},
    {"name": "Foundry VTT",      "url": "https://foundry.khathepham.com"},
    {"name": "Filebrowser",      "url": "https://filebrowser.khathepham.com/health"},
    {"name": "Immich",           "url": "https://immich.khathepham.com/api/server/ping"},
    {"name": "Open Archiver",    "url": "https://archiver.khathepham.com"},
    {"name": "Photon API",       "url": "https://photonapi.khathepham.com/api?q=test"},
    {"name": "LubeLogger",       "url": "https://lubelogger.khathepham.com"},
    {"name": "Uptime Kuma",      "url": "https://status.khathepham.com/api/status-page/heartbeat"},
    {"name": "Obsidian LiveSync", "url": "https://livesync.khathepham.com/_up"},
    {"name": "InvoiceShelf",     "url": "https://invoiceshelf.khathepham.com"},
    {"name": "Dawarich",         "url": "https://dawarich.khathepham.com/api/v1/health"},
    {"name": "AirTrail",         "url": "https://airtrail.khathepham.com"},
    {"name": "Mealie",           "url": "https://mealie.khathepham.com/api/app/about"},

    # Rumi services (via Traefik file provider)
    {"name": "Jellyfin",         "url": "https://jellyfin.khathepham.com"},
    {"name": "Radarr",           "url": "https://radarr.khathepham.com"},
    {"name": "Sonarr",           "url": "https://sonarr.khathepham.com"},
    {"name": "Prowlarr",         "url": "https://prowlarr.khathepham.com"},
    {"name": "Seerr",            "url": "https://seerr.khathepham.com"},
    {"name": "qBittorrent",      "url": "https://qbit.khathepham.com"},
    {"name": "Radicale",         "url": "https://radicale.khathepham.com"},
    {"name": "Home Assistant",   "url": "https://homeassistant.khathepham.com"},
]


def _add_monitor_raw(api, **kwargs):
    """Bypass the library's _build_monitor_data to pass fields it doesn't know about."""
    data = {
        "type": kwargs.get("type", "http"),
        "name": kwargs["name"],
        "url": kwargs["url"],
        "interval": kwargs.get("interval", 60),
        "retryInterval": kwargs.get("retryInterval", 30),
        "maxretries": kwargs.get("maxretries", 3),
        "accepted_statuscodes": kwargs.get("accepted_statuscodes", ["200-299"]),
        "conditions": kwargs.get("conditions", []),
    }
    r = api.sio.call("add", data)
    if isinstance(r, dict) and not r.get("ok"):
        raise Exception(r.get("msg", "unknown error"))
    return r


def main():
    print(f"Connecting to Uptime Kuma at {UPTIME_KUMA_URL}")
    username = input("Username: ")
    password = getpass.getpass("Password: ")

    api = UptimeKumaApi(UPTIME_KUMA_URL)
    api.login(username, password)

    existing = api.get_monitors()
    existing_urls = {m.get("url", "").rstrip("/").lower() for m in existing}

    print(f"\nFound {len(existing)} existing monitors")
    print("-" * 50)

    added = 0
    skipped = 0

    for monitor in MONITORS:
        url = monitor["url"]
        name = monitor["name"]

        if url.rstrip("/").lower() in existing_urls:
            print(f"  SKIP  {name} — already monitored")
            skipped += 1
            continue

        try:
            _add_monitor_raw(
                api,
                type="http",
                name=name,
                url=url,
                interval=60,
                retryInterval=30,
                maxretries=3,
                accepted_statuscodes=["200-299"],
                conditions=[],
            )
            print(f"  ADD   {name} — {url}")
            added += 1
        except Exception as e:
            print(f"  FAIL  {name} — {e}")

    print("-" * 50)
    print(f"Done: {added} added, {skipped} skipped (already exist)")

    api.disconnect()


if __name__ == "__main__":
    main()
