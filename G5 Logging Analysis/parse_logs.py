import os
import sys
import glob
from scapy.all import rdpcap, IP # Import IP for type hinting/clarity

PCAP_FILE_PREFIX = "honeynet_capture"
CAPTURE_DIR = "captures"
SUMMARY_PACKET_COUNT = None

def get_latest_pcap_file(directory, prefix):
    """Finds the most recently modified .pcap file in a given directory."""
    full_path_pattern = os.path.join(directory, f"{prefix}*.pcap")
    pcap_files = glob.glob(full_path_pattern)

    if not pcap_files:
        return None

    # Sort files by modification time (most recent first)
    pcap_files.sort(key=os.path.getmtime, reverse=True)
    return pcap_files[0]

# --- Main Script ---

print("[+] Starting packet log analysis script...")

# 1. Check for Scapy dependency
try:
    # Attempt to import a Scapy component to confirm installation
    from scapy.all import rdpcap
except ImportError:
    print("[-] ERROR: Scapy library not found.")
    print("[-] Please install it using: pip install scapy")
    sys.exit(1)

# Determine which pcap file to parse
pcap_file_to_parse = None
if len(sys.argv) > 1:
    # If a file path is provided as a command-line argument
    pcap_file_to_parse = sys.argv[1]
    print(f"[+] Attempting to parse specified file: '{pcap_file_to_parse}'")
else:
    # Otherwise, try to find the latest pcap file in the captures directory
    script_dir = os.path.dirname(os.path.abspath(__file__))
    full_capture_dir = os.path.join(script_dir, CAPTURE_DIR)
    
    print(f"[+] No file specified. Searching for latest '{PCAP_FILE_PREFIX}*.pcap' in '{full_capture_dir}'...")
    pcap_file_to_parse = get_latest_pcap_file(full_capture_dir, PCAP_FILE_PREFIX)

if pcap_file_to_parse is None:
    print("[-] No .pcap file found to parse.")
    print("[-] Ensure 'packet_capture.sh' has been run to create capture files.")
    sys.exit(1)

# 2. Read the pcap file
packets = []
try:
    packets = rdpcap(pcap_file_to_parse)
    print(f"[+] Successfully loaded '{pcap_file_to_parse}'")
except FileNotFoundError:
    print(f"[-] ERROR: File '{pcap_file_to_parse}' not found.")
    print("[-] Please ensure the file exists and the path is correct, or run 'packet_capture.sh' first.")
    sys.exit(1)
except Exception as e: # Catch other potential errors during pcap reading (e.g., corrupted file)
    print(f"[-] ERROR: An issue occurred while reading '{pcap_file_to_parse}': {e}")
    print("[-] The .pcap file might be corrupted or malformed.")
    sys.exit(1)

print(f"[+] Total packets captured: {len(packets)}")

# 3. Print a summary of packets
if SUMMARY_PACKET_COUNT is None:
    packets_to_summarize = packets
    print(f"\n[+] Summarizing all {len(packets)} packets:")
else:
    packets_to_summarize = packets[:SUMMARY_PACKET_COUNT]
    print(f"\n[+] Summarizing the first {len(packets_to_summarize)} packets (out of {len(packets)} total):")


if not packets_to_summarize:
    print("[!] No packets to display in the summary.")
else:
    for i, pkt in enumerate(packets_to_summarize):
        summary_line = f"[{i}] "
        if pkt.haslayer(IP): # Check for IP layer using the imported IP object
            ip_layer = pkt[IP]
            summary_line += f"{ip_layer.src} → {ip_layer.dst} | Proto: {ip_layer.proto} | "
        else:
            summary_line += "Non-IP Packet | "
        
        # Add transport layer info if available
        if pkt.haslayer('TCP'):
            summary_line += f"TCP {pkt.sport} → {pkt.dport} | "
        elif pkt.haslayer('UDP'):
            summary_line += f"UDP {pkt.sport} → {pkt.dport} | "
        elif pkt.haslayer('ICMP'):
            summary_line += f"ICMP Type: {pkt['ICMP'].type} | "

        summary_line += f"Size: {len(pkt)} bytes"
        print(summary_line)

print("\n[+] Analysis complete.")