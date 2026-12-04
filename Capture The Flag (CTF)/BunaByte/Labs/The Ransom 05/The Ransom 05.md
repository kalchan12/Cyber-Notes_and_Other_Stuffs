# The Ransom 05 — Writeup

**Category:** Reverse Engineering / Cryptography  
**Event:** East Africa Cybersecurity and AI Summit CTF 2026 (*Operation Telecom Takedown*)  
**Flag Format:** `EACAS{...}`

## Challenge Description

> We found the attacker's encryption script on the compromised file server. It's the exact tool they used to lock the customer billing database.
>
> The encrypted database file was recovered alongside the script. The encryption key appears to be embedded somewhere in the code but the attacker used obfuscation to hide it.

## Artifacts

- `artifacts/encrypt_db.py` — TelecomCrypt v2.1 encryption script.
- `artifacts/customer_db.enc` — Encrypted customer billing database (`1664` bytes).

## Analysis

Inspecting `artifacts/encrypt_db.py` reveals the full encryption routine:

1. **Embedded Key (`_SYS_VALIDATION`):**
   ```python
   _SYS_VALIDATION = [
       0x54, 0x33, 0x6C, 0x33, 0x63, 0x30, 0x6D,
       0x5F, 0x4B, 0x33, 0x79, 0x5F, 0x32, 0x30,
       0x32, 0x36,
   ]
   ```
   Converting the byte array to ASCII gives `T3l3c0m_K3y_2026`.

2. **Key Derivation (`_derive_session_key`):**
   Starting from `raw_key = bytes(_SYS_VALIDATION)`, the script runs 3 rounds (`_ROUNDS = 3`) of iterative MD5 hashing:
   ```python
   derived = hashlib.md5(derived + b"cbsc-primary-node-07" + struct.pack(">I", i)).digest()
   ```

3. **File Format (`_generate_header`):**
   The first `32` bytes of `customer_db.enc` are a header:
   - `4` bytes: Magic `TCDB`
   - `2` bytes: Version (`0x0201`)
   - `8` bytes: Big-endian original plaintext size (`1624` bytes)
   - `8` bytes: Big-endian timestamp
   - `10` bytes: Reserved (`\x00` * 10)

4. **Symmetric Cipher (`_apply_cipher`):**
   Each byte of the padded payload is XORed with `key[i % 16] ^ ((i * 7 + 3) & 0xFF)`. Because XOR is symmetric, applying the same transformation to `data[32:]` and truncating to `orig_size` (`1624` bytes) recovers the plaintext database.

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

pt = bytes(ct[i] ^ derived[i % len(derived)] ^ ((i * 7 + 3) & 0xFF) for i in range(len(ct)))
print(pt[:orig_size].decode("utf-8"))
```

Running this prints the decrypted billing database header containing the recovery verification token:

```text
RECOVERY VERIFICATION TOKEN:

EACAS{database_recovered_successfully}
```

## Flag

```text
EACAS{database_recovered_successfully}
```
