#!/usr/bin/env python3

import argparse
import requests
import sys
import os
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# Status codes worth reporting
INTERESTING_CODES = {
    200: "OK",
    201: "Created",
    204: "No Content",
    301: "Redirect",
    302: "Redirect",
    307: "Redirect",
    401: "Unauthorized",
    403: "Forbidden",
    405: "Method Not Allowed",
    500: "Server Error",
}


def get_arguments():
    parser = argparse.ArgumentParser(description="Brute-force directories and files on a web server")
    parser.add_argument("-u", "--url", dest="url", required=True,
                        help="Target URL (e.g. http://example.com)")
    parser.add_argument("-w", "--wordlist", dest="wordlist",
                        default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "wordlists", "common.txt"),
                        help="Path to wordlist file (default: wordlists/common.txt)")
    parser.add_argument("-t", "--threads", dest="threads", type=int, default=20,
                        help="Number of threads (default: 20)")
    parser.add_argument("-x", "--extensions", dest="extensions", default="",
                        help="File extensions to append, comma-separated (e.g. php,html,txt)")
    parser.add_argument("-o", "--output", dest="output", default=None,
                        help="Save results to a file")
    parser.add_argument("--timeout", dest="timeout", type=float, default=10.0,
                        help="Request timeout in seconds (default: 10)")
    parser.add_argument("--codes", dest="codes", default="200,201,204,301,302,307,401,403,405,500",
                        help="Comma-separated status codes to report")
    return parser.parse_args()


def load_wordlist(path):
    if not os.path.exists(path):
        print(f"[-] Wordlist not found: {path}")
        sys.exit(1)
    with open(path, "r", errors="ignore") as f:
        words = [line.strip() for line in f if line.strip() and not line.startswith("#")]
    return words


def build_paths(words, extensions):
    paths = list(words)
    if extensions:
        for word in words:
            for ext in extensions:
                paths.append(f"{word}.{ext.strip()}")
    return paths


def check_path(base_url, path, session, timeout, interesting_codes):
    url = f"{base_url.rstrip('/')}/{path.lstrip('/')}"
    try:
        response = session.get(url, timeout=timeout, verify=False, allow_redirects=False)
        if response.status_code in interesting_codes:
            size = len(response.content)
            return {
                "url": url,
                "status": response.status_code,
                "label": INTERESTING_CODES.get(response.status_code, ""),
                "size": size,
            }
    except Exception:
        pass
    return None


def print_result(result):
    code = result["status"]
    label = result["label"]
    size = result["size"]
    url = result["url"]

    if code == 200:
        color = "\033[92m"       # green
    elif code in (301, 302, 307):
        color = "\033[94m"       # blue
    elif code in (401, 403):
        color = "\033[93m"       # yellow
    elif code == 500:
        color = "\033[91m"       # red
    else:
        color = "\033[0m"

    reset = "\033[0m"
    print(f"  {color}[{code}]{reset} {label:<15} {size:>8} bytes   {url}")


if __name__ == "__main__":
    options = get_arguments()

    base_url = options.url.rstrip("/")
    wordlist = load_wordlist(options.wordlist)
    extensions = [e.strip() for e in options.extensions.split(",") if e.strip()]
    paths = build_paths(wordlist, extensions)
    interesting_codes = set(int(c.strip()) for c in options.codes.split(","))

    session = requests.Session()
    session.headers["User-Agent"] = "Mozilla/5.0 (compatible; DirBruter/1.0)"

    print(f"\n{'='*65}")
    print(f"  Directory Brute Forcer")
    print(f"  Target     : {base_url}")
    print(f"  Wordlist   : {options.wordlist} ({len(wordlist)} words)")
    print(f"  Paths      : {len(paths)} (with extensions: {extensions or 'none'})")
    print(f"  Threads    : {options.threads}")
    print(f"  Started    : {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'='*65}\n")
    print(f"  {'Code':<8} {'Status':<15} {'Size':<15} URL")
    print(f"  {'-'*60}")

    found = []
    checked = 0
    total = len(paths)

    with ThreadPoolExecutor(max_workers=options.threads) as executor:
        futures = {
            executor.submit(check_path, base_url, path, session, options.timeout, interesting_codes): path
            for path in paths
        }
        for future in as_completed(futures):
            checked += 1
            print(f"\r  [*] Progress: {checked}/{total}", end="", flush=True)
            result = future.result()
            if result:
                print(f"\r{' '*30}\r", end="")
                print_result(result)
                found.append(result)

    print(f"\n\n{'='*65}")
    print(f"  Scan complete. {len(found)} path(s) found.")
    print(f"  Finished: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'='*65}\n")

    if options.output and found:
        with open(options.output, "w") as f:
            f.write(f"Directory Brute Force Results\n")
            f.write(f"Target: {base_url}\n")
            f.write(f"Date: {datetime.now()}\n\n")
            for r in sorted(found, key=lambda x: x["status"]):
                f.write(f"[{r['status']}] {r['url']} ({r['size']} bytes)\n")
        print(f"[+] Results saved to {options.output}")
