"""Checks the implementation against RFC 8032 test vectors and round-trips.
Run:  python test_ed25519.py"""
import os

import ed25519

# RFC 8032 section 7.1, tests 1 and 2
VECTORS = [
    ("9d61b19deffd5a60ba844af492ec2cc44449c5697b326919703bac031cae7f60",
     "d75a980182b10ab7d54bfed3c964073a0ee172f3daa62325af021a68f707511a",
     "",
     "e5564300c360ac729086e2cc806e828a84877f1eb8e5d974d873e065224901555fb8821590a33bacc61e39701cf9b46bd25bf5f0595bbe24655141438e7a100b"),
    ("4ccd089b28ff96da9db6c346ec114e0f5b8a319f35aba624da8cf6ed4fb8a6fb",
     "3d4017c3e843895a92b70aa74d1b7ebc9c982ccf2ec4968cc0cd55f12af4660c",
     "72",
     "92a009a9f0d4cab8720e820b5f642540a2b27b5416503f8fb3762223ebdb69da085ac1e43e15996e458f3613d0f11d8c387b2eaeb4302aeeb00d291612bb0c00"),
]

for seed, pub, msg, sig in VECTORS:
    seed, msg = bytes.fromhex(seed), bytes.fromhex(msg)
    assert ed25519.public_key(seed).hex() == pub
    assert ed25519.sign(seed, msg).hex() == sig
    assert ed25519.verify(bytes.fromhex(pub), msg, bytes.fromhex(sig))

for n in range(20):
    seed, msg = ed25519.new_seed(), os.urandom(n * 13)
    pub, sig = ed25519.public_key(seed), ed25519.sign(seed, msg)
    assert ed25519.verify(pub, msg, sig)
    assert not ed25519.verify(pub, msg + b"x", sig)                 # message changed
    bad = bytearray(sig); bad[n % 64] ^= 1
    assert not ed25519.verify(pub, msg, bytes(bad))                 # signature changed
    assert not ed25519.verify(ed25519.public_key(ed25519.new_seed()), msg, sig)   # wrong key

print("ed25519: RFC 8032 vectors and 20 random round-trips OK")
