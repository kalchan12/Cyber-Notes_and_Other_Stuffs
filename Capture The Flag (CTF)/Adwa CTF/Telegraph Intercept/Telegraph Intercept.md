# Telegraph Intercept - Writeup

- **Category:** Forensics / Network Analysis / Cryptography
- **Author:** Natnael
- **Date:** Nov 15, 2026

---

## Challenge Description

> On the eve of battle, the copper wire between Sauria and the coast hummed with frantic Italian telegraphs. Tigrayan wiremen tapped the line and recorded the traffic alongside the relay switchboard log.
> 
> Amidst the garrison chatter, General Baratieri's midnight orders slid across the wire in code. Piece together what was spoken in the dark.

**Files Provided:**
- `intercept.pcap`
- `wiretap_log.txt`

---

## 1. Overview & Reconnaissance

The provided `wiretap_log.txt` outlines the scenario and gives mission instructions:
- The capture contains Italian military telegraph traffic running **IMTP/1.0** over TCP port 1896.
- The Cipher Bureau broadcast an XOR encryption key across the wire.
- Three encrypted telegrams are marked by `WIRE_ID` suffixes (`A`, `B`, `C`).
- Decoding and XOR-decrypting each telegram's `DATA` field reveals the flag fragments.

---

## 2. Packet Analysis

### Finding the Cipher Bureau Key
Searching the packet capture for key rotation messages:

```bash
$ tshark -r intercept.pcap -Y 'tcp.payload contains "KEY"' -T fields -e text
```

In Packet #35:
```text
IMTP/1.0 SYSTEM_KEY_ROTATION UNIT=CIPHER_BUREAU KEY_ID=ADWA EPOCH=18960229
```
The key broadcast by the Cipher Bureau is `ADWA`.

### Extracting the Encrypted Telegrams
Filtering for `ENCRYPTED_TELEGRAM` packets:

```bash
$ tshark -r intercept.pcap -Y 'tcp.payload contains "ENCRYPTED_TELEGRAM"' -T fields -e frame.number -e data.text
```

Three legitimate encrypted telegrams are identified (along with decoys):
1. **Packet #92 (`WIRE_6438_A`):**
   ```text
   AgsZBwgAEg8VDRYNYRASDQQDBQARDHcFCBcHABUHH3tLAgUODH53Ag4JGggSFxYTCAt3AggSHg0EZBEEEwAeDwAKEw5hCRYTFQ0ZCEsQGHthAxIPBBYWDQRkGBMEFwMEYQYWEwAQHgQTDV0OEQEFABUNAQQeDRN7YXI2dHZ8bnl4JWN5J3VveXcgNnInJjRxI04REwADGgQPEG1hcGtkSwMLExh7ZBYlNiUUFQc/IyQtITAzIE4=
   ```
2. **Packet #148 (`WIRE_6438_B`):**
   ```text
   AgsZBwgAEg8VDRYNYRASDQQDBQARDHcFCBcHABUHH3tLAgUODH53Ag4JGggSFxYTCAt3AggSHg0EZBEEEwAeDwAKEw5hCRYTFQ0ZCEsQGHthAxIPBBYWDQRkGBMEFwMEYQYWEwAQHgQTDV0HEwUQDAQKA3thdnhySwYYBRh+dzEpaT4vNSElIiQ0Ix52dl0=
   ```
3. **Packet #207 (`WIRE_6438_C`):**
   ```text
   AgsZBwgAEg8VDRYNYRASDQQDBQARDHcFCBcHABUHH3tLAgUODH53Ag4JGggSFxYTCAt3AggSHg0EZBEEEwAeDwAKEw5hCRYTFQ0ZCEsQGHthAxIPBBYWDQRkGBMEFwMEYQYWEwAQHgQTDV0HEwUQDAQKA3thd3hySwYYBRh+d3F3JWV0cyBvc3h0YXcnOV0AFBAfe2EAGB4PCwMeBAoQAAYBCBYIEB8OFBAIAg4KBA4NDRMAFQ0YD0s=
   ```

---

## 3. Decryption & Reconstruction

Each payload is Base64-decoded and decrypted using repeating-key XOR with the key `ADWA`:

```python
import base64

key = b"ADWA"

def xor_decrypt(b64_data, key):
    raw = base64.b64decode(b64_data)
    return bytes([b ^ key[i % len(key)] for i, b in enumerate(raw)]).decode()

payloads = [
    ("WIRE_6438_A", "AgsZBwgAEg8VDRYNYRASDQQDBQARDHcFCBcHABUHH3tLAgUODH53Ag4JGggSFxYTCAt3AggSHg0EZBEEEwAeDwAKEw5hCRYTFQ0ZCEsQGHthAxIPBBYWDQRkGBMEFwMEYQYWEwAQHgQTDV0OEQEFABUNAQQeDRN7YXI2dHZ8bnl4JWN5J3VveXcgNnInJjRxI04REwADGgQPEG1hcGtkSwMLExh7ZBYlNiUUFQc/IyQtITAzIE4="),
    ("WIRE_6438_B", "AgsZBwgAEg8VDRYNYRASDQQDBQARDHcFCBcHABUHH3tLAgUODH53Ag4JGggSFxYTCAt3AggSHg0EZBEEEwAeDwAKEw5hCRYTFQ0ZCEsQGHthAxIPBBYWDQRkGBMEFwMEYQYWEwAQHgQTDV0HEwUQDAQKA3thdnhySwYYBRh+dzEpaT4vNSElIiQ0Ix52dl0="),
    ("WIRE_6438_C", "AgsZBwgAEg8VDRYNYRASDQQDBQARDHcFCBcHABUHH3tLAgUODH53Ag4JGggSFxYTCAt3AggSHg0EZBEEEwAeDwAKEw5hCRYTFQ0ZCEsQGHthAxIPBBYWDQRkGBMEFwMEYQYWEwAQHgQTDV0HEwUQDAQKA3thd3hySwYYBRh+d3F3JWV0cyBvc3h0YXcnOV0AFBAfe2EAGB4PCwMeBAoQAAYBCBYIEB8OFBAIAg4KBA4NDRMAFQ0YD0s=")
]

for name, payload in payloads:
    print(f"=== {name} ===")
    print(xor_decrypt(payload, key))
```

### Decrypted Content:

#### Telegram A (Fragment 1/3):
```text
CONFIDENTIAL TELEGRAPH DISPATCH:
FROM: COMMISSARIO CIVILE FERDINANDO MARTINI
TO: GENERALE ORESTE BARATIERI
OPERATIVE_ID: 6a578989a48f1886da3fbc0b
FRAGMENT: 1/3
BODY: AdwaCTF{telegra
```

#### Telegram B (Fragment 2/3):
```text
CONFIDENTIAL TELEGRAPH DISPATCH:
FROM: COMMISSARIO CIVILE FERDINANDO MARTINI
TO: GENERALE ORESTE BARATIERI
FRAGMENT: 2/3
BODY: ph-intercept_72
```

#### Telegram C (Fragment 3/3):
```text
CONFIDENTIAL TELEGRAPH DISPATCH:
FROM: COMMISSARIO CIVILE FERDINANDO MARTINI
TO: GENERALE ORESTE BARATIERI
FRAGMENT: 3/3
BODY: 06a252d829066f}
AUTH: DO_NOT_ENGAGE_WITHOUT_CONSOLIDATION
```

---

## 4. Assembled Flag

Concatenating the three fragments:
`AdwaCTF{telegra` + `ph-intercept_72` + `06a252d829066f}`

```text
AdwaCTF{telegraph-intercept_7206a252d829066f}
```
