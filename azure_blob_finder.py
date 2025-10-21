import requests
import argparse
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
import logging

# ANSI color codes for better output
GREEN = '\033[92m'
RED = '\033[91m'
RESET = '\033[0m'

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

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
                    logger.info(f"Publicly Listable Blob Found: {url}")
                    print(f"{GREEN}[+] Publicly Listable Blob Found: {url}{RESET}")
                    return url
            except ET.ParseError:
                # Content was not valid XML, so it's likely not a blob listing
                logger.debug(f"Content was not valid XML for {storage_name}")
                pass

    except requests.exceptions.RequestException as e:
        logger.debug(f"Error checking {storage_name}: {e}")
        pass
    return None

def main():
    parser = argparse.ArgumentParser(description="Find public Azure storage blobs for a given base name.")
    parser.add_argument('-w', '--wordlist', required=True, help="Path to the wordlist file.")
    parser.add_argument('-b', '--base-name', required=True, help="Client's base name (e.g., 'contoso').")
    parser.add_argument('-t', '--threads', type=int, default=20, help="Number of concurrent threads.")
    parser.add_argument('-o', '--output', help="Path to an output log file.")
    parser.add_argument('-v', '--verbose', action='store_true', help="Enable verbose error logging.")
    args = parser.parse_args()

    if args.output:
        file_handler = logging.FileHandler(args.output)
        file_handler.setFormatter(logging.Formatter('%(asctime)s - %(levelname)s - %(message)s'))
        logger.addHandler(file_handler)

    if args.verbose:
        logger.setLevel(logging.DEBUG)

    logger.info(f"Starting scan for base name: {args.base_name}")
    print(f"[*] Starting scan for base name: {args.base_name}")

    try:
        with open(args.wordlist, 'r') as f:
            words = [line.strip() for line in f if line.strip()]
    except FileNotFoundError:
        logger.error(f"Wordlist file not found at '{args.wordlist}'")
        print(f"{RED}[!] Error: Wordlist file not found at '{args.wordlist}'{RESET}")
        return

    # Generate potential storage account names
    # e.g., contoso, contosodev, contosostorage
    common_suffixes = ["storage", "blob", "dev", "test", "prod", "media"]
    potential_names_set = set() # Use a set to avoid duplicates

    # Add base name itself
    potential_names_set.add(args.base_name)

    # base_name + word
    for word in words:
        potential_names_set.add(f"{args.base_name}{word}")

    # word + base_name
    for word in words:
        potential_names_set.add(f"{word}{args.base_name}")

    # base_name + suffix
    for suffix in common_suffixes:
        potential_names_set.add(f"{args.base_name}{suffix}")

    # base_name + word + suffix
    for word in words:
        for suffix in common_suffixes:
            potential_names_set.add(f"{args.base_name}{word}{suffix}")

    # word + base_name + suffix
    for word in words:
        for suffix in common_suffixes:
            potential_names_set.add(f"{word}{args.base_name}{suffix}")

    potential_names = list(potential_names_set)

    logger.info(f"Generated {len(potential_names)} potential names to check.")
    print(f"[*] Generated {len(potential_names)} potential names to check.")

    found_blobs = []
    with ThreadPoolExecutor(max_workers=args.threads) as executor:
        futures = [executor.submit(check_blob, name) for name in potential_names]
        for future in futures:
            result = future.result()
            if result:
                found_blobs.append(result)

    if found_blobs:
        logger.info("Scan Complete. Found the following public blobs:")
        print("\n[*] Scan Complete. Found the following public blobs:")
        for blob in found_blobs:
            print(f"  - {blob}")
    else:
        logger.info("Scan Complete. No publicly listable blobs found.")
        print("\n[*] Scan Complete. No publicly listable blobs found.")

if __name__ == "__main__":
    main()
