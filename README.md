# AI-Powered Network Intrusion Detection System (AI-IDS)

Detects port scans, DoS, and brute-force attacks from network traffic using machine learning,
shows them on a live web dashboard, and can auto-block attackers.

## Run (3 steps)
```
pip install -r requirements.txt
python generate_data.py && python train.py        # dataset + model + metrics
python detector.py --simulate &                   # demo traffic (no root needed)
python app.py                                     # open http://localhost:5000
```

## Live capture (own lab only)
```
sudo python detector.py --iface eth0 --block
```
Lab: Kali VM (attacker) -> Ubuntu VM (this IDS). Test with `nmap -sS <ip>`, `hping3 --flood -S <ip>`,
`hydra -l user -P list.txt ssh://<ip>`. Use ONLY on machines you own.

## Using the real dataset
Map CICIDS2017 / NSL-KDD columns to those in `features.py`, add a `label` column
(normal, portscan, dos, bruteforce) and run `python train.py --csv yourfile.csv`.

## Architecture
Packets -> 5s per-IP windows -> 9 features -> ML classifier -> SQLite alerts -> Flask dashboard -> iptables block

## Files
features.py (shared features) | generate_data.py | train.py | detector.py | response.py | db.py | app.py | templates/dashboard.html
