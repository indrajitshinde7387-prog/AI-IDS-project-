"""Real-time detector. Modes:
   python detector.py --iface eth0 --block   (live capture, needs root + scapy)
   python detector.py --simulate             (demo traffic, no root needed)"""
import time, argparse, random, joblib, pandas as pd
from collections import defaultdict
from features import FEATURES, SEVERITY, WINDOW
import db, response, generate_data as gd

model = joblib.load("models/ids_model.joblib")

def classify(src, f, block):
    X = pd.DataFrame([[f[k] for k in FEATURES]], columns=FEATURES)
    label = model.predict(X)[0]; conf = float(model.predict_proba(X).max())
    if label != "normal":
        action = response.block(src, block) if SEVERITY[label] in ("high", "critical") else "alert only"
        db.add(src, label, SEVERITY[label], round(conf, 3), action)
        print(f"[ALERT] {src:15s} {label:10s} {SEVERITY[label]:8s} conf={conf:.2f} -> {action}")

def live(iface, block):
    from scapy.all import sniff, IP, TCP, UDP, DNS
    w = defaultdict(lambda: dict(pk=0, by=0, ports=set(), ips=set(), syn=0, udp=0, dns=0)); start = [time.time()]
    def flush():
        for src, d in w.items():
            n = max(d["pk"], 1)
            classify(src, dict(pkt_count=d["pk"], byte_count=d["by"], avg_pkt_size=d["by"] / n, pkt_rate=d["pk"] / WINDOW,
                               unique_dst_ports=len(d["ports"]), unique_dst_ips=len(d["ips"]),
                               syn_count=d["syn"], udp_count=d["udp"], dns_count=d["dns"]), block)
        w.clear(); start[0] = time.time()
    def on(p):
        if IP in p:
            d = w[p[IP].src]; d["pk"] += 1; d["by"] += len(p); d["ips"].add(p[IP].dst)
            if TCP in p:
                d["ports"].add(p[TCP].dport)
                if p[TCP].flags & 0x02 and not p[TCP].flags & 0x10: d["syn"] += 1
            if UDP in p: d["udp"] += 1; d["ports"].add(p[UDP].dport)
            if p.haslayer(DNS): d["dns"] += 1
        if time.time() - start[0] >= WINDOW: flush()
    print(f"Sniffing on {iface} ..."); sniff(iface=iface, prn=on, store=False)

def simulate(block):
    print("Simulation mode: generating mixed traffic windows (Ctrl+C to stop)")
    while True:
        label = random.choices(["normal", "portscan", "dos", "bruteforce"], [0.55, 0.15, 0.15, 0.15])[0]
        row = gd.make(label, 1).iloc[0]
        ip = random.choice(["10.0.0.5", "10.0.0.8", "192.168.56.101", "192.168.56.102"]) if label == "normal" \
             else f"192.168.56.{random.randint(150, 160)}"
        classify(ip, row.to_dict(), block); time.sleep(random.uniform(0.5, 1.5))

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--iface", default="eth0")
    ap.add_argument("--simulate", action="store_true"); ap.add_argument("--block", action="store_true")
    a = ap.parse_args(); simulate(a.block) if a.simulate else live(a.iface, a.block)
