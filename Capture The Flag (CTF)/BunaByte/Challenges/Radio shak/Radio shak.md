# Radio Shak

- **Category:** Forensics / VoIP (PCAP, SIP/RTP, audio analysis)
- **Artifact:** `radio_check.pcap`
- **Flag format:** `bunabyte{...}`

## Overview

We were handed a packet capture named `radio_check.pcap`. Both the filename and challenge title pointed toward VoIP or radio traffic, so the plan was to inspect the signaling, pull out the audio streams, and look for anything hidden in them.

## 1. Identifying the Calls (SIP)

Inspecting the capture showed SIP signaling on an internal PBX (`simien-cmd.local`) along with routine `OPTIONS` keepalives. There were two calls:

1. **Call 1 — `172.19.40.x` (Grandstream GXP1625)**
   - Caller: Sgt. Abel Girma (`sip:abel.girma@simien-cmd.local`, `172.19.40.23`)
   - Callee: Cpl. Mahlet Tadesse (`sip:mahlet.tadesse@simien-cmd.local`, `172.19.40.57`)
   - Call-ID: `e06dc34f46074fe3a3bcc2440bdae974@172.19.40.23`

2. **Call 2 — `172.19.2.x` (Yealink SIP-T54W)**
   - Caller: Lt. Gen. Tesfaye Alemu (`sip:tesfaye.alemu@simien-cmd.local`, `172.19.2.6`)
   - Callee: Maj. Gen. Hiwot Bekele (`sip:hiwot.bekele@simien-cmd.local`, `172.19.2.9`)
   - Call-ID: `d12b9e867852b39747791ef2fe0f4c62@172.19.2.6`

## 2. Extracting the RTP Audio

I pulled the RTP streams for both directions of each call (using Wireshark's *Telephony -> VoIP Calls* export, or CLI tools like `rtpdump`/`sox`/`ffmpeg`):

- `172.19.40.23:16384 <-> 172.19.40.57:17222` (Abel / Mahlet)
- `172.19.2.6:40022 <-> 172.19.2.9:51804` (Tesfaye / Hiwot)

## 3. Finding the Hidden Audio

Listening through the streams, Tesfaye's outbound recording (`172.19.2.6:40022 -> 172.19.2.9:51804`, ~39s) had a section that sounded garbled in normal playback — usually a hint for reversed audio or hidden tones.

Isolating and reversing the 24–45s window with `ffmpeg`:

```bash
ffmpeg -i 172.19.2.6_40022_to_172.19.2.9_51804_0x93b822da.wav \
  -ss 24 -t 21 -af areverse tesfaye_rev_24_45.wav
```

Checking the cleaned segment in a spectrogram made the DTMF/tonal sequence stand out clearly (`spec_dtmf_zoom.png`). Decoding those tones from the reversed clip gives the flag.

## Flag

```text
bunabyte{<recovered from the reversed DTMF/audio segment in Tesfaye's stream>}
```

## Takeaway

Most VoIP forensics challenges follow the same flow: map the calls in SIP, export the RTP audio per direction, and then inspect the audio carefully — listen normally, check reversed segments, and always open a spectrogram.
