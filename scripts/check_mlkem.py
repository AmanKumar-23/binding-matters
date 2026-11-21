# AI-BEGIN A-016
# Step 14 done-when check: ML-KEM-768 round trip with liboqs-python.
# Run from the repo root:  .venv/bin/python scripts/check_mlkem.py
import oqs

print("liboqs", oqs.oqs_version(), "| liboqs-python", oqs.oqs_python_version())
assert "ML-KEM-768" in oqs.get_enabled_kem_mechanisms(), "ML-KEM-768 is not enabled in this liboqs build"

with oqs.KeyEncapsulation("ML-KEM-768") as bob, oqs.KeyEncapsulation("ML-KEM-768") as alice:
    pk = bob.generate_keypair()            # Bob makes a key pair
    ct, ss_alice = alice.encap_secret(pk)  # Alice encapsulates to Bob's public key
    ss_bob = bob.decap_secret(ct)          # Bob decapsulates
    bad = bytes([ct[0] ^ 1]) + ct[1:]      # flip one bit of the ciphertext
    ss_bad = bob.decap_secret(bad)         # implicit rejection: no error, a different secret

print(f"sizes: public key {len(pk)} B, ciphertext {len(ct)} B, secret {len(ss_alice)} B")
print("both sides got the same secret:", ss_alice == ss_bob)
print("tampered ciphertext gives a different secret:", ss_bad != ss_bob)
assert (len(pk), len(ct), len(ss_alice)) == (1184, 1088, 32)
assert ss_alice == ss_bob and ss_bad != ss_bob
print("OK")
# AI-END A-016
