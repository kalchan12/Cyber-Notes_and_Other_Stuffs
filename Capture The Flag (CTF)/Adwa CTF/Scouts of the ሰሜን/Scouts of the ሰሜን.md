# Scouts of the ሰሜን - Writeup

- **Category:** Cryptography
- **Author:** Natnael
- **Date:** Nov 14, 2026

---

## Challenge Description

> "From the heights above the clouds, our eyes see every camp on the plains of Sauria." Ras Alula's scouts sent a sealed runner's message before the battle broke. Two documents survived — a field dispatch and a signals log. The message itself sits encoded in the log, but the key died with the mountain.

**File:** `recon_dispatch.txt`

---

## 1. Reconnaissance & Dispatch Analysis

Inspecting [recon_dispatch.txt](file:///home/psycho/AdwaCTF/Scouts%20of%20the%20ሰሜን/recon_dispatch.txt):

```text
PRIMARY OBSERVATION REDOUBT:
  - Coordinates: 14.1750° N, 38.8917° E
  - Elevation:   2,434 m

INTERCEPTED RUNNER WIRE:
SrhoFTX{gncxtk-cq-hke_28771958x43568ql}
```

The clue states:
> *"the key died with the mountain."*

The coordinates `14.1750° N, 38.8917° E` and elevation `2,434 m` correspond to the prominent mountain overlooking the battlefield of Adwa: **Mount Soloda** (Amharic: ሶሎዳ).

---

## 2. Cryptanalysis

Given the standard flag format `AdwaCTF{...}`:

Comparing the ciphertext prefix `SrhoFTX` to the plaintext `AdwaCTF`:

| Pos | Cipher | Plain | Shift (C - P mod 26) | Key Letter |
|---|---|---|---|---|
| 0 | `S` (18) | `A` (0) | 18 | `S` |
| 1 | `r` (17) | `d` (3) | 14 | `O` |
| 2 | `h` (7) | `w` (22) | 11 | `L` |
| 3 | `o` (14) | `a` (0) | 14 | `O` |
| 4 | `F` (5) | `C` (2) | 3 | `D` |
| 5 | `T` (19) | `T` (19) | 0 | `A` |
| 6 | `X` (23) | `F` (5) | 18 | `S` |

The shifts repeat with period 6: **`SOLODA`**.

This confirms a classical **Vigenère cipher** keyed with the word `SOLODA` (preserving punctuation and digits).

---

## 3. Decryption

Decryption script in Python:

```python
ciphertext = "SrhoFTX{gncxtk-cq-hke_28771958x43568ql}"
key = "soloda"

def decrypt_vigenere(ct, key):
    pt = []
    key_idx = 0
    for c in ct:
        if 'a' <= c <= 'z':
            k = ord(key[key_idx % len(key)].lower()) - ord('a')
            pt.append(chr((ord(c) - ord('a') - k) % 26 + ord('a')))
            key_idx += 1
        elif 'A' <= c <= 'Z':
            k = ord(key[key_idx % len(key)].lower()) - ord('a')
            pt.append(chr((ord(c) - ord('A') - k) % 26 + ord('A')))
            key_idx += 1
        else:
            pt.append(c)
    return "".join(pt)

print(decrypt_vigenere(ciphertext, key))
```

Output:
```text
AdwaCTF{scouts-of-the_28771958f43568ca}
```

Notice that the tail decrypts from `...28771958x43568ql}` into `...28771958f43568ca}`, forming a valid 16-character hexadecimal hash (`28771958f43568ca`).

---

## Flag

```text
AdwaCTF{scouts-of-the_28771958f43568ca}
```
