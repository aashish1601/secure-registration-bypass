# Grozoom Security Challenge Solution

**Author:** Aashish Mhatre

## Quick Start

```bash
pip install pycryptodome requests
python solve.py
```

## What This Does

This script automates the registration process on a protected portal at `http://51.195.24.179:8000/`. The portal uses multiple anti-bot layers that needed to be reverse-engineered and replicated in Python.

## Security Layers Bypassed

1. **Session Cookies** - The server tracks state via cookies. Used `requests.Session()` to persist them.

2. **Math Challenge** - Server sends base64-encoded numbers. Formula: `(a * b + c) % 1000`

3. **Sequence Challenge** - Sum of last two decoded sequence values.

4. **Hash Chain** - Iterative SHA256 hashing.

5. **Device Fingerprinting** - Canvas and WebGL fingerprints required.

6. **AES Encryption** - Payload encrypted with AES-128-CBC. Keys extracted from obfuscated JS:
   - Key: `CandidateTestKey`
   - IV: `CandidateTest_IV`

7. **Credential Proof** - MD5 hash of `email_hash:password_hash:secret`. The tricky part was realizing the secret needs to be hex-encoded (CryptoJS quirk).

8. **Geo Validation** - Timezone must match the detected region.

## How I Solved It

1. Fetched the main page and found `script.js`
2. Deobfuscated the JS to understand the flow
3. Extracted crypto keys by running the JS in Node.js with mocks
4. Figured out each challenge formula through trial and error
5. The hardest part was the credential proof - spent a while before realizing CryptoJS encodes the secret as hex when you call `.toString()`

## Requirements

- Python 3.8+
- pycryptodome
- requests
