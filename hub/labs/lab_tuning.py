"""What tuning gains and what it forgets, on a small network and handwritten digits. Measured, but a toy."""
import numpy as np
from sklearn.datasets import load_digits

HID, SEEDS, NEW = 96, 8, 120


def data(seed):
    d = load_digits()
    x, y = d.data / 16, d.target
    r = np.random.default_rng(seed)
    i = r.permutation(len(x))
    x, y = x[i], y[i]
    turned = np.rot90(x.reshape(-1, 8, 8), 1, (1, 2)).reshape(-1, 64)  # the new domain: the same digits, turned
    return r, (x[:1000], y[:1000]), (x[1000:], y[1000:]), (turned[:NEW], y[:NEW]), (turned[1000:], y[1000:])


def forward(w, x, lora=None):
    W1, b1, W2, b2 = w
    h_in = x @ W1 + b1
    if lora:
        h_in = h_in + x @ lora[0] @ lora[1]
    h = np.maximum(h_in, 0)
    out = h @ W2 + b2
    if lora:
        out = out + h @ lora[2] @ lora[3]
    return h, out


def train(w, x, y, steps, lr, r, mode="full", rank=0):
    w = [a.copy() for a in w]
    lora = [r.normal(0, .1, (64, rank)), np.zeros((rank, HID)), r.normal(0, .1, (HID, rank)), np.zeros((rank, 10))] if rank else None
    params = lora if rank else (w if mode == "full" else w[2:])
    m, v = [np.zeros_like(p) for p in params], [np.zeros_like(p) for p in params]
    for t in range(1, steps + 1):
        i = r.integers(0, len(x), 64)
        h, o = forward(w, x[i], lora)
        p = np.exp(o - o.max(1, keepdims=True)); p /= p.sum(1, keepdims=True)
        p[np.arange(64), y[i]] -= 1; p /= 64
        W2 = w[2] + (lora[2] @ lora[3] if lora else 0)
        g2, back = h.T @ p, (p @ W2.T) * (h > 0)
        g1 = x[i].T @ back
        if rank:
            g = [g1 @ lora[1].T, lora[0].T @ g1, g2 @ lora[3].T, lora[2].T @ g2]
        elif mode == "full":
            g = [g1, back.sum(0), g2, p.sum(0)]
        else:
            g = [g2, p.sum(0)]
        for a, b, c, d in zip(params, g, m, v):
            c[:] = .9 * c + .1 * b; d[:] = .999 * d + .001 * b * b
            a -= lr * (c / (1 - .9 ** t)) / (np.sqrt(d / (1 - .999 ** t)) + 1e-8)
    return w, lora


def run():
    plans = [("No training", "Base model", None), ("Last layer only", "Last layer", dict(mode="head"))]
    plans += [(f"LoRA, rank {k}", "LoRA", dict(rank=k)) for k in (1, 2, 4, 8, 16)]
    plans += [("Full tuning", "Full tuning", dict(mode="full"))]
    plans += [(f"LoRA, rank {k}, + replay", "LoRA + replay", dict(rank=k, replay=True)) for k in (2, 4, 8, 16)]
    plans += [("Full tuning + replay", "Full + replay", dict(mode="full", replay=True))]
    acc = {p[0]: [] for p in plans}
    for s in range(SEEDS):
        r, base, old, new, test = data(s)
        w0 = [r.normal(0, .1, (64, HID)), np.zeros(HID), r.normal(0, .1, (HID, 10)), np.zeros(10)]
        w0, _ = train(w0, *base, 1500, 3e-3, r)
        for name, _, kw in plans:
            w, lora = w0, None
            if kw is not None:
                kw = dict(kw)
                x, y = new
                if kw.pop("replay", False):  # mix in as many old examples as new ones
                    x, y = np.vstack([x, base[0][:NEW]]), np.concatenate([y, base[1][:NEW]])
                w, lora = train(w0, x, y, 400, 3e-3, np.random.default_rng(s), **kw)
            acc[name].append([(forward(w, t[0], lora)[1].argmax(1) == t[1]).mean() for t in (test, old)])
    full = 64 * HID + HID + HID * 10 + 10
    size = lambda kw: 0 if kw is None else kw.get("rank", 0) * (64 + HID + HID + 10) or (full if kw["mode"] == "full" else HID * 10 + 10)
    out = [{"name": n, "group": g, "note": {"Base model": "The starting point.", "Last layer": "Freeze everything except the output layer."}.get(g, "Train on 120 new examples" + (" mixed with 120 old ones." if "replay" in g else " only.")),
            "m": {"new": round(100 * float(np.mean([a[0] for a in acc[n]])), 1), "old": round(100 * float(np.mean([a[1] for a in acc[n]])), 1), "params": size(kw)}} for n, g, kw in plans]
    return {"options": out, "facts": {"examples": NEW, "seeds": SEEDS, "full": full}}
