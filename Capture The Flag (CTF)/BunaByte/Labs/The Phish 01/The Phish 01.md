# The Phish 01

- **Category:** Forensics / Email Analysis
- **Event:** East Africa Cybersecurity and AI Summit CTF 2026 (*Operation Telecom Takedown*)
- **Artifact:** `urgent_update.eml` (plus `PLAYER_BRIEFING.html` for flag format)
- **Flag format:** `EACAS{...}`

## Overview

A senior sysadmin (`a.mansour@telecom-corp.local`) received a spoofed "Critical Server Update" email pretending to be from internal IT and clicked the link. The task was to trace the raw email headers and find the attacker's real originating IP.

## Analysis

Reading the `Received` headers from top (newest hop) to bottom (oldest hop):

1. **Internal mail relays (`192.168.10.x`):**
   - `mail-gw.telecom-corp.local [192.168.10.25]` -> `mx-primary.telecom-corp.local`
   - `mail-filter.telecom-corp.local [192.168.10.30]` -> `mail-gw.telecom-corp.local`

2. **First external/untrusted hop (`10.99.5.105`):**
   ```text
   Received: from smtp-relay.telecom-corp.local (unknown [10.99.5.105])
   	by mail-filter.telecom-corp.local (Postfix) with ESMTP id 3R9wTx2CfKv7pQs
   	for <a.mansour@telecom-corp.local>; Mon, 14 Jun 2026 01:47:21 +0300 (AST)
   	(envelope-from it-updates@telecom-corp.local)
   ```
   The sender claimed to be `smtp-relay.telecom-corp.local`, but reverse DNS failed (`unknown`) and the real connecting IP was `10.99.5.105`.

3. **Matching `X-Originating-IP` header:**
   ```text
   X-Originating-IP: [10.99.5.105]
   ```

4. **Failed sender checks:**
   ```text
   Authentication-Results: mail-gw.telecom-corp.local;
   	spf=softfail smtp.mailfrom=it-updates@telecom-corp.local;
   	dkim=none;
   	dmarc=fail (p=none) header.from=telecom-corp.local
   ```
   SPF softfail, no DKIM signature, and a DMARC failure all confirm the internal address was spoofed.

## Flag

```text
EACAS{****************}
```
