# AdwaCTF - ፊደል telegram

* **Category:** Crypto
* **Difficulty:** Easy
* **Points:** 300
* **Date:** Oct 7, 2026
* **First Blood:** ayalkibetabriham94
* **Challenge File:** [`message.txt`](file:///home/psycho/ctf/adwactf/ፊደል%20telegram/message.txt)

---

## Challenge Description

> February 1896. A runner from Ras Alula reaches the Imperial Post at Adwa with a telegram written entirely in fidel, but nobody at the post knows the key.
>
> Every telegram of the Imperial Post starts with the word TELEGRAM.
>
> Flag format: `AdwaCTF{...}`

---

## Cryptanalysis & Solution Walkthrough

### 1. Structural Observation
The ciphertext in `message.txt` consists of 225 Ethiopic script (Fidel) characters. 
In the Ethiopic writing system (Abugida), each character belongs to a consonant family (the base consonant / row) and one of 7 vowel orders (the column).

Inspecting the first 8 characters:
`ጃ ዛ ጤ ዝ ሬ ቫ ዣ ዌ`

Using the known plaintext header **`TELEGRAM`**:
* Letter 1 (`E`) maps to `ዛ` (Base consonant: **ዘ**, 4th order)
* Letter 3 (`E`) maps to `ዝ` (Base consonant: **ዘ**, 6th order)

Notice that both `E`s share the exact same base consonant family (**ዘ**), while the vowel orders vary. This reveals the core mechanism:
* **The base consonant rows** represent a monoalphabetic substitution of English characters.
* **The vowel orders** are modulated to obscure direct character matches, but the underlying consonant roots preserve letter frequency!

### 2. Frequency Analysis & Base Mapping
Analyzing the frequency of consonant bases across the text:
* Most frequent base: **ሸ** (Count: 31) &rarr; `Space`
* Second most frequent base: **ዘ** (Count: 25) &rarr; `E`

From the known prefix `TELEGRAM FROM RAS ALULA`:
* `T` &rarr; ጀ
* `E` &rarr; ዘ
* `L` &rarr; ጠ
* `G` &rarr; ረ
* `R` &rarr; ቨ
* `A` &rarr; ዠ
* `M` &rarr; ወ
* `F` &rarr; ኀ
* `O` &rarr; መ
* `S` &rarr; ሐ
* `U` &rarr; ከ
* `D` &rarr; ጰ
* `W` &rarr; ለ
* `_` (Underscore) &rarr; ጸ
* `{` &rarr; የ
* `}` &rarr; ሾ

### 3. Decoded Plaintext

```text
TELEGRAM FROM RAS ALULA AT ADWA TO EMPEROR MENELIK II. 
THE ITALIAN COLUMNS UNDER BARATIERI MARCH BEFORE DAWN. 
OUR SCOUTS HAVE SEEN THEM AT THE PASS. 
KEEP THIS WORD SAFE: 
AdwaCTF{fidel_rows_and_orders_cant_hide_from_frequency}
```

---

## Flag

```text
AdwaCTF{fidel_rows_and_orders_cant_hide_from_frequency}
```
*(or uppercase inside brackets if the platform accepts exact case: `AdwaCTF{FIDEL_ROWS_AND_ORDERS_CANT_HIDE_FROM_FREQUENCY}`)*
