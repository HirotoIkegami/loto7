"""ロト7当選番号を umiduki.net から取得して data/loto7_history.json に蓄積する。

仕組み:
    https://umiduki.net/loto7/bangou/ は初期表示だと直近10回しか出ない。
    ページ上部のフォームで「第○回 ～ △回前まで表示」を指定して POST すると、
    任意の範囲（例: 第708回から708回前まで = 第1〜708回）を表示できる。
    このスクリプトはそのフォームを自動検出して POST し、不足している回だけを
    100回ずつ取得して既存JSONにマージする。

使い方:
    python update_data.py          # 不足分だけ取得（初回は第1回から全件）
    python update_data.py --full   # 全件を取り直して既存データと照合する

既存データと取得データが食い違った場合は、書き込まずにエラーで止まる。
"""

import argparse
import json
import re
import sys
import time
from html.parser import HTMLParser
from pathlib import Path

import requests

URL = "https://umiduki.net/loto7/bangou/"
BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "data" / "loto7_history.json"
CHUNK_SIZE = 100          # 1回のPOSTで取得する回数（サーバー負荷を抑える）
REQUEST_INTERVAL = 1.0    # 連続リクエストの間隔（秒）

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/131.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "ja,en-US;q=0.9,en;q=0.8",
    "Referer": URL,
}


# --------------------------------------------------------------------------
# HTMLパース（当選番号テーブル）
# --------------------------------------------------------------------------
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


def parse_bangou_html(html: str) -> dict[int, list[int]]:
    """テーブルから {回号: [本数字7個]} を抽出する。

    ボーナス数字はフォームでOFFにする前提。万一「02 09 .../01 10」のように
    付いてきても、スラッシュより前（本数字）だけを取る。
    「次は」行や集計フッター行は回号が数字でないので自然に除外される。
    """
    parser = BangouTableParser()
    parser.feed(html)
    draws: dict[int, list[int]] = {}

    for row in parser.rows:
        if len(row) < 2 or not re.fullmatch(r"\d+", row[0].strip()):
            continue
        round_num = int(row[0])
        if round_num <= 0:
            continue
        main_part = row[1].split("/")[0]
        tokens = re.findall(r"\b(?:0?[1-9]|[12][0-9]|3[0-7])\b", main_part)
        nums = sorted({int(t) for t in tokens})
        if len(nums) == 7:
            draws[round_num] = nums
    return draws


def parse_latest_round(html: str) -> int | None:
    """「現在の回は708回です」から最新回号を読む。"""
    m = re.search(r"現在の回は\s*(\d+)\s*回", html)
    return int(m.group(1)) if m else None


# --------------------------------------------------------------------------
# フォーム自動検出
# --------------------------------------------------------------------------
class FormParser(HTMLParser):
    """ページ内のフォームと、その中の select / input を集める。"""

    def __init__(self):
        super().__init__()
        self.forms = []
        self._form = None
        self._select = None
        self._option = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "form":
            self._form = {"action": a.get("action", ""), "method": a.get("method", "get").lower(),
                          "selects": [], "inputs": []}
        elif self._form is not None and tag == "select":
            self._select = {"name": a.get("name", ""), "options": []}
        elif self._form is not None and tag == "option" and self._select is not None:
            self._option = {"value": a.get("value"), "selected": "selected" in a, "label": ""}
        elif self._form is not None and tag == "input":
            self._form["inputs"].append(a)

    def handle_data(self, data):
        if self._option is not None:
            self._option["label"] += data

    def handle_endtag(self, tag):
        if tag == "option" and self._option is not None and self._select is not None:
            label = self._option["label"].strip()
            if self._option["value"] is None:
                self._option["value"] = label
            self._option["label"] = label
            self._select["options"].append(self._option)
            self._option = None
        elif tag == "select" and self._select is not None and self._form is not None:
            self._form["selects"].append(self._select)
            self._select = None
        elif tag == "form" and self._form is not None:
            self.forms.append(self._form)
            self._form = None


def _numeric_options(select: dict) -> list[int] | None:
    """option の value が全部整数ならそのリストを、そうでなければ None。"""
    values = []
    for opt in select["options"]:
        v = str(opt["value"]).strip()
        if not re.fullmatch(r"\d+", v):
            return None
        values.append(int(v))
    return values or None


def find_range_form(html: str, latest_round: int) -> dict:
    """「終了回」と「表示回数」の select を持つフォームを見つける。

    フィールド名を決め打ちせず、option の並びで判定する:
      - 終了回 select: 最新回から1まで降順に並ぶ
      - 表示回数 select: 1から最新回まで昇順に並ぶ（先頭に初期値の重複あり）
    文字サイズ select（10〜22など）は最大値が最新回と一致しないので除外できる。
    """
    parser = FormParser()
    parser.feed(html)

    for form in parser.forms:
        end_select = span_select = None
        for select in form["selects"]:
            if not select["name"]:
                continue
            values = _numeric_options(select)
            if not values or max(values) != latest_round or min(values) != 1:
                continue
            unique = sorted(set(values))
            if unique != list(range(1, latest_round + 1)):
                continue
            if values[0] == latest_round and values[-1] == 1:
                end_select = select          # 降順 = 終了回
            elif values[-1] == latest_round:
                span_select = select         # 昇順 = 表示回数
        if end_select and span_select:
            return {"form": form, "end_name": end_select["name"], "span_name": span_select["name"]}

    raise RuntimeError(
        "範囲指定フォームが見つかりませんでした。サイトの仕様が変わった可能性があります。"
    )


def build_post_data(range_form: dict, end_round: int, span: int) -> dict:
    """フォームの初期値を保ちつつ、終了回と表示回数だけ差し替えたPOSTデータを作る。

    ボーナス数字のチェックボックスは送らない（= OFF = 本数字のみ）。
    """
    form = range_form["form"]
    data = {}

    for select in form["selects"]:
        if not select["name"]:
            continue
        selected = next((o for o in select["options"] if o["selected"]), None)
        if selected is not None:
            data[select["name"]] = selected["value"]

    for inp in form["inputs"]:
        name, itype = inp.get("name"), (inp.get("type") or "text").lower()
        if not name:
            continue
        if itype == "hidden":
            data[name] = inp.get("value", "")
        elif itype == "submit":
            data[name] = inp.get("value", "")
        elif itype in ("checkbox", "radio"):
            continue  # ボーナス数字ONは送らない

    data[range_form["end_name"]] = str(end_round)
    data[range_form["span_name"]] = str(span)
    return data


# --------------------------------------------------------------------------
# 取得
# --------------------------------------------------------------------------
def _get(session: requests.Session, **kwargs) -> str:
    res = session.get(URL, headers=HEADERS, timeout=30, **kwargs)
    res.raise_for_status()
    res.encoding = res.apparent_encoding or "utf-8"
    return res.text


def _post_range(session: requests.Session, range_form: dict, start: int, end: int) -> dict[int, list[int]]:
    """第start回〜第end回を取得する。期待した回が全部揃わなければエラー。"""
    data = build_post_data(range_form, end_round=end, span=end - start + 1)
    if range_form["form"]["method"] == "get":
        res = session.get(URL, params=data, headers=HEADERS, timeout=30)
    else:
        res = session.post(URL, data=data, headers=HEADERS, timeout=30)
    res.raise_for_status()
    res.encoding = res.apparent_encoding or "utf-8"

    draws = {r: nums for r, nums in parse_bangou_html(res.text).items() if start <= r <= end}
    missing = [r for r in range(start, end + 1) if r not in draws]
    if missing:
        raise RuntimeError(
            f"第{start}〜{end}回の取得で不足があります: {missing[:10]}"
            f"{'...' if len(missing) > 10 else ''}（取得できたのは{len(draws)}回分）"
        )
    return draws


def missing_ranges(existing: set[int], latest_round: int) -> list[tuple[int, int]]:
    """第1回〜最新回のうち、まだ持っていない回を連続区間にまとめる。"""
    ranges, start = [], None
    for r in range(1, latest_round + 2):
        if r <= latest_round and r not in existing:
            if start is None:
                start = r
        elif start is not None:
            ranges.append((start, r - 1))
            start = None
    return ranges


def chunk_ranges(ranges: list[tuple[int, int]], size: int = CHUNK_SIZE) -> list[tuple[int, int]]:
    chunks = []
    for start, end in ranges:
        s = start
        while s <= end:
            chunks.append((s, min(s + size - 1, end)))
            s += size
    return chunks


# --------------------------------------------------------------------------
# ローカルデータ
# --------------------------------------------------------------------------
def load_history() -> dict[int, list[int]]:
    if not DATA_PATH.exists():
        return {}
    raw = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    history = {}
    for k, v in raw.items():
        nums = sorted(int(x) for x in v)
        if len(nums) != 7 or len(set(nums)) != 7 or not all(1 <= x <= 37 for x in nums):
            raise RuntimeError(f"既存データの第{k}回が不正です: {v}")
        history[int(k)] = nums
    return history


def save_history(history: dict[int, list[int]]) -> None:
    DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
    ordered = {str(r): history[r] for r in sorted(history, reverse=True)}
    tmp = DATA_PATH.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(ordered, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(DATA_PATH)  # 書き込み途中で落ちても元のJSONを壊さない


# --------------------------------------------------------------------------
def main() -> int:
    ap = argparse.ArgumentParser(description="ロト7当選番号を第1回〜最新回まで蓄積する")
    ap.add_argument("--full", action="store_true",
                    help="不足分だけでなく全件を取り直して既存データと照合する")
    args = ap.parse_args()

    history = load_history()
    session = requests.Session()

    html = _get(session)
    latest = parse_latest_round(html)
    if latest is None:
        draws = parse_bangou_html(html)
        if not draws:
            raise RuntimeError("最新回号を読み取れませんでした。")
        latest = max(draws)

    if args.full:
        targets = [(1, latest)]
    else:
        targets = missing_ranges(set(history), latest)

    if not targets:
        print(f"最新です: 第1〜{latest}回（{len(history)}回分）が揃っています。")
        return 0

    range_form = find_range_form(html, latest)
    chunks = chunk_ranges(targets)
    total_to_fetch = sum(end - start + 1 for start, end in targets)
    print(f"最新は第{latest}回。{total_to_fetch}回分を{len(chunks)}回に分けて取得します"
          f"（既存{len(history)}回分）。")

    fetched: dict[int, list[int]] = {}
    for i, (start, end) in enumerate(chunks, 1):
        if i > 1:
            time.sleep(REQUEST_INTERVAL)
        print(f"  [{i}/{len(chunks)}] 第{start}〜{end}回 ...", flush=True)
        fetched.update(_post_range(session, range_form, start, end))

    conflicts = [r for r, nums in fetched.items() if r in history and history[r] != nums]
    if conflicts:
        print(f"エラー: 既存データと食い違う回があります: {sorted(conflicts)[:10]}。"
              "書き込まずに終了します。", file=sys.stderr)
        return 1

    added = sorted(r for r in fetched if r not in history)
    history.update(fetched)
    save_history(history)

    rounds = sorted(history)
    still_missing = missing_ranges(set(history), latest)
    print(f"完了: {len(added)}回分を追加し、合計{len(history)}回分"
          f"（第{rounds[0]}〜{rounds[-1]}回）になりました。")
    if added:
        print(f"追加した回: 第{added[0]}〜{added[-1]}回" if len(added) > 1 else f"追加した回: 第{added[0]}回")
    if still_missing:
        print(f"警告: まだ不足している区間があります: {still_missing}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
