"""ロト7当選番号を umiduki.net から取得して data/loto7_history.json に蓄積する。

使い方:
    python update_data.py          # 不足分だけ取得（初回は第1回から全件）
    python update_data.py --full   # 全件を取り直して既存データと照合する

なお loto7.py（Streamlitアプリ）側でも起動時に不足分を自動取得するので、
デプロイ先ではこのスクリプトを手で実行しなくても最新化される。
ローカルのJSONを最新にしておきたいとき用。
"""

import argparse
import sys

from loto7_data import fetch_missing, load_history, missing_ranges, save_history


def main() -> int:
    ap = argparse.ArgumentParser(description="ロト7当選番号を第1回〜最新回まで蓄積する")
    ap.add_argument("--full", action="store_true",
                    help="不足分だけでなく全件を取り直して既存データと照合する")
    args = ap.parse_args()

    history = load_history()
    print(f"既存データ: {len(history)}回分")

    def progress(start, end, i, total):
        print(f"  [{i}/{total}] 第{start}〜{end}回を取得中 ...", flush=True)

    try:
        merged, added, latest = fetch_missing(history, full=args.full, progress=progress)
    except RuntimeError as e:
        print(f"エラー: {e}。書き込まずに終了します。", file=sys.stderr)
        return 1

    if not added and not args.full:
        print(f"最新です: 第1〜{latest}回（{len(merged)}回分）が揃っています。")
        return 0

    save_history(merged)
    rounds = sorted(merged)
    print(f"完了: {len(added)}回分を追加し、合計{len(merged)}回分"
          f"（第{rounds[0]}〜{rounds[-1]}回）になりました。")
    if added:
        print(f"追加した回: 第{added[0]}〜{added[-1]}回" if len(added) > 1
              else f"追加した回: 第{added[0]}回")
    still_missing = missing_ranges(set(merged), latest)
    if still_missing:
        print(f"警告: まだ不足している区間があります: {still_missing}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
