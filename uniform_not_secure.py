import os, hashlib
import numpy as np
from scipy import stats
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

N_DRAWS = 10_000_000
NBYTES  = N_DRAWS * 32

print("generating stream A (real /dev/urandom)...")
A = np.frombuffer(os.urandom(NBYTES), dtype=np.uint8)

SEED = b"DEMO-SEED-32-BYTES-PUBLIC!!!!!!!"   # printed on purpose: no concealment
print("generating stream B (deterministic counter-hash, seed is PUBLIC)...")

def keystream(seed, nbytes):
    out = bytearray(); ctr = 0
    while len(out) < nbytes:
        out += hashlib.sha256(seed + ctr.to_bytes(8, "little")).digest(); ctr += 1
    return bytes(out[:nbytes])

B = np.frombuffer(keystream(SEED, NBYTES), dtype=np.uint8)

def battery(data, label):
    n = len(data); counts = np.bincount(data, minlength=256); exp = n/256
    chi2 = ((counts-exp)**2/exp).sum(); p = stats.chi2.sf(chi2, df=255)
    mean = data.mean(dtype=np.float64); std = data.std(dtype=np.float64)
    ones = int(np.unpackbits(data).sum()); tb = n*8
    z = (ones - tb/2)/(np.sqrt(tb)/2)
    print(f"\n[{label}]")
    print(f"  chi2={chi2:.1f} p={p:.4f} -> {'OK' if p>0.01 else 'SUSPICIOUS'}")
    print(f"  mean={mean:.4f}  std={std:.4f}  monobit z={z:.3f}")
    return counts, exp

cA, expA = battery(A, "Stream A: real CSPRNG")
cB, expB = battery(B, "Stream B: deterministic (seed-predictable)")

print("\n=== Predictor (holds only SEED, not the output) ===")
predicted = np.frombuffer(keystream(SEED, 64), dtype=np.uint8)
match = np.array_equal(predicted, B[:64])
print(f"  predicted first 64 bytes == actual : {match}")
print(f"  -> Stream B passed every uniformity test AND is 100% predictable.")

fig, ax = plt.subplots(2, 2, figsize=(13, 9))
sdA = np.sqrt(expA*(1-1/256)); sdB = np.sqrt(expB*(1-1/256))
ax[0,0].bar(range(256), cA, width=1.0, color="#3b6"); ax[0,0].axhline(expA, color="red", ls="--")
ax[0,0].set_title("(a) Stream A real CSPRNG"); ax[0,0].set_xlim(0,255); ax[0,0].set_ylabel("count")
ax[0,1].bar(range(256), cB, width=1.0, color="#3b6"); ax[0,1].axhline(expB, color="red", ls="--")
ax[0,1].set_title("(b) Stream B predictable"); ax[0,1].set_xlim(0,255)
ax[1,0].bar(range(256), (cA-expA)/sdA, width=1.0, color="#48a")
for k in (-3,3): ax[1,0].axhline(k, color="red", ls=":")
ax[1,0].set_title("(c) Stream A z-scores"); ax[1,0].set_xlim(0,255); ax[1,0].set_ylabel("z")
ax[1,1].bar(range(256), (cB-expB)/sdB, width=1.0, color="#48a")
for k in (-3,3): ax[1,1].axhline(k, color="red", ls=":")
ax[1,1].set_title("(d) Stream B z-scores — identical-looking, yet predictable"); ax[1,1].set_xlim(0,255)
plt.tight_layout(); plt.savefig("uniform_not_secure.png", dpi=110)
print("\nSaved uniform_not_secure.png — panels A and B are visually indistinguishable.")
