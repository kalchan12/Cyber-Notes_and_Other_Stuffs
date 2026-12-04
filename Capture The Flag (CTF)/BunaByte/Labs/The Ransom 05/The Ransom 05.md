# The Ransom 05

- **Category:** Reverse Engineering / Crypto
- **Event:** East Africa Cybersecurity and AI Summit CTF 2026 (*Operation Telecom Takedown*)
- **Artifacts:** `encrypt_db.py`, `customer_db.enc` (1,664 bytes)
- **Flag format:** `EACAS{...}`

## Overview

Alongside the encrypted billing database (`customer_db.enc`), responders recovered the attacker's Python script (`encrypt_db.py`, "TelecomCrypt v2.1"). The task was to reverse the script's key derivation and cipher, decrypt the database, and pull the verification token.

## Analysis

Reading through `encrypt_db.py` broke the scheme down into four parts:

1. **Hardcoded key (`_SYS_VALIDATION`):**  
   ```python
   _SYS_VALIDATION = [
       0x54, 0x33, 0x6C, 0x33, 0x63, 0x30, 0x6D,
       0x5F, 0x4B, 0x33, 0x79, 0x5F, 0x32, 0x30,
       0x32, 0x36,
   ]
   ```
   Decoded as ASCII, those bytes spell `T3l3c0m_K3y_2026`.

2. **Key derivation (`_derive_session_key`):**  
   Starting from `bytes(_SYS_VALIDATION)`, it runs 3 rounds of MD5:
   ```python
   derived = hashlib.md5(derived + b"cbsc-primary-node-07" + struct.pack(">I", i)).digest()
   ```

3. **File header (first 32 bytes):**  
   - `4` bytes: magic (`TCDB`)
   - `2` bytes: version (`0x0201`)
   - `8` bytes: big-endian original plaintext length (`1,624` bytes)
   - `8` bytes: big-endian timestamp
   - `10` bytes: reserved padding

4. **Cipher (`_apply_cipher`):**  
   Every byte of the padded payload is XORed with `key[i % 16] ^ ((i * 7 + 3) & 0xFF)`. Because XOR is symmetric, running the exact same transformation on `data[32:]` and slicing to `orig_size` recovers the plaintext.

## Decryption Script

```python
import hashlib
import struct

_SYS_VALIDATION = [
    0x54, 0x33, 0x6C, 0x33, 0x63, 0x30, 0x6D,
    0x5F, 0x4B, 0x33, 0x79, 0x5F, 0x32, 0x30,
    0x32, 0x36,
]
_INTEGRITY_SALT = b"cbsc-primary-node-07"

derived = bytes(_SYS_VALIDATION)
for i in range(3):
    derived = hashlib.md5(derived + _INTEGRITY_SALT + struct.pack(">I", i)).digest()

data = open("artifacts/customer_db.enc", "rb").read()
_, orig_size, _ = struct.unpack_from(">HQQ", data, 4)
ct = data[32:]

pt = bytes(
    ct[i] ^ derived[i % len(derived)] ^ ((i * 7 + 3) & 0xFF)
    for i in range(len(ct))
)
print(pt[:orig_size].decode("utf-8"))
```

The decrypted database header prints:

```text
RECOVERY VERIFICATION TOKEN:

EACAS{****************}
```

## Flag

```text
EACAS{****************}
```
