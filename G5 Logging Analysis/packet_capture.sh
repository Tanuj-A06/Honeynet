#!/bin/bash

PCAP_FILE_PREFIX="honeynet_capture"
OUTPUT_DIR="captures"
CAPTURE_DURATION_SECONDS=900 # 15 minutes

# In case of an error
error_exit() {
    echo "[-] ERROR: $1" >&2
    exit 1
}


echo "[+] Starting network packet capture script with timed segments..."

# 1. Ensure Docker is running and identify the bridge interface
echo "[+] Detecting Docker bridge network interface..."
IFACE_ID=$(docker network inspect bridge -f '{{.Id}}' 2>/dev/null | cut -c1-12)

if [ -z "$IFACE_ID" ]; then
    echo "[-] Docker bridge network ID could not be determined. Is Docker running?"
    echo "[-] Attempting to use 'docker0' as a fallback interface. This might not be correct for your setup."
    IFACE="docker0"
    # Verify if docker0 actually exists, if not, exit
    if ! ip link show "$IFACE" &>/dev/null; then
        error_exit "Fallback interface 'docker0' does not exist. Please check your Docker setup."
    fi
else
    IFACE="br-$IFACE_ID"
    echo "[+] Detected Docker bridge interface: '$IFACE'"
fi

# 2. Check for tcpdump installation
if ! command -v tcpdump &> /dev/null; then
    error_exit "tcpdump command not found. Please install it (e.g., 'sudo apt-get install tcpdump')."
fi

# 3. Create output directory if it doesn't exist
mkdir -p "$OUTPUT_DIR" || error_exit "Failed to create output directory '$OUTPUT_DIR'."

while true; do
    TIMESTAMP=$(date +%Y%m%d_%H%M%S)
    PCAP_FULL_PATH="$OUTPUT_DIR/${PCAP_FILE_PREFIX}_${TIMESTAMP}.pcap"

    echo "" # Newline for better readability
    echo "--------------------------------------------------------"
    echo "[+] Starting new capture segment..."
    echo "[+] Output file: '$PCAP_FULL_PATH'"
    echo "[+] Capturing for $CAPTURE_DURATION_SECONDS seconds on interface: '$IFACE'"
    echo "--------------------------------------------------------"

    # Start tcpdump with a timeout (-G option)
    # -G <seconds>: Dump to a new file every <seconds> seconds.
    # -W <count>: Limit the number of files to create (e.g., 1 for a single segment per run)
    # This version uses -G to create a new file based on time, and then exits.
    # We will then loop the script to effectively get new files every CAPTURE_DURATION_SECONDS
    sudo tcpdump -i "$IFACE" -w "$PCAP_FULL_PATH" -G "$CAPTURE_DURATION_SECONDS" -W 1

    # tcpdump will automatically exit after CAPTURE_DURATION_SECONDS due to -G -W 1
    echo "[+] Capture segment finished. Waiting for next interval..."
    sleep 5 # A small pause before the next iteration, just to ensure resources are released

done # Loop indefinitely/until the honeypot is turned down for continuous 15-minute captures