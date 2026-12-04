# Quite Beacon — Write-up

## Challenge Overview
We are given `proxy_access.tsv`, a 72-hour web-proxy log from the Joint Operations network (22,453 requests) with the following columns:

```text
epoch	client_ip	user	method	url	status	bytes_out	bytes_in	content_type	user_agent
```

Goal:
1. Identify the infected host(s).
2. Separate the implant's C2 beacons from legitimate periodic traffic.
3. Reconstruct the document staged out through the beacons.

---

## 1. Initial Reconnaissance

Inspecting the distinct domains, user agents, and content types in `proxy_access.tsv` reveals several high-volume or periodic endpoints:

| Domain | Requests | Hosts | User-Agent | Content-Type | Behavior |
| :--- | :---: | :---: | :--- | :--- | :--- |
| `cdn.static-assets.example` | 8,916 | 14 | Chrome 124 / Firefox 125 | `application/octet-stream`, `text/html` | Normal web assets |
| `metrics.cdn-analytics.example` | 4,271 | 14 | Chrome 124 / Firefox 125 | `text/plain` | Browser-triggered analytics (`204 No Content`) |
| `ds.avupdate.example` | 2,592 | 6 | `AVAgent/9.1` | `application/json` | Legitimate AV definitions check (`GET /defs/latest.json`) |
| `api.wxnow.example` | 1,144 | 4 | `WxWidget/2.4 (Windows)` | `application/json` | Legitimate weather widget (`GET /v1/current?loc=aldoria-n`) |
| **`cdn-ward.example`** | **1,589** | **2** | **`Mozilla/5.0 (Windows NT 6.1; WOW64; Trident/7.0; rv:11.0) like Gecko`** | **`text/css`** | **Suspicious C2 beacon** |

---

## 2. Separating Periodic Traffic

Computing inter-arrival time statistics (`delta = t[i+1] - t[i]`) per `(domain, client_ip)` distinguishes legitimate scheduled polling from the implant:

- **`ds.avupdate.example`** (6 hosts, 432 requests each): Exact **600.00s** (10-minute) interval with `0.00s` standard deviation.
- **`api.wxnow.example`** (4 hosts, 284–288 requests each): **~900s** (15-minute) interval with uniform jitter (720s–1080s).
- **`cdn-ward.example`** (2 hosts): **~300s** (5-minute) interval with ~25% jitter (225s–375s, plus a 2.00s retransmission on `10.20.7.14`).

### Why `cdn-ward.example` Stands Out
1. **Outdated User-Agent:** Uses an IE11 on Windows 7 User-Agent (`Windows NT 6.1; WOW64; Trident/7.0; rv:11.0`), whereas all normal browsers on the network use Chrome 124 or Firefox 125 on Windows 10.
2. **Only 2 hosts affected:** Only `10.20.7.14` (`ard\user14`) and `10.20.8.21` (`ard\user21`) communicate with it.
3. **Structured Query Parameters:** Every request targets `/static/css/app.min.css?ver=<hex>&n=<seq>&d=<b64>` while returning `text/css` (`1380` bytes in).

---

## 3. Infected Hosts & Exfiltration Analysis

- **`10.20.8.21` (`ard\user21`)** — **756 requests** (`n=0..755`). Every `d` parameter is `cGluZw==` (base64 for `ping`), indicating an active implant sending keepalive beacons without staging a document.
- **`10.20.7.14` (`ard\user14`)** — **833 requests** (`n=0..831`, with one duplicate/retransmission at `n=17`).
  - `n=0..18`: Contain base64-encoded chunks of the exfiltrated document.
  - `n=19..831`: Empty `d=` keepalive beacons (813 requests).

---

## 4. Reconstructing the Exfiltrated Data

```python
import base64
import csv
from urllib.parse import parse_qs, urlparse

chunks = {}
with open("proxy_access.tsv", "r") as f:
    for row in csv.DictReader(f, delimiter="\t"):
        if row["client_ip"] == "10.20.7.14" and urlparse(row["url"]).netloc == "cdn-ward.example":
            qs = parse_qs(urlparse(row["url"]).query, keep_blank_values=True)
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

### Output
```text
OPLAN-HARBINGER-ANNEX-B // ASSEMBLY GRID 38T LM 4172 // AUTH bunabyte{b34c0n_h4unt1ng_j1tt3r_c4nt_h1d3_fr0m_m3}
```

---

## Summary

- **Infected Hosts:** `10.20.7.14` (`ard\user14`) and `10.20.8.21` (`ard\user21`)
- **C2 Domain:** `cdn-ward.example`
- **Flag:** `bunabyte{b34c0n_h4unt1ng_j1tt3r_c4nt_h1d3_fr0m_m3}`
