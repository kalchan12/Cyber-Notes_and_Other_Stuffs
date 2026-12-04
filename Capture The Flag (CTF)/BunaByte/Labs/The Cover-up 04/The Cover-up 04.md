# The Cover-up 04

- **Category:** Forensics / Windows Prefetch Analysis
- **Event:** East Africa Cybersecurity and AI Summit CTF 2026 (*Operation Telecom Takedown*)
- **Artifact:** `MIMIKATZ.EXE-F084BEA4.pf`
- **Flag format:** `EACAS{...}`

## Overview

The attacker deleted their tools and emptied the Recycle Bin before deploying ransomware, leaving Windows Prefetch (`C:\Windows\Prefetch`) as the main trace of execution. The task was to inspect the recovered `.pf` file and identify the credential-dumping tool that ran.

## Analysis

1. **Check the header:**  
   The file starts with `MAM\x04` followed by an uncompressed size of `17,762` bytes, which is a standard Windows 10/11 Prefetch file compressed with **XPRESS Huffman**.

2. **Decompress and inspect:**  
   Decompressing yields a valid Prefetch v31 (`\x1f\x00\x00\x00SCCA`) header. The executable name stored at offset `0x10` (UTF-16LE) is:

   ```text
   MIMIKATZ.EXE
   ```

   The referenced path list inside the file also records where it ran from:

   ```text
   \VOLUME{01dc98679b182722-269b4b6f}\USERS\A\APPDATA\LOCAL\TEMP\CTF_CH4_1148861462\MIMIKATZ.EXE
   ```

## Flag

```text
EACAS{****************}
```
