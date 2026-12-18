import json
import re
from pathlib import Path
from html.parser import HTMLParser
import requests

URL = "https://takarakuji-loto.jp/loto7_table.html"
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


class TableParser(HTMLParser):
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


def parse_loto7_table(html: str) -> dict[str, list[int]]:
    parser = TableParser()
    parser.feed(html)
    draws: dict[str, list[int]] = {}

    for row in parser.rows:
        joined = " ".join(row)
        m_round = re.search(r"(?:第\s*)?0*(\d+)\s*回", joined)
        if not m_round:
            continue
        round_num = int(m_round.group(1))
        if round_num <= 0:
            continue

        # 回号以外のセルから 1..37 の本数字7個を抽出
        nums: list[int] = []
        for cell in row[1:]:
            if any(k in cell for k in ("年", "月", "円", "口", "等")):
                continue
            for token in re.findall(r"\b(?:0?[1-9]|[12][0-9]|3[0-7])\b", cell):
                val = int(token)
                if 1 <= val <= 37 and val not in nums:
                    nums.append(val)
                if len(nums) == 7:
                    break
            if len(nums) == 7:
                break

        if len(nums) == 7:
            draws[str(round_num)] = sorted(nums)

    return draws


def main():
    res = requests.get(URL, headers=HEADERS, timeout=20)
    res.raise_for_status()
    res.encoding = res.apparent_encoding or "utf-8"

    fetched = parse_loto7_table(res.text)
    if not fetched:
        raise RuntimeError("テーブルからロト7の回号データを抽出できませんでした（HTML構造またはJS描画を確認してください）。")

    DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
    history = json.loads(DATA_PATH.read_text(encoding="utf-8")) if DATA_PATH.exists() else {}
    before_count = len(history)

    history.update(fetched)
    sorted_items = sorted(history.items(), key=lambda x: int(x[0]), reverse=True)[:TARGET_KEEP]
    trimmed = dict(sorted_items)

    DATA_PATH.write_text(json.dumps(trimmed, ensure_ascii=False, indent=2), encoding="utf-8")
    rounds = [int(k) for k in trimmed.keys()]
    print(f"fetched={len(fetched)}, before={before_count}, saved={len(trimmed)}, range={min(rounds)}..{max(rounds)}")


if __name__ == "__main__":
    main()