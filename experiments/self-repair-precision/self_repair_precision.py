"""
Toy study: astrocyte-style self-repair with a column-wise gain, and how many
bits that gain needs.

Inspired by Jiang et al., "A Bio-inspired Asymmetric Double-Gate Ferroelectric
FET for Emulating Astrocyte and Dendrite Dynamics in Neuromorphic Systems"
(arXiv:2504.14466, 2025). In that paper, a back-gate voltage scales every
synapse in a column by a factor k = sum(weights before fault) / sum(weights
after fault), so healthy synapses compensate for stuck-at-zero faults.

This script is NOT a reproduction of the paper (which uses a 784x400 spiking
network trained with STDP on MNIST). It is a small, transparent software
experiment that asks one extra question the paper does not:
    If the repair gain k is stored and applied by digital hardware
    (for example an FPGA), how many bits of precision does k need?

Setup
- Data: scikit-learn 8x8 handwritten digits (1,797 images, 10 classes).
- Model: single-layer classifier with NON-NEGATIVE weights (like device
  conductances), one column per output class.
- Faults: a random fraction of weights is set to zero (stuck-at-zero).
- Repair: each column is multiplied by k_j = sum(w_prior_j) / sum(w_fault_j),
  optionally followed by a short retraining of the healthy weights.
- Precision: k is quantized to N bits over the range [1, K_MAX], with either
  evenly spaced (linear) levels or logarithmically spaced levels.
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.datasets import load_digits
from sklearn.model_selection import train_test_split

SEED = 0
FAULT_RATES = [0.0, 0.2, 0.4, 0.6, 0.7, 0.8, 0.9]
K_SCHEMES = [(None, "full"), (4, "lin"), (4, "log"), (3, "log"), (2, "log")]
K_MAX = 12.0                          # largest gain the hardware can apply
TRIALS = 10                           # random fault patterns per fault rate


def load():
    X, y = load_digits(return_X_y=True)
    X = X / 16.0                                       # pixel values in [0, 1]
    return train_test_split(X, y, test_size=0.3, random_state=SEED, stratify=y)


def train_nonneg(X, y, W=None, mask=None, k=None, epochs=300, lr=0.5):
    """Softmax regression with weights clipped to >= 0 (conductances).
    mask: 1 = healthy weight, 0 = stuck at zero (never updated).
    k:    per-column gain applied in the forward pass (self-repair)."""
    rng = np.random.default_rng(SEED)
    n, d = X.shape
    c = 10
    if W is None:
        W = rng.uniform(0, 0.01, size=(d, c))
    if mask is None:
        mask = np.ones_like(W)
    if k is None:
        k = np.ones(c)
    Y = np.eye(c)[y]
    for _ in range(epochs):
        logits = X @ (W * mask * k)
        logits -= logits.max(axis=1, keepdims=True)
        P = np.exp(logits)
        P /= P.sum(axis=1, keepdims=True)
        grad = X.T @ (P - Y) / n * k                   # chain rule through k
        W = np.clip(W - lr * grad * mask, 0, None)
    return W


def accuracy(X, y, W_eff):
    return float((np.argmax(X @ W_eff, axis=1) == y).mean())


def quantize_k(k, bits, mode):
    """Quantize the repair gain k to 2**bits levels in [1, K_MAX].
    lin: evenly spaced levels.  log: evenly spaced in log(k)."""
    if bits is None:
        return k
    levels = 2 ** bits
    k = np.clip(k, 1.0, K_MAX)
    if mode == "lin":
        step = (K_MAX - 1.0) / (levels - 1)
        return 1.0 + np.round((k - 1.0) / step) * step
    step = np.log(K_MAX) / (levels - 1)
    return np.exp(np.round(np.log(k) / step) * step)


def name(bits, mode):
    return "k_full" if bits is None else f"k_{mode}{bits}"


def main():
    Xtr, Xte, ytr, yte = load()
    W0 = train_nonneg(Xtr, ytr)
    base = accuracy(Xte, yte, W0)
    print(f"Baseline test accuracy (no faults): {base:.3f}")

    rows = []
    for p in FAULT_RATES:
        res = {"no_repair": [], "retrain_only": []}
        for b, mo in K_SCHEMES:
            res[name(b, mo)] = []
            res[name(b, mo) + "_rt"] = []
        for t in range(TRIALS):
            rng = np.random.default_rng(1000 + t)
            mask = (rng.random(W0.shape) >= p).astype(float)
            Wf = W0 * mask
            res["no_repair"].append(accuracy(Xte, yte, Wf))
            # Retraining healthy weights WITHOUT the gain
            Wr = train_nonneg(Xtr, ytr, W=Wf.copy(), mask=mask, epochs=60)
            res["retrain_only"].append(accuracy(Xte, yte, Wr * mask))
            # Paper-style gain: ratio of column sums before / after the fault
            k_full = W0.sum(axis=0) / np.maximum(Wf.sum(axis=0), 1e-9)
            for b, mo in K_SCHEMES:
                kq = quantize_k(k_full, b, mo)
                res[name(b, mo)].append(accuracy(Xte, yte, Wf * kq))
                Wk = train_nonneg(Xtr, ytr, W=Wf.copy(), mask=mask, k=kq, epochs=60)
                res[name(b, mo) + "_rt"].append(accuracy(Xte, yte, Wk * mask * kq))
        rows.append((p, {key: float(np.mean(v)) for key, v in res.items()}))

    keys = ["no_repair", "retrain_only"] + [name(b, mo) for b, mo in K_SCHEMES] + \
           [name(b, mo) + "_rt" for b, mo in K_SCHEMES]
    print("\nMean test accuracy over", TRIALS, "fault patterns")
    print("fault " + " ".join(f"{k:>12}" for k in keys))
    for p, r in rows:
        print(f"{p:5.0%} " + " ".join(f"{r[k]:12.3f}" for k in keys))

    with open("results.csv", "w") as f:
        f.write("fault_rate," + ",".join(keys) + "\n")
        for p, r in rows:
            f.write(f"{p}," + ",".join(f"{r[k]:.4f}" for k in keys) + "\n")

    ps = [p * 100 for p, _ in rows]
    fig, ax = plt.subplots(1, 2, figsize=(11, 4.2), sharey=True)
    ax[0].plot(ps, [r["no_repair"] for _, r in rows], "o-", color="#888", label="No repair")
    ax[0].plot(ps, [r["k_full"] for _, r in rows], "D-", color="#2e8b57", label="Gain k only (no retraining)")
    ax[0].plot(ps, [r["retrain_only"] for _, r in rows], "s-", color="#c0504d", label="Retrain, no gain")
    ax[0].plot(ps, [r["k_full_rt"] for _, r in rows], "^-", color="#1f4e9a", label="Retrain + gain k")
    ax[0].set_title("Self-repair strategies (full-precision k)")
    styles = {"k_full": ("#1f4e9a", "^-"), "k_lin4": ("#c0504d", "o--"),
              "k_log4": ("#2e8b57", "o-"), "k_log3": ("#d4a017", "o-"), "k_log2": ("#e07b39", "o-")}
    labels = {"k_full": "k full precision", "k_lin4": "k 4-bit, linear levels",
              "k_log4": "k 4-bit, log levels", "k_log3": "k 3-bit, log levels", "k_log2": "k 2-bit, log levels"}
    for key, (c, st) in styles.items():
        ax[1].plot(ps, [r[key] for _, r in rows], st, color=c, label=labels[key])
    ax[1].set_title("Precision of the gain k (no retraining)")
    for a in ax:
        a.set_xlabel("Stuck-at-zero faults (%)")
        a.grid(alpha=0.3)
        a.legend(fontsize=8)
    ax[0].set_ylabel("Test accuracy")
    fig.suptitle("Toy study inspired by DG-FeFET astrocyte self-repair (sklearn digits, non-negative weights)", fontsize=10)
    fig.tight_layout()
    fig.savefig("self_repair_precision.png", dpi=150)
    print("\nSaved results.csv and self_repair_precision.png")


if __name__ == "__main__":
    main()
