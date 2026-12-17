"""Save pages of a turath.io book (approved reading source) as JSON, one file per page id.

Usage: python -I fetch_turath_pages.py <book_id> <out_dir> <first_page_id> <last_page_id> [<first> <last> ...]

Reads https://api.turath.io/page?book_id=..&pg=..&ver=3, the same service the turath reading
tool uses. Skips pages already saved. Waits 0.4 s between requests. Writes nothing else.
"""
import json
import os
import sys
import time
import urllib.request


def main():
    book, out = sys.argv[1], sys.argv[2]
    ranges = [(int(sys.argv[i]), int(sys.argv[i + 1])) for i in range(3, len(sys.argv), 2)]
    os.makedirs(out, exist_ok=True)
    got = fail = 0
    for a, b in ranges:
        for pg in range(a, b + 1):
            path = os.path.join(out, f"{pg}.json")
            if os.path.exists(path):
                continue
            url = f"https://api.turath.io/page?book_id={book}&pg={pg}&ver=3"
            for attempt in range(3):
                try:
                    req = urllib.request.Request(url, headers={"Accept": "application/json", "User-Agent": "research-reader"})
                    with urllib.request.urlopen(req, timeout=30) as r:
                        data = json.loads(r.read().decode("utf-8"))
                    with open(path, "w", encoding="utf-8") as fh:
                        json.dump(data, fh, ensure_ascii=False)
                    got += 1
                    break
                except Exception as e:  # noqa: BLE001
                    if attempt == 2:
                        fail += 1
                        print("failed", pg, e)
                    time.sleep(2)
            time.sleep(0.4)
    print("saved", got, "failed", fail)


if __name__ == "__main__":
    main()
