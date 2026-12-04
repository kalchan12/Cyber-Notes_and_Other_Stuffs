# The Emperor's ማህተም (The Emperor's Signature) - Writeup

- **Category:** Forensics / Steganography
- **Author:** Natnael
- **Date:** Nov 14, 2026

---

## Challenge Description

> An intercepted parchment depicts the Lion of Judah and the imperial tricolor. The sentries dismissed it as ceremonial art, but the Emperor's couriers never ride with empty banners.
> 
> Look closer—the parchment holds more than ink and thread.

**Attachment:** `imperial_seal.png`

---

## 1. Initial Inspection

We start by analyzing the provided image file `imperial_seal.png` using basic file metadata and forensic inspection tools:

```bash
$ file imperial_seal.png
imperial_seal.png: PNG image data, 400 x 400, 8-bit/color RGB, non-interlaced

$ exiftool imperial_seal.png
```

`exiftool` reveals a crucial warning at the end of the file:
```text
Warning                         : [minor] Trailer data after PNG IEND chunk
```

Standard PNG images terminate with the `IEND` chunk (`49 45 4E 44 AE 42 60 82`). Any bytes appearing after this chunk are typically ignored by image viewers and often indicate appended payload data.

---

## 2. Analyzing Appended Data

Inspecting the trailing strings of `imperial_seal.png`:

```bash
$ strings imperial_seal.png | tail -n 15
IEND
Iw]M
imperial_proclamation.txt-
Zog;%W8
w! V
M4**$7
?Ls*M
1|d}
Iw]M
imperial_proclamation.txtPK
```

We see the signature string `PK` and references to `imperial_proclamation.txt`, which indicates that a ZIP archive is appended to the PNG image.

---

## 3. Extracting the Hidden Archive

We can locate the ZIP header (`PK\x03\x04`) and carve out the archive using a short Python one-liner (or `binwalk` / `foremost`):

```bash
python3 -c '
with open("imperial_seal.png", "rb") as f:
    data = f.read()

idx = data.find(b"PK\x03\x04")
print(f"Zip header found at offset {idx}")
with open("extracted.zip", "wb") as out:
    out.write(data[idx:])
'
```

Next, unpack the archive:

```bash
$ unzip extracted.zip
Archive:  extracted.zip
  inflating: imperial_proclamation.txt
```

---

## 4. Retrieving the Flag

Examining the extracted text file:

```bash
$ cat imperial_proclamation.txt
IMPERIAL WAR PROCLAMATION (KITET AWAJ)
Issued by His Imperial Majesty Atse Menelik II, King of Kings of Ethiopia:
Courier Verification ID: 6a578989a48f1886da3fbc0b

An enemy has come from across the sea to subvert our country and destroy our faith.
He has begun to encroach on our borders. Now, rise up and defend your heritage!

Royal Order Clearance Flag:
AdwaCTF{the-emperor-s_81ef97ff309c5da7}
```

---

## Flag

```text
AdwaCTF{the-emperor-s_81ef97ff309c5da7}
```
