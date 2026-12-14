"""Shared feature definition used by training AND live detection."""
FEATURES = ["pkt_count", "byte_count", "avg_pkt_size", "pkt_rate",
            "unique_dst_ports", "unique_dst_ips", "syn_count", "udp_count", "dns_count"]
LABELS = ["normal", "portscan", "dos", "bruteforce"]
SEVERITY = {"normal": "none", "portscan": "medium", "bruteforce": "high", "dos": "critical"}
WINDOW = 5  # seconds of traffic per source IP per decision
