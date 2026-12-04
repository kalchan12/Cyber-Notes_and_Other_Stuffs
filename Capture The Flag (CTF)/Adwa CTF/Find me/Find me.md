# AdwaCTF - Find Me?

* **Category:** Forensics / OSINT
* **Difficulty:** Easy
* **Points:** 400
* **Date:** Jul 15, 2026
* **First Blood:** gugut
* **Target Repository:** [https://github.com/ruspaaa/maria-telal](https://github.com/ruspaaa/maria-telal)

---

## Challenge Description

> An apt hacker Maria Telal has made an announcement for her big malware development phase.
>
> She was saying she is going to make undetectable malware which is already on stage 2 of her dev plan. Can you spot her plan and know what she is upto?
>
> **Tags:** `OSINT`, `Forensics`

---

## Walkthrough & Investigation Methodology

### 1. Extracting Key Intel
From the challenge description:
* **Persona / Target:** `Maria Telal`
* **Objective:** Discover her development plan for *"undetectable malware"* which is at *"stage 2"*.
* **Date indicator:** July 15, 2026.

### 2. Overcoming Search Engine Autocorrect
Initial web searches for `"Maria Telal"` across standard commercial search engines were heavily drowned out by automatic corrections and high-ranking historical entities (e.g. *Maria Theresa Thaler* currency, *María Telón*, or *Maria Talal*). Direct GitHub username searches also yielded no user account named `Maria Telal`.

### 3. Exact-String Search
By issuing a raw POST query against DuckDuckGo's HTML endpoint to force exact literal matching without algorithmic "did-you-mean" filtering:
```python
import urllib.request, urllib.parse

url = 'https://html.duckduckgo.com/html/'
data = urllib.parse.urlencode({'q': 'Maria Telal'}).encode('utf-8')
req = urllib.request.Request(url, data=data, headers={'User-Agent': 'Mozilla/5.0'})
resp = urllib.request.urlopen(req).read().decode('utf-8')
```

The search returned an indexed GitHub repository:
```text
"Maria Telal. Contribute to ruspaaa/maria-telal development by creating an account on GitHub."
```

### 4. Verification & Git Inspection
Inspecting the GitHub repository metadata via the GitHub API confirmed:
* **Repository:** `https://github.com/ruspaaa/maria-telal`
* **Owner:** `ruspaaa`
* **Last updated / pushed:** July 13–15, 2026 (matching the challenge timestamp)

Cloning the repository and reviewing `top-secret-project.txt`:
```text
To do list:
- Make undetectable malware
- get ready for stage 2
- step ahead...
- AdwaCTF{w4s_m4k1ng_m4lw4r3_f0r_r34l}
```

The commit log (`git log -p`) also verified that the author originally used a placeholder flag format before committing the final AdwaCTF flag.

---

## Flag

```text
AdwaCTF{w4s_m4k1ng_m4lw4r3_f0r_r34l}
```
