# The Phish 01 — Writeup

**Category:** Forensics / Email Analysis  
**Event:** East Africa Cybersecurity and AI Summit CTF 2026 (*Operation Telecom Takedown*)  
**Flag Format:** `EACAS{...}`

## Challenge Description

> Our email gateway flagged a suspicious message after the breach had already occurred. It was sent to Ahmad Mansour, a senior systems administrator with elevated privileges to the billing infrastructure.
>
> The email appeared to come from the internal IT department, urging Ahmad to install a "Critical Server Update" immediately. He clicked the link.
>
> We've extracted the raw email from the gateway logs. Your job: find the attacker's real IP address hidden in the email headers.

## Artifacts

- `artifacts/urgent_update.eml` — Raw phishing email extracted from gateway logs.
- `artifacts/PLAYER_BRIEFING.html` — Operation briefing containing the standardized flag format (`EACAS{your_flag_here}`).

## Analysis

Inspecting the headers of `artifacts/urgent_update.eml` from top to bottom (newest hop to oldest hop):

1. **Internal Mail Hops (`192.168.10.x`):**
   - `mail-gw.telecom-corp.local [192.168.10.25]` → `mx-primary.telecom-corp.local`
   - `mail-filter.telecom-corp.local [192.168.10.30]` → `mail-gw.telecom-corp.local`

2. **Suspicious Originating Hop (`10.99.5.105`):**
   ```text
   Received: from smtp-relay.telecom-corp.local (unknown [10.99.5.105])
   	by mail-filter.telecom-corp.local (Postfix) with ESMTP id 3R9wTx2CfKv7pQs
   	for <a.mansour@telecom-corp.local>; Mon, 14 Jun 2026 01:47:21 +0300 (AST)
   	(envelope-from it-updates@telecom-corp.local)
   ```
   The sender claimed to be `smtp-relay.telecom-corp.local` in the `HELO`/`EHLO`, but reverse DNS failed (`unknown`) and the actual connecting IP was `10.99.5.105`.

3. **Originating IP Header:**
   ```text
   X-Originating-IP: [10.99.5.105]
   ```

4. **Authentication Failures:**
   ```text
   Authentication-Results: mail-gw.telecom-corp.local;
   	spf=softfail smtp.mailfrom=it-updates@telecom-corp.local;
   	dkim=none;
   	dmarc=fail (p=none) header.from=telecom-corp.local
   ```
   SPF softfail, missing DKIM, and DMARC failure confirm the internal sender (`it-updates@telecom-corp.local`) was spoofed.

## Flag

```text
EACAS{10.99.5.105}
```
