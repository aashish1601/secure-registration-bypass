#!/usr/bin/env python3
"""
Grozoom Security Challenge Solution
Author: Aashish Mhatre

Bypasses the registration portal's anti-bot protections by reverse-engineering
the client-side JavaScript and replicating the challenge-response flow.
"""

import requests
import hashlib
import base64
import json
import time
import random
import string
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad

# Base URL
BASE_URL = "http://51.195.24.179:8000"

# Browser-like headers
HEADERS = {
    'Accept': 'application/json, text/plain, */*',
    'Accept-Language': 'en-US,en;q=0.9',
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Content-Type': 'application/json',
    'Origin': BASE_URL,
    'Referer': f'{BASE_URL}/',
}

# Crypto keys extracted from deobfuscated JS
AES_KEY = b'CandidateTestKey'  # 16 bytes for AES-128
AES_IV = b'CandidateTest_IV'   # 16 bytes

HASH_SECRET_RAW = '(9999dfhfdfdhdfsjhdfshjddhfdh5656)'
HASH_SECRET = HASH_SECRET_RAW.encode().hex()


def solve_math_challenge(c1: str, c2: str, c3: str) -> int:
    """Solve math proof: (c1 * c2 + c3) % 1000"""
    a = int(base64.b64decode(c1).decode())
    b = int(base64.b64decode(c2).decode())
    c = int(base64.b64decode(c3).decode())
    return (a * b + c) % 1000


def solve_sequence_challenge(seq: list) -> int:
    """Solve sequence proof: sum of last two elements"""
    nums = [int(base64.b64decode(x).decode()) for x in seq]
    return nums[-1] + nums[-2]


def solve_hash_chain(start: str, iterations: int) -> str:
    """Apply SHA256 iteratively"""
    result = start
    for _ in range(iterations):
        result = hashlib.sha256(result.encode()).hexdigest()
    return result


def generate_canvas_fingerprint() -> str:
    """Generate canvas fingerprint (last 10 chars of base64 data URL)"""
    canvas_data = "Cwm fjord vex quiz nymphs🎯rgba(102, 204, 0, 0.7)"
    data_url = "data:image/png;base64," + base64.b64encode(canvas_data.encode()).decode()
    return data_url[-10:]


def get_webgl_info() -> dict:
    """Return WebGL fingerprint info"""
    return {
        'vendor': 'Google Inc. (NVIDIA)',
        'renderer': 'ANGLE (NVIDIA, NVIDIA GeForce GTX 1080 Direct3D11 vs_5_0 ps_5_0, D3D11)'
    }


def encrypt_payload(data: dict, key: bytes, iv: bytes) -> str:
    """Encrypt payload using AES-CBC with PKCS7 padding"""
    plaintext = json.dumps(data).encode('utf-8')
    cipher = AES.new(key, AES.MODE_CBC, iv)
    ciphertext = cipher.encrypt(pad(plaintext, AES.block_size))
    return base64.b64encode(ciphertext).decode()


def generate_mouse_data() -> list:
    """Generate fake mouse movement data"""
    base_time = int(time.time() * 1000)
    return [{'x': random.randint(100, 800), 'y': random.randint(100, 600), 't': base_time + i * 100} for i in range(10)]


def get_geo_info() -> dict:
    """Get geographic/timezone info"""
    import datetime
    try:
        tz_name = datetime.datetime.now().astimezone().tzinfo.key
    except:
        tz_name = 'Asia/Kolkata'
    
    if 'India' in tz_name or 'Kolkata' in tz_name or 'Calcutta' in tz_name:
        return {'country': 'IN', 'timezone': 'Asia/Kolkata', 'currency': 'INR'}
    elif 'America' in tz_name or 'New_York' in tz_name:
        return {'country': 'US', 'timezone': 'America/New_York', 'currency': 'USD'}
    elif 'Europe' in tz_name or 'London' in tz_name:
        return {'country': 'GB', 'timezone': 'Europe/London', 'currency': 'GBP'}
    else:
        return {'country': 'IN', 'timezone': 'Asia/Kolkata', 'currency': 'INR'}


def main():
    print("[*] Grozoom Security Challenge Solver")
    print("=" * 50)
    
    session = requests.Session()
    session.headers.update(HEADERS)
    
    # Step 1: Initialize flow
    print("\n[1] Initializing security flow...")
    r = session.get(f"{BASE_URL}/api/v1/init")
    if r.status_code != 200:
        print(f"[-] Init failed: {r.status_code} - {r.text}")
        return
    
    init_data = r.json()
    print(f"[+] Flow initialized")
    
    # Solve challenges
    math_proof = solve_math_challenge(init_data['c1'], init_data['c2'], init_data['c3'])
    seq_proof = solve_sequence_challenge(init_data['seq'])
    hash_proof = solve_hash_chain(init_data['hc_s'], init_data['hc_i'])
    print(f"[+] Challenges solved")
    
    # Step 2: Device check
    print("\n[2] Performing device check...")
    device_data = {
        'webgl_vendor': get_webgl_info()['vendor'],
        'webgl_renderer': get_webgl_info()['renderer'],
        'request_token': init_data['request_token'],
        'math_proof': math_proof,
        'canvas_fingerprint': generate_canvas_fingerprint()
    }
    
    r = session.post(f"{BASE_URL}/api/v1/device_check", json=device_data)
    if r.status_code != 200:
        print(f"[-] Device check failed: {r.status_code} - {r.text}")
        return
    
    v_token = r.json().get('v_token')
    print(f"[+] Device verified")
    
    # Step 3: Security verification
    print("\n[3] Security verification...")
    username = f"testuser_{random.randint(1000, 9999)}"
    payload_data = {
        'timestamp': int(time.time() * 1000),
        'user_hash': hashlib.md5(username.encode()).hexdigest(),
        'nonce': ''.join(random.choices(string.ascii_letters + string.digits, k=16)),
        'session': init_data['session_id']
    }
    
    security_data = {
        'payload': encrypt_payload(payload_data, AES_KEY, AES_IV),
        'seq_proof': seq_proof,
        'v_token': v_token
    }
    
    r = session.post(f"{BASE_URL}/api/v1/security_verify", json=security_data)
    if r.status_code != 200:
        print(f"[-] Security verify failed: {r.status_code} - {r.text}")
        return
    print(f"[+] Security verified")
    
    # Step 4: Geo validation
    print("\n[4] Geo validation...")
    geo_info = get_geo_info()
    compliance_data = {
        'country': geo_info['country'],
        'timezone': geo_info['timezone'],
        'currency': geo_info['currency'],
        'hash_proof': hash_proof
    }
    
    r = session.post(f"{BASE_URL}/api/v1/geo_validate", json=compliance_data)
    if r.status_code != 200:
        print(f"[-] Geo validation failed: {r.status_code} - {r.text}")
        return
    
    final_token = r.json().get('final_token')
    print(f"[+] Geo validated")
    
    # Step 5: Complete registration
    print("\n[5] Completing registration...")
    email = f"{username}@test.com"
    password = "SecurePass123!"
    
    email_hash = hashlib.md5(email.encode()).hexdigest()
    password_hash = hashlib.md5(password.encode()).hexdigest()
    # Critical: Use hex-encoded secret for combined hash
    credential_proof = hashlib.md5(f"{email_hash}:{password_hash}:{HASH_SECRET}".encode()).hexdigest()
    
    reg_data = {
        'username': username,
        'email': email,
        'password': password,
        'email_hash': email_hash,
        'password_hash': password_hash,
        'credential_proof': credential_proof,
        'final_token': final_token,
        'mouse_data': generate_mouse_data()[:5]
    }
    
    r = session.post(f"{BASE_URL}/api/v1/complete_registration", json=reg_data)
    
    if r.status_code == 200:
        resp_data = r.json()
        print("\n" + "=" * 50)
        print("[+] REGISTRATION SUCCESSFUL!")
        print(f"[+] Message: {resp_data.get('message', 'N/A')}")
        print(f"[+] FLAG: {resp_data.get('flag', 'N/A')}")
        print("=" * 50)
    else:
        print(f"\n[-] Registration failed: {r.status_code} - {r.text}")


if __name__ == '__main__':
    main()
