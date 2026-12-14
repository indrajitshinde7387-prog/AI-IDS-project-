"""Alert + automatic response. Blocking needs root + Linux iptables; otherwise it is logged only."""
import os, subprocess, platform
BLOCKED = set()
WHITELIST = {"127.0.0.1"}
def block(ip, enable=False):
    if ip in WHITELIST: return "whitelisted"
    if ip in BLOCKED: return "already blocked"
    if enable and platform.system() == "Linux" and os.geteuid() == 0:
        subprocess.run(["iptables", "-A", "INPUT", "-s", ip, "-j", "DROP"], check=False)
        BLOCKED.add(ip); return "blocked (iptables)"
    BLOCKED.add(ip); return "would block (simulation)"
