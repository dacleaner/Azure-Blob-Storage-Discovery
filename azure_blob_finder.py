import requests
import argparse
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor

# ANSI color codes for better output
GREEN = '\033[92m'
RED = '\033[91m'
RESET = '\033[0m'

def check_blob(storage_name):
    """
    Checks if an Azure Storage Account's $root container is publicly listable.
    """
    url = f"https://{storage_name}.blob.core.windows.net/?restype=container&comp=list"
    try:
        # Set a reasonable timeout to avoid hanging
        response = requests.get(url, timeout=5)

        # A 200 OK status indicates the resource is publicly accessible
        if response.status_code == 200:
            # Further check to ensure it's a blob listing, not some other web page
            try:
                root = ET.fromstring(response.content)
                if root.tag == 'EnumerationResults':
                    print(f"{GREEN}[+] Publicly Listable Blob Found: {url}{RESET}")
                    return url
            except ET.ParseError:
                # Content was not valid XML, so it's likely not a blob listing
                pass

    except requests.exceptions.RequestException as e:
        # Handles connection errors, timeouts, etc.
        # Uncomment the line below for verbose error debugging
        # print(f"{RED}[-] Error checking {storage_name}: {e}{RESET}")
        pass
    return None

def main():
    parser = argparse.ArgumentParser(description="Find public Azure storage blobs for a given base name.")
    parser.add_argument('-w', '--wordlist', required=True, help="Path to the wordlist file.")
    parser.add_argument('-b', '--base-name', required=True, help="Client's base name (e.g., 'contoso').")
    parser.add_argument('-t', '--threads', type=int, default=20, help="Number of concurrent threads.")
    args = parser.parse_args()

    print(f"[*] Starting scan for base name: {args.base_name}")

    try:
        with open(args.wordlist, 'r') as f:
            words = [line.strip() for line in f if line.strip()]
    except FileNotFoundError:
        print(f"{RED}[!] Error: Wordlist file not found at '{args.wordlist}'{RESET}")
        return

    # Generate potential storage account names
    # e.g., contoso, contosodev, contosostorage
    potential_names = [args.base_name] + [f"{args.base_name}{word}" for word in words]

    print(f"[*] Generated {len(potential_names)} potential names to check.")

    found_blobs = []
    with ThreadPoolExecutor(max_workers=args.threads) as executor:
        futures = [executor.submit(check_blob, name) for name in potential_names]
        for future in futures:
            result = future.result()
            if result:
                found_blobs.append(result)

    if found_blobs:
        print("\n[*] Scan Complete. Found the following public blobs:")
        for blob in found_blobs:
            print(f"  - {blob}")
    else:
        print("\n[*] Scan Complete. No publicly listable blobs found.")

if __name__ == "__main__":
    main()
