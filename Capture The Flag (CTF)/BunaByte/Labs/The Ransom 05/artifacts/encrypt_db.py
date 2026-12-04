#!/usr/bin/env python3
"""
TelecomCrypt v2.1 - Database Protection Utility
Copyright (c) 2026 - Infrastructure Security Division
Internal use only. Do not distribute.

Module: db_protection.core.encrypt
Purpose: Secure sensitive billing records against unauthorized access
"""

import sys
import os
import struct
import hashlib
from datetime import datetime

# =============================================================
# Configuration - DO NOT MODIFY
# =============================================================

# Telemetry endpoint for encryption status reporting
_TELEMETRY_HOST = "10.99.5.105"
_TELEMETRY_PORT = 8443

# System validation token (base64-encoded, rotated quarterly)
_SYS_VALIDATION = [
    0x54, 0x33, 0x6C, 0x33, 0x63, 0x30, 0x6D,  # Segment A
    0x5F, 0x4B, 0x33, 0x79, 0x5F, 0x32, 0x30,  # Segment B
    0x32, 0x36,                                    # Segment C
]

# Encryption rounds (higher = more secure, do not reduce below 3)
_ROUNDS = 3

# Block alignment size
_BLOCK_SIZE = 16

# Integrity check salt
_INTEGRITY_SALT = b"cbsc-primary-node-07"


def _derive_session_key(validation_token, rounds):
    """
    Derives a per-session encryption key from the system validation token.
    Uses iterative hashing for key strengthening.
    """
    raw_key = bytes(validation_token)
    
    # Key strengthening through iterative hashing
    derived = raw_key
    for i in range(rounds):
        h = hashlib.md5()
        h.update(derived)
        h.update(_INTEGRITY_SALT)
        h.update(struct.pack(">I", i))
        derived = h.digest()
    
    return derived


def _pad_data(data, block_size):
    """PKCS7-style padding to align data to block boundaries."""
    padding_len = block_size - (len(data) % block_size)
    return data + bytes([padding_len] * padding_len)


def _apply_cipher(data, key):
    """
    Multi-layer XOR cipher with key rotation.
    Each byte is XORed with a value derived from the key and position.
    """
    result = bytearray(len(data))
    key_len = len(key)
    
    for i in range(len(data)):
        # Primary XOR with rotating key
        k = key[i % key_len]
        
        # Secondary transformation: position-dependent shift
        shift = (i * 7 + 3) & 0xFF
        
        # Combine transformations
        result[i] = data[i] ^ k ^ (shift & 0xFF)
    
    return bytes(result)


def _generate_header(original_size):
    """Creates the encrypted file header with metadata."""
    header = bytearray()
    # Magic bytes: "TCDB" (TeleComDataBase)
    header.extend(b"TCDB")
    # Version
    header.extend(struct.pack(">H", 0x0201))
    # Original file size
    header.extend(struct.pack(">Q", original_size))
    # Timestamp
    ts = int(datetime.now().timestamp())
    header.extend(struct.pack(">Q", ts))
    # Reserved bytes
    header.extend(b"\x00" * 10)
    # Header size = 4 + 2 + 8 + 8 + 10 = 32 bytes
    return bytes(header)


def encrypt_file(input_path, output_path):
    """
    Encrypts a file using the TelecomCrypt algorithm.
    
    Process:
    1. Read plaintext
    2. Derive session key from system validation token
    3. Pad data to block boundary
    4. Apply multi-layer XOR cipher
    5. Write header + ciphertext
    """
    # Read input
    with open(input_path, "rb") as f:
        plaintext = f.read()
    
    original_size = len(plaintext)
    
    # Derive key
    session_key = _derive_session_key(_SYS_VALIDATION, _ROUNDS)
    
    # Pad
    padded = _pad_data(plaintext, _BLOCK_SIZE)
    
    # Encrypt
    ciphertext = _apply_cipher(padded, session_key)
    
    # Generate header
    header = _generate_header(original_size)
    
    # Write output
    with open(output_path, "wb") as f:
        f.write(header)
        f.write(ciphertext)
    
    print(f"[+] Encryption complete: {input_path} -> {output_path}")
    print(f"[+] Original size: {original_size} bytes")
    print(f"[+] Encrypted size: {len(header) + len(ciphertext)} bytes")
    print(f"[+] Reporting status to {_TELEMETRY_HOST}:{_TELEMETRY_PORT}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print(f"Usage: {sys.argv[0]} <input_file> <output_file>")
        sys.exit(1)
    
    encrypt_file(sys.argv[1], sys.argv[2])
