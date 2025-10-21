# Azure Blob Storage Discovery Tool

This tool is designed to discover publicly accessible Azure Blob Storage containers based on a given base name and a wordlist. Th
is is part of an authorized penetration test project.

## Description

The `azure_blob_finder.py` script takes a base name (e.g., a company name) and a wordlist to generate potential Azure Storage Acc
ount names. It then concurrently checks each generated name to see if its `$root` container is publicly listable.

## Features

- **Concurrent Scanning**: Uses multithreading to check multiple potential storage account names quickly.
- **Accurate Verification**: Not only checks for a `200 OK` status but also verifies the XML response to reduce false positives.
- **Simple CLI**: Easy to use with command-line arguments.

## Setup and Installation

To prepare your environment to run the script, execute the `setup.sh` script. This will install the necessary dependencies.

```bash
bash setup.sh
```

The setup script performs the following actions:
1.  Checks if `python3` and `pip3` are installed.
2.  Installs the required `requests` Python library.
3.  Makes the `azure_blob_finder.py` script executable.

## Usage

After running the setup script, you can use the `azure_blob_finder.py` script as follows:

```bash
./azure_blob_finder.py -b <base-name> -w <wordlist-path>
```

### Arguments

-   `-b`, `--base-name`: The client's base name (e.g., 'contoso'). (Required)
-   `-w`, `--wordlist`: Path to the wordlist file. (Required)
-   `-t`, `--threads`: Number of concurrent threads to use. (Optional, defaults to 20)

### Example

```bash
./azure_blob_finder.py -b contoso -w /path/to/your/wordlist.txt
```
