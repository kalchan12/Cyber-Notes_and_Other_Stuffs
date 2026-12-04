# Quite Beacon

- **Category:** Forensics / Network Log Analysis
- **Artifact:** `proxy_access.tsv` (72-hour web proxy log, 22,453 requests)
- **Flag format:** `bunabyte{...}`

## Overview

`proxy_access.tsv` contains tab-separated proxy logs with these columns:

```text
epoch	client_ip	user	method	url	status	bytes_out	bytes_in	content_type	user_agent
```

There were three goals:
1. Find the infected host(s).
2. Separate C2 beacons from normal scheduled traffic.
3. Rebuild whatever document was exfiltrated over the beacons.

## 1. Profiling Domains and User-Agents

Grouping requests by domain, host count, user-agent, and content type quickly separated the noise from one clear outlier:

| Domain | Requests | Hosts | User-Agent | Content-Type | Notes |
| --- | ---: | ---: | --- | --- | --- |
| `cdn.static-assets.example` | 8,916 | 14 | Chrome 124 / Firefox 125 | `application/octet-stream`, `text/html` | Regular static web assets |
| `metrics.cdn-analytics.example` | 4,271 | 14 | Chrome 124 / Firefox 125 | `text/plain` | Normal analytics (`204 No Content`) |
| `ds.avupdate.example` | 2,592 | 6 | `AVAgent/9.1` | `application/json` | AV update polling (`/defs/latest.json`) |
| `api.wxnow.example` | 1,144 | 4 | `WxWidget/2.4 (Windows)` | `application/json` | Weather widget (`/v1/current?loc=aldoria-n`) |
| `cdn-ward.example` | **1,589** | **2** | **IE11 on Windows 7** | `text/css` | **Suspicious beacon traffic** |

## 2. Checking Beacon Timing

Calculating inter-arrival deltas (`t[i+1] - t[i]`) per `(domain, client_ip)` separated the periodic services cleanly:

- `ds.avupdate.example` (6 hosts, 432 hits each): fixed `600.00s` (10 min) interval, `0.00s` jitter.
- `api.wxnow.example` (4 hosts, 284–288 hits each): roughly `900s` (15 min) with uniform jitter (`720s`–`1080s`).
- `cdn-ward.example` (2 hosts): roughly `300s` (5 min) with ~25% jitter (`225s`–`375s`), plus one `2.00s` retry on `10.20.7.14`.

Three things immediately gave `cdn-ward.example` away:
1. It used an outdated IE11/Windows 7 User-Agent (`Windows NT 6.1; WOW64; Trident/7.0; rv:11.0`) while real browsers were Chrome 124 or Firefox 125 on Windows 10.
2. Only two hosts contacted it: `10.20.7.14` (`ard\user14`) and `10.20.8.21` (`ard\user21`).
3. Every request hit `/static/css/app.min.css?ver=<hex>&n=<seq>&d=<b64>` and returned a constant `1,380`-byte `text/css` response.

## 3. Comparing the Two Infected Hosts

- **`10.20.8.21` (`ard\user21`)** — 756 requests (`n=0..755`). Every `d` value was `cGluZw==` (`ping`), meaning it was just checking in with keepalives.
- **`10.20.7.14` (`ard\user14`)** — 833 requests (`n=0..831`, with one duplicate at `n=17`):
  - `n=0..18` carried base64 chunks of the staged document.
  - `n=19..831` sent empty `d=` keepalives.

## 4. Reconstructing the Exfiltrated Document

Deduplicating by sequence number `n`, sorting in order, and URL-safe base64 decoding the non-empty `d` values rebuilds the document:

```python
import base64
import csv
from urllib.parse import parse_qs, urlparse

chunks = {}
with open("proxy_access.tsv", "r") as f:
    for row in csv.DictReader(f, delimiter="\t"):
        url = urlparse(row["url"])
        if row["client_ip"] == "10.20.7.14" and url.netloc == "cdn-ward.example":
            qs = parse_qs(url.query, keep_blank_values=True)
            n = int(qs["n"][0])
            d = qs["d"][0]
            if d:
                chunks[n] = d

data = b"".join(
    base64.urlsafe_b64decode(chunks[i] + "=" * (-len(chunks[i]) % 4))
    for i in sorted(chunks)
)
print(data.decode("utf-8"))
```

Output:

```text
OPLAN-HARBINGER-ANNEX-B // ASSEMBLY GRID 38T LM 4172 // AUTH bunabyte{****************}
```

## Summary

- **Infected hosts:** `10.20.7.14` (`ard\user14`) and `10.20.8.21` (`ard\user21`)
- **C2 domain:** `cdn-ward.example`
- **Flag:** `bunabyte{****************}`
