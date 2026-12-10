# CTF Write-up: The Adwa Chronicle II (`The_Chronicle`)

- **Category:** Reverse Engineering
- **Target:** `The_Chronicle` (`ELF 64-bit LSB pie executable, x86-64, with debug_info, not stripped`)
- **Key:** `LIONOFJUDAH`
- **Flag:** `AdwaCTF{VICTORY_OF_BLACK_PEOPLE_1896}`

## 1. Reconnaissance & Triage

Running `file` and `nm -C` shows the target is a 5,396,136-byte unstripped Rust binary containing two non-library functions in `.text`:
- `The_Real_ADWA::decoy_check_a` (`0xf150`)
- `The_Real_ADWA::main` (`0xf1d0`)

Checking strings in `.rodata` reveals the prompt and outcome messages:
```text
== The Adwa Chronicle II ==
Enter the key: 
ACCESS DENIED
ACCESS GRANTED
```

## 2. Static Analysis (`The_Real_ADWA::main`)

### Input Handling & Decoy (`0xf1e1`–`0xf984`)
1. Prints the banner/prompt and flushes stdout.
2. Reads a line from stdin and trims leading/trailing Unicode whitespace.
3. Calls `The_Real_ADWA::decoy_check_a` (`0xf815` / `0xf97f`), which allocates 8 heap bytes, writes `0x93808b5d23559b99`, grows capacity to write `'F'` (`0x46`) at index 8, frees the buffer, and returns nothing.

### Key Reconstruction (`0xf99d`–`0xfc8a`)
The binary dynamically reconstructs an 11-byte target key from four chunks using a 32-bit xorshift PRNG (`x ^= x << 13; x ^= x >> 17; x ^= x << 5`) and byte rotations over `.rodata` bytes (`0x4b9c`–`0x4ba4`, where `.rodata` VA matches file offset starting at `0x2f20`):

| Chunk | Address | First Byte | Encoded `.rodata` Bytes | PRNG Seed | Rotation | Decoded |
|---|---|---|---|---|---|---|
| `p1` | `0xf99d` | `0x4a` (`J`) | `0x4b9d..0x4b9e` (`2d 5f`) | `0xb4308f35` | `rol8(..., 6)` | `JUD` |
| `p2` | `0xfa35` | `0x4c` (`L`) | `0x4ba0..0x4ba1` (`e1 70`) | `0xedcc2ded` | `rol8(..., 5)` | `LIO` |
| `p3` | `0xfae0` | `0x41 0x48` | — | — | — | `AH` |
| `p4` | `0xfb2a` | `0x4e` (`N`) | `0x4ba3..0x4ba4` (`90 bf`) | `0x308a9b5b` | `rol8(..., 3)` | `NOF` |

Concatenating the chunks in order `p2 + p4 + p1 + p3` (`0xfbdc`–`0xfc38`) produces the 11-byte key: **`LIONOFJUDAH`**.

### Modified FNV-1a Hashing (`0xfcb0`–`0xfde8`)
Both the trimmed user input and `LIONOFJUDAH` are hashed using a 64-bit FNV-1a variant starting at `h = 0xcbf29ce484222325`, updating per byte with:

```python
h = ((h ^ byte) * 0x100000001b3) & 0xFFFFFFFFFFFFFFFF
h = ((h << 13) | (h >> 51)) & 0xFFFFFFFFFFFFFFFF
```

For `LIONOFJUDAH`, this yields `0xd715546bc5e7ada7`.

### Base-92 Ciphertext Decoding (`0xfea8`–`0x102cc`)
A 50-byte ASCII string is assembled from `.rodata` (`0x30e0`, `0x2f30`, `0x3140`, and `0x6f41`):
```text
#[rs]JofeSZY+U-3S~tWVc*'~4.HA][<4XeI=(FbR0~r-L03Ao
```
Each 5-character block is decoded as a base-92 integer over the 92-character printable alphabet (ASCII `!` through `~`, omitting `"` and `\`) into a 4-byte big-endian `uint32` (10 blocks = 40 bytes), and truncated to 37 bytes (`0x25` bytes):
```text
06f4b5aaae5cec19f1adf42f4ae944c1e1042ea74d6fdabef49bad4aa7c9a9cfcda8659fb4
```

### Keystream Decryption & Verification (`0xfe04`–`0xfea8`, `0x102d0`–`0x106c0`)
1. Computes `state = hash64(trimmed_input) ^ 0x5a17c39e4b8f0d21`.
2. Runs a 64-bit xorshift PRNG (`s ^= s << 13; s ^= s >> 7; s ^= s << 17`), emitting 8-byte little-endian blocks to build a 37-byte keystream, and XORs it with the ciphertext.
3. Checks `hash64(trimmed_input) == hash64(LIONOFJUDAH)` at `0x105f6` and validates UTF-8 (`core::str::converts::from_utf8` at `0x10611`).
4. On mismatch, prints `ACCESS DENIED`; on match, prints `ACCESS GRANTED` and the decrypted flag.

## 3. Solve Script

```python
import struct

data = open("The_Chronicle", "rb").read()


def xorshift32(x: int) -> int:
    x ^= (x << 13) & 0xFFFFFFFF
    x ^= x >> 17
    x ^= (x << 5) & 0xFFFFFFFF
    return x


def rol8(v: int, n: int) -> int:
    return ((v << n) | (v >> (8 - n))) & 0xFF


def decode_piece(first_byte: int, seed: int, ro_off: int, rol_amt: int) -> bytes:
    out = [first_byte]
    s = seed
    for i in (1, 2):
        s = xorshift32(s)
        out.append(rol8(data[ro_off + i], rol_amt) ^ (s & 0xFF))
    return bytes(out)


def rol64(v: int, n: int) -> int:
    return ((v << n) | (v >> (64 - n))) & 0xFFFFFFFFFFFFFFFF


def hash64(bs: bytes) -> int:
    h = 0xCBF29CE484222325
    for b in bs:
        h = ((h ^ b) * 0x100000001B3) & 0xFFFFFFFFFFFFFFFF
        h = rol64(h, 13)
    return h


# 1. Reconstruct key
p1 = decode_piece(0x4A, 0xB4308F35, 0x4B9C, 6)
p2 = decode_piece(0x4C, 0xEDCC2DED, 0x4B9F, 5)
p3 = b"AH"
p4 = decode_piece(0x4E, 0x308A9B5B, 0x4BA2, 3)
key = p2 + p4 + p1 + p3
print("Key:", key.decode())

# 2. Decode base-92 ciphertext
enc_ct = data[0x30E0:0x30F0] + data[0x2F30:0x2F40] + data[0x3140:0x3150] + b"Ao"
alphabet = (
    data[0x3150:0x3160]
    + data[0x3050:0x3060]
    + data[0x3010:0x3020]
    + data[0x30D0:0x30E0]
    + data[0x30F0:0x3100]
    + bytes(range(0x73, 0x7F))
)

ct_bytes = bytearray()
for i in range(0, 50, 5):
    val = 0
    for ch in enc_ct[i : i + 5]:
        val = val * 92 + alphabet.index(ch)
    ct_bytes.extend(struct.pack(">I", val))
ct = bytes(ct_bytes[:37])

# 3. Generate keystream and decrypt
state = hash64(key) ^ 0x5A17C39E4B8F0D21
ks = bytearray()
while len(ks) < 37:
    state ^= (state << 13) & 0xFFFFFFFFFFFFFFFF
    state ^= state >> 7
    state ^= (state << 17) & 0xFFFFFFFFFFFFFFFF
    ks.extend(struct.pack("<Q", state))

flag = bytes(a ^ b for a, b in zip(ct, ks[:37]))
print("Flag:", flag.decode())
```

## 4. Verification

Because `The_Chronicle` lacks the execute bit (`-rw-rw-r--`), invoking it through `/lib64/ld-linux-x86-64.so.2` verifies the live binary without modifying permissions:

```text
$ printf "WRONG\n\n" | /lib64/ld-linux-x86-64.so.2 "./The_Chronicle"
== The Adwa Chronicle II ==
Enter the key: ACCESS DENIED

$ printf "LIONOFJUDAH\n\n" | /lib64/ld-linux-x86-64.so.2 "./The_Chronicle"
== The Adwa Chronicle II ==
Enter the key: ACCESS GRANTED
AdwaCTF{VICTORY_OF_BLACK_PEOPLE_1896}
```
