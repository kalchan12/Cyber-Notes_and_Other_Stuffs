# The Dead Drop 06 — Writeup

**Category:** Forensics / Steganography & File Carving  
**Event:** East Africa Cybersecurity and AI Summit CTF 2026 (*Operation Telecom Takedown*)  
**Flag Format:** `EACAS{...}`

## Challenge Description

> During the physical investigation, security found a USB drive hidden under a desk in the server room. The drive contained a single file—what appears to be a corrupted JPEG image labeled `usb_backup.jpg`.
>
> Our initial analysis shows the image is unusually large for a photo of this resolution. We suspect the attacker hid stolen data inside the image file before attempting to smuggle it out of the building.
>
> Extract the hidden data from the image to recover the stolen customer records.

## Artifacts

- `artifacts/usb_backup.jpg` — JPEG carrier (`821` bytes) with appended ZIP archive.

## Analysis

1. **Signature / Embedded File Scan (`binwalk`):**
   ```bash
   binwalk artifacts/usb_backup.jpg
   ```
   Output:
   ```text
   DECIMAL       HEXADECIMAL     DESCRIPTION
   --------------------------------------------------------------------------------
   0             0x0             JPEG image data, JFIF standard 1.01
   332           0x14C           Zip archive data, at least v2.0 to extract, compressed size: 351, uncompressed size: 1028, name: customer_records.txt
   799           0x31F           End of Zip archive, footer length: 22
   ```
   The JPEG image ends at offset `330` (`\xff\xd9`), and a `489`-byte ZIP archive containing `customer_records.txt` is appended immediately after at offset `332` (`0x14C`).

2. **Extraction:**
   Extracting `customer_records.txt` from offset `332` with Python's `zipfile` module:
   ```python
   import io, zipfile

   data = open("artifacts/usb_backup.jpg", "rb").read()
   zf = zipfile.ZipFile(io.BytesIO(data[332:]))
   print(zf.read("customer_records.txt").decode("utf-8"))
   ```
   The extracted file contains the exfiltrated database summary and verification token:
   ```text
   VERIFICATION TOKEN:
   EACAS{customer_data_secured}
   ```

## Flag

```text
EACAS{customer_data_secured}
```
