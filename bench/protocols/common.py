# AI-BEGIN A-013
"""Shared primitives: X25519, ML-KEM-768 (liboqs), HKDF-SHA256, HMAC, framing."""
from __future__ import annotations

import hashlib
import hmac
import struct

import oqs
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric.x25519 import X25519PrivateKey, X25519PublicKey
from cryptography.hazmat.primitives.kdf.hkdf import HKDF

KEM_ALG = "ML-KEM-768"


class HandshakeAbort(Exception):
    """A party refused to finish the handshake (for example a bad key-confirmation tag)."""


# -- classical part --------------------------------------------------------
def x25519_keypair() -> tuple[X25519PrivateKey, bytes]:
    sk = X25519PrivateKey.generate()
    pk = sk.public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw)
    return sk, pk


def x25519_shared(sk: X25519PrivateKey, peer_pk: bytes) -> bytes:
    return sk.exchange(X25519PublicKey.from_public_bytes(peer_pk))


# -- post-quantum part -----------------------------------------------------
class MLKEMKeyPair:
    """Holds an ML-KEM-768 secret key inside liboqs; only the public key leaves."""

    def __init__(self) -> None:
        self._kem = oqs.KeyEncapsulation(KEM_ALG)
        self.pk = self._kem.generate_keypair()

    def decaps(self, ct: bytes) -> bytes:
        # ML-KEM uses implicit rejection: a tampered ciphertext gives a
        # random-looking secret instead of an error.
        return self._kem.decap_secret(ct)

    def free(self) -> None:
        self._kem.free()


def mlkem_encaps(pk: bytes) -> tuple[bytes, bytes]:
    with oqs.KeyEncapsulation(KEM_ALG) as kem:
        ct, ss = kem.encap_secret(pk)
    return ct, ss


# -- symmetric part --------------------------------------------------------
def hkdf(ikm: bytes, info: bytes, length: int = 32) -> bytes:
    return HKDF(algorithm=hashes.SHA256(), length=length, salt=None, info=info).derive(ikm)


def th(*parts: bytes) -> bytes:
    """Transcript hash: SHA-256 over length-prefixed parts, so fields cannot run together."""
    h = hashlib.sha256()
    for p in parts:
        h.update(struct.pack(">I", len(p)))
        h.update(p)
    return h.digest()


def mac(key: bytes, data: bytes) -> bytes:
    return hmac.new(key, data, hashlib.sha256).digest()


def mac_ok(key: bytes, data: bytes, tag: bytes) -> bool:
    return hmac.compare_digest(mac(key, data), tag)


def xor(a: bytes, b: bytes) -> bytes:
    if len(a) != len(b):
        raise ValueError("xor needs equal lengths")
    return bytes(x ^ y for x, y in zip(a, b))


# -- wire format -----------------------------------------------------------
def pack(*fields: bytes) -> bytes:
    """Each field as a 2-byte big-endian length followed by the bytes."""
    return b"".join(struct.pack(">H", len(f)) + f for f in fields)


def unpack(data: bytes) -> list[bytes]:
    out, i = [], 0
    while i < len(data):
        # AI-BEGIN A-018
        if i + 2 > len(data) or i + 2 + int.from_bytes(data[i:i + 2], "big") > len(data):
            raise ValueError("truncated field")     # was struct.error, or a silently short field
        # AI-END A-018
        (n,) = struct.unpack_from(">H", data, i)
        out.append(data[i + 2:i + 2 + n])
        i += 2 + n
    if i != len(data):
        raise ValueError("trailing bytes")
    return out
# AI-END A-013
