import json
import re
import time
from pathlib import Path
from urllib.parse import urljoin
from html.parser import HTMLParser
import requests

DATA_PATH = Path("data/loto7_history.json")
TARGET_KEEP = 260  # 5年分目安（全件残すならスライスを外す）

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/131.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "ja,en-US;q=0.9,en;q=0.8",
}


class PageParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.in_tr = False
        self.in_cell = False
        self.rows = []
        self.current_row = []
        self.current_cell = []
        self.links = []

    def handle_starttag(self, tag, attrs):
        if tag == "tr":
            self.in_tr = True
            self.current_row = []
        elif tag in ("td", "th") and self.in_tr:
            self.in_cell = True
            self.current_cell = []
        elif tag == "a":
            for k, v in attrs:
                if k == "href" and v:
                    self.links.append(v)

    def handle_data(self, data):
        if self.in_cell:
            self.current_cell.append(data)

    def handle_endtag(self, tag):
        if tag in ("td", "th") and self.in_cell:
            self.in_cell = False
            self.current_row.append(" ".join("".join(self.current_cell).split()))
        elif tag == "tr" and self.in_tr:
            self.in_tr = False
            if self.current_row:
                self.rows.append(self.current_row)


def parse_page(html: str, base_url: str):
    parser = PageParser()
    parser.feed(html)
    draws = {}

    for row in parser.rows:
        row_text = " ".join(row)
        m_round = re.search(r"第\s*0*(\d+)\s*回", row_text)
        if not m_round:
            continue
        round_num = int(m_round.group(1))

        nums = []
        for cell in row:
            if any(k in cell for k in ("回", "年", "月", "円", "口")):
                continue
            for n_str in re.findall(r"\b(?:0?[1-9]|[12][0-9]|3[0-7])\b", cell):
                n_val = int(n_str)
                if 1 <= n_val <= 37 and n_val not in nums:
                    nums.append(n_val)
                if len(nums) == 7:
                    break
            if len(nums) == 7:
                break

        if len(nums) == 7:
            draws[str(round_num)] = sorted(nums)

    next_urls = [
        urljoin(base_url, href).split("#")[0]
        for href in parser.links
        if "/backnumber/loto7/" in urljoin(base_url, href)
        and urljoin(base_url, href).startswith("https://takarakuji.rakuten.co.jp")
    ]
    return draws, next_urls


def main():
    DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
    history = json.loads(DATA_PATH.read_text(encoding="utf-8")) if DATA_PATH.exists() else {}
    existing_rounds = {int(k) for k in history.keys()}
    latest_known = max(existing_rounds) if existing_rounds else 0

    queue = [
        "https://takarakuji.rakuten.co.jp/backnumber/loto7/",
        "https://takarakuji.rakuten.co.jp/backnumber/loto7/lastresults/",
    ]
    visited = set()
    added = 0
    max_pages = 15 if latest_known else 80

    while queue and len(visited) < max_pages:
        url = queue.pop(0)
        if url in visited:
            continue
        visited.add(url)

        try:
            res = requests.get(url, headers=HEADERS, timeout=10)
            if res.status_code != 200:
                continue
            res.encoding = res.apparent_encoding or "utf-8"
            parsed, next_urls = parse_page(res.text, url)

            new_in_page = 0
            for r_str, nums in parsed.items():
                if r_str not in history:
                    history[r_str] = nums
                    added += 1
                    new_in_page += 1

            if latest_known and parsed and min(int(k) for k in parsed) <= latest_known and new_in_page == 0:
                break

            for nu in sorted(set(next_urls), reverse=True):
                if nu not in visited:
                    queue.append(nu)
        except Exception as e:
            print(f"skip {url}: {e}")
        time.sleep(0.2)

    sorted_items = sorted(history.items(), key=lambda x: int(x[0]), reverse=True)[:TARGET_KEEP]
    trimmed = dict(sorted_items)
    DATA_PATH.write_text(json.dumps(trimmed, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"added={added}, total={len(trimmed)}, latest={max(int(k) for k in trimmed) if trimmed else None}")


if __name__ == "__main__":
    main()