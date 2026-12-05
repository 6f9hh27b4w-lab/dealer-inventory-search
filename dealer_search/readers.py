"""Readers fetch raw rows for one store. Only a JSON feed reader is included.

A store's `feed` column is either a local path (handy for the bundled example) or an http(s) URL returning a
JSON list of vehicle objects (or {"vehicles": [...]}) that you are permitted to read. Respect each site's terms and
robots.txt; the reader rate-limits per host.
"""
import json
import time
import urllib.parse
import urllib.request

HOST_DELAY = 1.5
_LAST = {}
UA = "dealer-inventory-search/0.1 (read-only inventory lookup; low rate)"


def read_json_feed(feed, base_dir="."):
    if feed.startswith(("http://", "https://")):
        host = urllib.parse.urlsplit(feed).netloc
        wait = HOST_DELAY - (time.time() - _LAST.get(host, 0))
        if wait > 0:
            time.sleep(wait)
        _LAST[host] = time.time()
        req = urllib.request.Request(feed, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=20) as resp:
            data = json.load(resp)
    else:
        import os
        with open(os.path.join(base_dir, feed), encoding="utf-8") as f:
            data = json.load(f)
    return data.get("vehicles", []) if isinstance(data, dict) else data
