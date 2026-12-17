# Directory Brute Forcer

A fast multithreaded Python 3 tool to discover hidden directories and files on a web server using a wordlist.

## Requirements

```bash
pip install -r requirements.txt
```

## Usage

```bash
# Basic scan
python3 directory_brute_forcer.py -u http://example.com -w wordlist.txt

# Scan with file extensions
python3 directory_brute_forcer.py -u http://example.com -w wordlist.txt -x php,html,txt

# More threads, save output
python3 directory_brute_forcer.py -u http://example.com -w wordlist.txt -t 50 -o results.txt
```

| Argument | Description |
|---|---|
| `-u`, `--url` | Target URL |
| `-w`, `--wordlist` | Path to wordlist |
| `-t`, `--threads` | Threads (default: 20) |
| `-x`, `--extensions` | File extensions e.g. `php,txt,html` |
| `--codes` | Status codes to report (default: 200,301,302,401,403,500) |
| `--timeout` | Request timeout in seconds |
| `-o`, `--output` | Save results to file |

## Wordlists

- [SecLists directory lists](https://github.com/danielmiessler/SecLists/tree/master/Discovery/Web-Content)
- [dirb wordlists](https://github.com/v0re/dirb/tree/master/wordlists)
