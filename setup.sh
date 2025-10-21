#!/bin/bash

# This script prepares the host to run the Azure Blob Finder script.
# It checks for Python 3 and pip, and then installs the required 'requests' library.

echo "[*] Starting setup for Azure Blob Finder..."

# Check for Python 3
if ! command -v python3 &> /dev/null
then
    echo "[!] ERROR: python3 could not be found. Please install Python 3."
    exit 1
fi

echo "[+] Python 3 found."

# Check for pip3
if ! command -v pip3 &> /dev/null
then
    echo "[!] ERROR: pip3 could not be found. Please install pip for Python 3."
    exit 1
fi

echo "[+] pip3 found."

# Install dependencies
echo "[*] Installing required Python libraries..."
pip3 install requests

if [ $? -eq 0 ]; then
    echo "[+] Successfully installed required libraries."
else
    echo "[!] ERROR: Failed to install Python libraries. Please check your pip configuration."
    exit 1
fi

# Make the main script executable
chmod +x azure_blob_finder.py
echo "[+] Made azure_blob_finder.py executable."


echo "[*] Setup complete. You can now run the script."
