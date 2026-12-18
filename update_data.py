import json
import re
from pathlib import Path
from html.parser import HTMLParser
import requests

URL = "https://umiduki.net/loto7/bangou/"
DATA_PATH = Path("data/loto7_history.json")

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/131.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "ja,en-US;q=0.9,en;q=0.8",
}


class BangouTableParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.in_tr = False
        self.in_cell = False
        self.rows = []
        self.row = []
        self.cell = []

    def handle_starttag(self, tag, attrs):
        if tag == "tr":
            self.in_tr = True
            self.row = []
        elif tag in ("td", "th") and self.in_tr:
            self.in_cell = True
            self.cell = []

    def handle_data(self, data):
        if self.in_cell:
            self.cell.append(data)

    def handle_endtag(self, tag):
        if tag in ("td", "th") and self.in_cell:
            self.in_cell = False
            self.row.append(" ".join("".join(self.cell).split()))
        elif tag == "tr" and self.in_tr:
            self.in_tr = False
            if self.row:
                self.rows.append(self.row)


def parse_bangou_html(html: str) -> dict[str, list[int]]:
    parser = BangouTableParser()
    parser.feed(html)
    draws: dict[str, list[int]] = {}

    for row in parser.rows:
        if len(row) < 2:
            continue
        first = row[0].strip()
        if not re.fullmatch(r"\d+", first):
            continue
        round_num = int(first)
        if round_num <= 0:
            continue

        tokens = re.findall(r"\b(?:0?[1-9]|[12][0-9]|3[0-7])\b", row[1])
        nums = sorted({int(t) for t in tokens})
        if len(nums) == 7:
            draws[str(round_num)] = nums

    return draws


def main():
    res = requests.get(URL, headers=HEADERS, timeout=20)
    res.raise_for_status()
    res.encoding = res.apparent_encoding or "utf-8"

    fetched = parse_bangou_html(res.text)
    if not fetched:
        raise RuntimeError("umiduki.net からロト7データを抽出できませんでした。")

    DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
    history = json.loads(DATA_PATH.read_text(encoding="utf-8")) if DATA_PATH.exists() else {}
    before_rounds = set(history.keys())

    # 既存データを消さずに新規・更新分だけマージ
    history.update(fetched)
    added_rounds = sorted((int(k) for k in fetched.keys() if k not in before_rounds), reverse=True)

    ordered = dict(sorted(history.items(), key=lambda x: int(x[0]), reverse=True))
    DATA_PATH.write_text(json.dumps(ordered, ensure_ascii=False, indent=2), encoding="utf-8")

    rounds = [int(k) for k in ordered.keys()]
    print(
        f"fetched={len(fetched)}, added={len(added_rounds)}, "
        f"total={len(ordered)}, range={min(rounds)}..{max(rounds)}"
    )
    if added_rounds:
        print("added_rounds:", added_rounds[:20])


if __name__ == "__main__":
    main()