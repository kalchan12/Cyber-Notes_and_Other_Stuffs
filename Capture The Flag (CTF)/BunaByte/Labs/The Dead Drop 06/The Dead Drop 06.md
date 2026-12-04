# The Dead Drop 06

- **Category:** Forensics / File Carving
- **Event:** East Africa Cybersecurity and AI Summit CTF 2026 (*Operation Telecom Takedown*)
- **Artifact:** `usb_backup.jpg` (821 bytes)
- **Flag format:** `EACAS{...}`

## Overview

A USB drive recovered from the server room held a single file, `usb_backup.jpg`. It looked larger than expected for the image contents, suggesting appended data. The task was to carve out whatever was hidden inside.

## Analysis

1. **Scan for embedded files:**  
   ```bash
   binwalk artifacts/usb_backup.jpg
   ```
   ```text
   DECIMAL       HEXADECIMAL     DESCRIPTION
   --------------------------------------------------------------------------------
   0             0x0             JPEG image data, JFIF standard 1.01
   332           0x14C           Zip archive data, at least v2.0 to extract, compressed size: 351, uncompressed size: 1028, name: customer_records.txt
   799           0x31F           End of Zip archive, footer length: 22
   ```
   The JPEG ends at byte `330` (`\xff\xd9`), and a `489`-byte ZIP archive starts right after at offset `332` (`0x14C`).

2. **Extract `customer_records.txt`:**  
   ```python
   import io
   import zipfile

   data = open("artifacts/usb_backup.jpg", "rb").read()
   zf = zipfile.ZipFile(io.BytesIO(data[332:]))
   print(zf.read("customer_records.txt").decode("utf-8"))
   ```

   Inside the extracted text file:

   ```text
   VERIFICATION TOKEN:
   EACAS{****************}
   ```

## Flag

```text
EACAS{****************}
```
