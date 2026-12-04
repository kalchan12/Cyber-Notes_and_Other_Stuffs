# AdwaCTF - Ayer Menged

* **Category:** Forensics
* **Date:** Jul 13, 2026
* **First Blood:** gugut
* **Challenge File:** [`ayer_menged.jpg`](file:///home/psycho/ctf/adwactf/Ayer%20Menged/ayer_menged.jpg)

---

## Challenge Description

> An aviation enthusiast and amateur plane spotter recently took this striking photo of a flagship Ethiopian Airlines aircraft sitting on the apron during a stormy day. They proudly shared the high-resolution shot on an online forum to show off their new camera gear. However, our threat intelligence team suspects this wasn't just an innocent hobbyist upload. Internal indicators suggest the user profile is linked to an insider threat group trying to exfiltrate an asset tracking key from the terminal operations network. They didn't alter the pixels, but they hid the verification token deep within the image structure before posting it. Can you analyze the file properties, cut through the noise, and extract the hidden key? use ctf-forensics or related skills

---

## Forensic Analysis

### 1. Identifying the Stego Type
The description explicitly states:
- *"They didn't alter the pixels"* &rarr; Not visual/spatial domain steganography (no LSB, bitplanes, or palette manipulation).
- *"hid the verification token deep within the image structure"* &rarr; Points directly to structural EXIF metadata tags, TIFF directory entries, or APP markers.

### 2. Metadata Extraction
Using `exiftool` to inspect all embedded metadata:

```bash
exiftool ayer_menged.jpg
```

Output highlights:
```text
Make                            : Fujifilm
Camera Model Name               : X-T5
Artist                          : Spotter_ET
Copyright                       : © 2026 Ayer Menged Media
XP Title                        : Ayer Menged - Flight Operations Overview
XP Comment                      : Pre-flight inspection complete. Payload verified.
User Comment                    : Terminal Logs: Route tracking key confirmed. Flag: AdwaCTF{4y3r_m3ng3d_051nt_v3r1f13d}
```

The exfiltrated tracking key and verification token were stored inside the EXIF `UserComment` tag.

---

## Flag

```text
AdwaCTF{4y3r_m3ng3d_051nt_v3r1f13d}
```
