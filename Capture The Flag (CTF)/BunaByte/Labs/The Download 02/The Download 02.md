# The Download 02

- **Category:** Forensics / Network Traffic Analysis
- **Event:** East Africa Cybersecurity and AI Summit CTF 2026 (*Operation Telecom Takedown*)
- **Artifact:** `network_capture.pcap`
- **Flag format:** `EACAS{...}`

## Overview

Picking up after *The Phish 01*, the workstation clicked the link in the spoofed email while packet capture was running on the VLAN. The goal was to find the filename downloaded from the attacker's host.

## Analysis

Listing the packets with `tshark`:

```bash
tshark -r network_capture.pcap
```

There were only 11 packets in the capture, so the whole story was easy to follow:

1. **DNS lookup (frames 4–5):**  
   The admin workstation (`192.168.1.50`) queried `192.168.1.10` for `telecom-update-server.local`, which resolved to `10.99.5.105` — the same IP traced in *The Phish 01*.

2. **HTTP download (frames 6–11, TCP stream 0):**  
   Reassembling stream 0 (`tshark -r network_capture.pcap -q -z follow,tcp,ascii,0`) showed the request:

   ```http
   GET /updates/billing_patch_v2.exe HTTP/1.1
   Host: telecom-update-server.local
   User-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36
   Accept: application/octet-stream, */*
   ```

   And the server reply:

   ```http
   HTTP/1.1 200 OK
   Server: Apache/2.4.52
   Content-Type: application/x-msdownload
   Content-Disposition: attachment; filename="billing_patch_v2.exe"
   Content-Length: 66
   ```

   The body started with `MZ`, confirming a Windows PE file named `billing_patch_v2.exe`.

## Flag

```text
EACAS{****************}
```
