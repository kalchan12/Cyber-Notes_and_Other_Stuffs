# The Cover-up 04 — Writeup

**Category:** Forensics / Windows Prefetch Analysis  
**Event:** East Africa Cybersecurity and AI Summit CTF 2026 (*Operation Telecom Takedown*)  
**Flag Format:** `EACAS{...}`

## Challenge Description

> The attacker was careful. Before deploying the ransomware, they deleted most of their tools from the compromised system. The files are gone, and the Recycle Bin was emptied.
>
> But Windows keeps a secret record. Every time a program runs, Windows Prefetch creates a trace file in `C:\Windows\Prefetch`. Even after the executable is deleted, the Prefetch file remains proving the program was executed.
>
> We pulled a Prefetch file from the compromised workstation. We suspect the attacker ran a well-known credential-dumping tool. Analyze the Prefetch file to identify what was executed.

## Artifacts

- `artifacts/MIMIKATZ.EXE-F084BEA4.pf` — Windows 10/11 compressed (`MAM\x04`) Prefetch file.

## Analysis

1. **Header Inspection:**
   - The file begins with `MAM\x04` followed by the uncompressed size (`17762` bytes), indicating a Windows 10+ Prefetch file compressed with **XPRESS Huffman**.

2. **Decompression & Parsing:**
   - Decompressing the XPRESS Huffman payload yields a valid Prefetch v31 (`\x1f\x00\x00\x00SCCA`) structure.
   - The executable name field in the Prefetch header (offset `0x10`, UTF-16LE) is:
     ```text
     MIMIKATZ.EXE
     ```
   - The referenced file path inside the decompressed Prefetch strings confirms execution from:
     ```text
     \VOLUME{01dc98679b182722-269b4b6f}\USERS\A\APPDATA\LOCAL\TEMP\CTF_CH4_1148861462\MIMIKATZ.EXE
     ```

## Flag

```text
EACAS{MIMIKATZ.EXE}
```

*(Note: If the submission platform normalizes or expects lowercase, try `EACAS{mimikatz.exe}`.)*
