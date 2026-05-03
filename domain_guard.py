import re

def is_allowed(user_input):
    """
    Smarter Security Guard for CloUnet.
    Recognizes networking and cloud concepts even if phrased naturally.
    """
    
    # 1. Normalize input for better matching
    text = user_input.lower().strip()

    # 2. Comprehensive Keyword Dictionary
    # We use categories to keep the code organized
    ALLOWED_CATEGORIES = {
        "networking": [
            "tcp", "udp", "osi", "layer", "handshake", "syn", "ack", "three-way",
            "ip", "mac", "ethernet", "dns", "dhcp", "icmp", "ping", "topology",
            "vlan", "subnet", "mask", "gateway", "router", "switch", "port"
        ],
        "traffic_control": [
            "leaky bucket", "token bucket", "shaping", "congestion", "window",
            "flow control", "bandwidth", "latency", "jitter", "qos"
        ],
        "routing_protocols": [
            "bgp", "ospf", "rip", "eigrp", "routing", "metric", "hop"
        ],
        "cloud_computing": [
            "cloud", "aws", "azure", "gcp", "vpc", "ec2", "s3", "lambda",
            "serverless", "instance", "virtualization", "container", "docker",
            "kubernetes", "k8s", "load balancer", "autoscaling", "iam"
        ],
        "security": [
            "firewall", "vpn", "ssl", "tls", "https", "ssh", "encryption",
            "proxy", "ddos", "authentication", "authorization"
        ]
    }

    # Flatten the list of lists into a single set for O(1) average lookup
    all_keywords = {item for sublist in ALLOWED_CATEGORIES.values() for item in sublist}

    # 3. SMART CHECKS
    
    # Check A: Keyword Substring Match
    # This catches "handshaking" because "handshake" is in the list
    if any(keyword in text for keyword in all_keywords):
        return True

    # Check B: IPv4 Pattern Recognition (e.g., 192.168.1.1)
    # This allows users to ask about specific IPs without keywords
    ip_pattern = r'\b(?:\d{1,3}\.){3}\d{1,3}\b'
    if re.search(ip_pattern, text):
        return True

    # Check C: Common Networking Commands
    commands = ["nslookup", "traceroute", "tracert", "ifconfig", "ipconfig", "netstat"]
    if any(cmd in text for cmd in commands):
        return True

    # 4. Final Fallback
    # If no matches are found, the Security Guard blocks the input
    return False

def get_denial_message():
    """Returns a polite message explaining the bot's focus."""
    return (
        "🛡️ **Security Guard:** I'm specialized in Cloud Computing and Computer Networks. "
        "Please ask a question related to these fields so I can assist you better!"
    )