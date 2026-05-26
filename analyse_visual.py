import sys
import numpy as np
from scipy import stats
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

fname = sys.argv[1] if len(sys.argv) > 1 else "m_samples_big.bin"
data = np.fromfile(fname, dtype=np.uint8)
n = len(data)
print(f"Loaded {n:,} bytes ({n//32:,} draws of 32) from {fname}\n")

counts = np.bincount(data, minlength=256); expected = n/256
chi2 = ((counts-expected)**2/expected).sum(); p = stats.chi2.sf(chi2, df=255)
print(f"[1] Byte uniformity chi2={chi2:.1f} p={p:.4f} -> {'OK' if p>0.01 else 'SUSPICIOUS'}")
mean = data.mean(dtype=np.float64); std = data.std(dtype=np.float64)
print(f"[2] Mean={mean:.4f} (exp 127.5)   Std={std:.4f} (exp 73.90)")
ones = int(np.unpackbits(data).sum()); tb = n*8
zbit = (ones - tb/2)/(np.sqrt(tb)/2)
print(f"[3] Bit fraction 1s={ones/tb:.6f}   monobit z={zbit:.3f} -> {'OK' if abs(zbit)<3 else 'SUSPICIOUS'}")

sum_prod = 0; chunk = 10_000_000
for s in range(0, n-1, chunk):
    a = data[s:s+chunk].astype(np.int64); b = data[s+1:s+1+chunk].astype(np.int64)
    L = min(len(a), len(b)); sum_prod += int((a[:L]*b[:L]).sum())
ac1 = (sum_prod/(n-1) - mean*mean) / (std*std)
print(f"[4] Lag-1 autocorrelation={ac1:.6f} (exp ~0)")

draws = data.reshape(-1, 32)
uniq = len(np.unique(draws, axis=0))
print(f"[5] Unique 32-byte draws {uniq:,}/{len(draws):,} -> {'OK' if uniq==len(draws) else 'COLLISION'}")
pos_means = draws.mean(axis=0, dtype=np.float64)
print(f"[6] Per-position means range [{pos_means.min():.2f}, {pos_means.max():.2f}] (hug 127.5)")
probs = counts/n; ent = -np.sum(probs[probs>0]*np.log2(probs[probs>0]))
print(f"[7] Byte entropy = {ent:.5f} bits/byte (max 8.0)")

fig, ax = plt.subplots(2, 2, figsize=(13, 9))
ax[0,0].bar(range(256), counts, width=1.0, color="#3b6")
ax[0,0].axhline(expected, color="red", ls="--", label=f"expected={expected:,.0f}")
ax[0,0].set_title("(a) Byte-value distribution (0-255)"); ax[0,0].set_xlim(0,255)
ax[0,0].set_xlabel("byte value"); ax[0,0].set_ylabel("count"); ax[0,0].legend()
sd = np.sqrt(expected*(1-1/256)); dev = (counts-expected)/sd
ax[0,1].bar(range(256), dev, width=1.0, color="#48a"); ax[0,1].axhline(0, color="k", lw=0.8)
for k in (-3,3): ax[0,1].axhline(k, color="red", lw=0.8, ls=":")
ax[0,1].set_title("(b) Per-value deviation (z-scores, ±3)"); ax[0,1].set_xlim(0,255)
ax[0,1].set_xlabel("byte value"); ax[0,1].set_ylabel("z")
ax[1,0].plot(range(32), pos_means, marker="o", ms=3, color="#a63")
ax[1,0].axhline(127.5, color="red", ls="--", label="127.5")
ax[1,0].set_title("(c) Mean of each of the 32 byte positions")
ax[1,0].set_xlabel("position"); ax[1,0].set_ylabel("mean"); ax[1,0].legend()
sample = data[:2_000_000]
H,_,_ = np.histogram2d(sample[:-1], sample[1:], bins=64, range=[[0,256],[0,256]])
im = ax[1,1].imshow(H, origin="lower", aspect="auto", cmap="viridis")
ax[1,1].set_title("(d) Adjacent-byte pairs — should be uniform noise")
ax[1,1].set_xlabel("byte[i]"); ax[1,1].set_ylabel("byte[i+1]")
fig.colorbar(im, ax=ax[1,1], shrink=0.8)
plt.tight_layout(); plt.savefig("distribution.png", dpi=110)
print("\nSaved distribution.png")
