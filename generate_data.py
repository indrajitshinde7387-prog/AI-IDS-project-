"""Creates a synthetic flow dataset (per-source-IP, 5s windows) so the project runs
out of the box. To use the real CICIDS2017 / NSL-KDD dataset, see README (train.py --csv)."""
import numpy as np, pandas as pd
from features import FEATURES, WINDOW

rng = np.random.default_rng(42)

def make(label, n):
    rows = []
    for _ in range(n):
        if label == "normal":
            pk = rng.integers(5, 200); size = np.clip(rng.normal(600, 250), 60, 1500)
            ports = rng.integers(1, 6); ips = rng.integers(1, 8)
            syn = rng.integers(0, 6); udp = rng.integers(0, pk // 2 + 1); dns = rng.integers(0, 10)
        elif label == "portscan":
            pk = rng.integers(60, 1500); size = np.clip(rng.normal(60, 8), 40, 90)
            ports = rng.integers(40, 1000); ips = rng.integers(1, 3)
            syn = int(pk * rng.uniform(0.85, 1)); udp = rng.integers(0, 10); dns = 0
        elif label == "dos":
            pk = rng.integers(3000, 40000); size = np.clip(rng.normal(80, 30), 40, 200)
            ports = rng.integers(1, 4); ips = 1
            syn = int(pk * rng.uniform(0.6, 1)); udp = rng.integers(0, pk // 4 + 1); dns = 0
        else:  # bruteforce (e.g. SSH)
            pk = rng.integers(150, 900); size = np.clip(rng.normal(110, 25), 60, 200)
            ports = 1; ips = 1
            syn = int(pk * rng.uniform(0.15, 0.4)); udp = 0; dns = 0
        rows.append([pk, pk * size, size, pk / WINDOW, ports, ips, syn, udp, dns])
    df = pd.DataFrame(rows, columns=FEATURES); df["label"] = label
    return df

if __name__ == "__main__":
    df = pd.concat([make("normal", 6000), make("portscan", 2000),
                    make("dos", 2000), make("bruteforce", 2000)]).sample(frac=1, random_state=1)
    df.to_csv("data/flows.csv", index=False)
    print("Saved data/flows.csv", df.shape)
