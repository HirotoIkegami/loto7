import json
import random
from collections import Counter
from pathlib import Path
import streamlit as st
import streamlit.components.v1 as components

DATA_PATH = Path(__file__).resolve().parent / "data" / "loto7_history.json"

CAT_LEFT = (
    '<svg width="48" height="44" viewBox="0 0 80 72" fill="none" xmlns="http://www.w3.org/2000/svg">'
    '<g stroke="#d4af37" stroke-width="2" stroke-linejoin="round" stroke-linecap="round" fill="none">'
    '<polygon points="14,32 8,8 28,24"/>'
    '<polygon points="56,32 62,8 44,24"/>'
    '<ellipse cx="35" cy="46" rx="26" ry="24"/>'
    '<circle cx="27" cy="40" r="3.5"/>'
    '<path d="M43 40 Q47 38 51 40"/>'
    '<ellipse cx="35" cy="48" rx="3" ry="2"/>'
    '<path d="M30 53 Q35 59 40 53"/>'
    '<line x1="38" y1="49" x2="53" y2="46"/>'
    '<line x1="38" y1="51" x2="53" y2="53"/>'
    '<line x1="32" y1="49" x2="17" y2="46"/>'
    '<line x1="32" y1="51" x2="17" y2="53"/>'
    '</g></svg>'
)

CAT_RIGHT = (
    '<svg width="48" height="44" viewBox="0 0 80 72" fill="none" xmlns="http://www.w3.org/2000/svg">'
    '<g stroke="#d4af37" stroke-width="2" stroke-linejoin="round" stroke-linecap="round" fill="none">'
    '<polygon points="20,32 14,8 32,24"/>'
    '<polygon points="60,32 66,8 48,24"/>'
    '<ellipse cx="40" cy="46" rx="26" ry="24"/>'
    '<path d="M28 40 Q32 37 36 40"/>'
    '<path d="M44 40 Q48 37 52 40"/>'
    '<ellipse cx="40" cy="48" rx="3" ry="2"/>'
    '<path d="M35 53 Q40 59 45 53"/>'
    '<line x1="43" y1="49" x2="58" y2="46"/>'
    '<line x1="43" y1="51" x2="58" y2="53"/>'
    '<line x1="37" y1="49" x2="22" y2="46"/>'
    '<line x1="37" y1="51" x2="22" y2="53"/>'
    '</g></svg>'
)

st.set_page_config(page_title="LOTO 7", page_icon="🃏", layout="centered")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@700;900&family=Oswald:wght@400;600&display=swap');

html, body, [class*="css"] {
    background-color: #0a0f0a !important;
    color: #f0e6c8 !important;
    font-family: 'Oswald', sans-serif;
    font-size: 13px !important;
}
.stApp {
    background: radial-gradient(ellipse at 50% 0%, #132013 0%, #0a0f0a 55%) !important;
}
.block-container {
    max-width: 680px !important;
    padding-top: 0.5rem !important;
    padding-bottom: 1.2rem !important;
    padding-left: 0.8rem !important;
    padding-right: 0.8rem !important;
}
header[data-testid="stHeader"] { height: 0 !important; min-height: 0 !important; }

.title-area {
    text-align: center;
    padding: 0 0 0.6rem;
    border-bottom: 1px solid #d4af37;
    margin-bottom: 0.6rem;
}
.cat-header {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 10px;
}
.title-area h1 {
    font-family: 'Playfair Display', serif;
    color: #d4af37;
    font-size: 26px !important;
    letter-spacing: 0.14em;
    margin: 0;
    line-height: 1.1;
}
.title-area p {
    color: #8a7a50;
    font-size: 12px !important;
    letter-spacing: 0.14em;
    margin: 0.25rem 0 0;
}

.note-box {
    background: #0e140e;
    border: 1px solid #2a332a;
    border-radius: 8px;
    padding: 8px 12px;
    color: #b8b094;
    font-size: 13px !important;
    line-height: 1.5;
    margin-bottom: 10px;
}

/* 1ページ目：大きな丸ボタン＋広いクリック判定 */
div[data-testid="stCheckbox"] {
    position: relative !important;
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
    width: 62px !important;
    height: 62px !important;
    border-radius: 50% !important;
    background: #141a14 !important;
    border: 2px solid #353a2a !important;
    margin: 4px auto !important;
    padding: 0 !important;
    transition: transform 0.08s ease, border-color 0.12s ease;
}
div[data-testid="stCheckbox"]:hover {
    border-color: #d4af37 !important;
    transform: scale(1.04);
}
div[data-testid="stCheckbox"]:has(input:checked) {
    background: radial-gradient(circle at 38% 35%, #f0c845, #c8920a) !important;
    border-color: #f5d76e !important;
}
div[data-testid="stCheckbox"] label {
    position: relative !important;
    z-index: 1 !important;
    pointer-events: none !important;
    font-size: 18px !important;
    font-weight: 700 !important;
    color: #b8ad8a !important;
    margin: 0 !important;
    padding: 0 !important;
}
div[data-testid="stCheckbox"]:has(input:checked) label {
    color: #1a0800 !important;
}
div[data-testid="stCheckbox"] svg { display: none !important; }
div[data-testid="stCheckbox"] > label > div:first-child {
    position: static !important;
}
div[data-testid="stCheckbox"] input[type="checkbox"] {
    position: absolute !important;
    inset: -6px !important;
    width: calc(100% + 12px) !important;
    height: calc(100% + 12px) !important;
    opacity: 0 !important;
    cursor: pointer !important;
    z-index: 3 !important;
    margin: 0 !important;
}

/* 2ページ目：出目表 */
.loto-table-wrap {
    overflow-x: auto;
    max-height: 68vh;
    border: 1px solid #2a332a;
    border-radius: 8px;
    background: #0b100b;
}
table.loto-grid {
    width: 100%;
    border-collapse: collapse;
    font-size: 12px !important;
    white-space: nowrap;
}
table.loto-grid th, table.loto-grid td {
    border: 1px solid #1d261d;
    padding: 3px 4px;
    text-align: center;
    font-size: 12px !important;
}
table.loto-grid th {
    background: #142014;
    color: #d4af37;
    position: sticky;
    top: 0;
    z-index: 1;
}
td.hit-main { background: #d4af37; color: #100900; font-weight: 700; }
td.hit-slide { background: #2f6f4e; color: #f0fff6; font-weight: 700; }
td.hit-consec { background: #9c3b2b; color: #fff5f2; font-weight: 700; }

.result-wrapper {
    background: #0d120d;
    border: 1px solid #2a332a;
    border-radius: 10px;
    padding: 12px;
    text-align: center;
    margin-top: 10px;
    font-size: 13px !important;
}
.result-ball {
    width: 46px;
    height: 46px;
    border-radius: 50%;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    font-weight: 900;
    font-size: 15px !important;
    margin: 0 4px;
}
.rank-ball-mini {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 26px;
    height: 26px;
    border-radius: 50%;
    background: radial-gradient(circle at 38% 35%, #f0c845, #c8920a);
    color: #1a0800;
    font-weight: 900;
    font-size: 12px !important;
}
footer, #MainMenu { display: none !important; }
</style>
""", unsafe_allow_html=True)


@st.cache_data(show_spinner=False)
def load_history(_mtime: float) -> dict[int, list[int]]:
    # _mtime をキーにすることで、update_data.py でJSONが更新されたら
    # アプリを再起動しなくても新しい回が反映される。
    if not DATA_PATH.exists():
        return {}
    raw = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    return {int(k): sorted(int(x) for x in v) for k, v in raw.items()}


history = load_history(DATA_PATH.stat().st_mtime if DATA_PATH.exists() else 0.0)
all_rounds = sorted(history.keys(), reverse=True)

if "result" not in st.session_state:
    st.session_state.result = None
if "scroll_to_result" not in st.session_state:
    st.session_state.scroll_to_result = False

st.markdown(
    "<div class='title-area'><div class='cat-header'>"
    + CAT_LEFT + "<h1>LOTO 7</h1>" + CAT_RIGHT
    + "</div><p>PICK YOUR NUMBERS · DRAW 7 · FEEL THE LUCK</p></div>",
    unsafe_allow_html=True,
)

page = st.radio(
    "ページ切替",
    ["🎰 抽選シミュレーター", "📊 出目表・統計"],
    horizontal=True,
    label_visibility="collapsed",
)

if page == "🎰 抽選シミュレーター":
    c1, c2 = st.columns(2)
    with c1:
        if st.button("全選択", use_container_width=True):
            for n in range(1, 38):
                st.session_state[f"n{n}"] = True
            st.session_state.result = None
            st.rerun()
    with c2:
        if st.button("全解除", use_container_width=True):
            for n in range(1, 38):
                st.session_state[f"n{n}"] = False
            st.session_state.result = None
            st.rerun()

    current_count = sum(1 for x in range(1, 38) if st.session_state.get(f"n{x}", False))
    msg = (
        f"あと <b>{7 - current_count}</b> 個以上選んでください（現在 {current_count} / 37 個）"
        if current_count < 7
        else f"✦ {current_count} 個選択中 ✦ 抽選の準備ができています！"
    )
    st.markdown(f'<div class="note-box">{msg}</div>', unsafe_allow_html=True)

    selected = []
    for row_start in range(1, 38, 7):
        row_nums = list(range(row_start, min(row_start + 7, 38)))
        is_last = row_start == 36
        cols = st.columns([1, 1, 1, 1, 3, 1, 1, 1] if is_last else 7)
        for i, n in enumerate(row_nums):
            with cols[i]:
                if st.checkbox(f"{n:02d}", key=f"n{n}"):
                    selected.append(n)
        if is_last:
            with cols[4]:
                if st.button("👇 抽選する", disabled=(len(selected) < 7), use_container_width=True):
                    st.session_state.result = sorted(random.sample(selected, 7))
                    st.session_state.scroll_to_result = True
                    st.rerun()

    if st.session_state.result:
        colors = [
            ("#c82020", "#fff"), ("#e86030", "#fff"), ("#e8c030", "#1a0800"),
            ("#30a040", "#fff"), ("#2070d0", "#fff"), ("#7830b0", "#fff"), ("#d4af37", "#1a0800"),
        ]
        balls = "".join(
            f'<span class="result-ball" style="background:{bg};color:{tc};">{num:02d}</span>'
            for (bg, tc), num in zip(colors, st.session_state.result)
        )
        st.markdown(
            f'<div class="result-wrapper"><div>◆ WINNING NUMBERS ◆</div><div style="margin-top:8px;">{balls}</div></div>',
            unsafe_allow_html=True,
        )
        if st.session_state.scroll_to_result:
            st.session_state.scroll_to_result = False
            components.html(
                "<script>window.parent.document.querySelector('[data-testid=\"stAppViewContainer\"]').scrollTo({top:99999,behavior:'smooth'});</script>",
                height=0,
            )

else:
    if not all_rounds:
        st.error("data/loto7_history.json が見つかりません。先に `python update_data.py` を実行してください。")
        st.stop()

    latest_round = all_rounds[0]
    oldest_round = all_rounds[-1]
    total_available = len(all_rounds)
    missing_count = (latest_round - oldest_round + 1) - total_available

    # 集計範囲（初期値は全期間 = 第1回〜最新回）
    range_options = {"全期間": None, "直近100回": 100, "直近50回": 50, "直近30回": 30, "直近10回": 10}
    range_label = st.radio(
        "集計範囲", list(range_options), horizontal=True, label_visibility="collapsed"
    )
    span = range_options[range_label]
    rounds = all_rounds if span is None else all_rounds[:span]
    rounds = sorted(rounds, reverse=True)
    range_oldest, range_latest = rounds[-1], rounds[0]
    total = len(rounds)

    warn = f'<br>⚠ 第{oldest_round}〜{latest_round}回のうち{missing_count}回分が未取得です。`python update_data.py` を実行してください。' if missing_count else ""
    st.markdown(
        f'<div class="note-box">'
        f'現在の回は<b>{latest_round}</b>回です（保有データ: 第{oldest_round}回〜第{latest_round}回 / {total_available}回分）<br>'
        f'表示・集計中: <b>第{range_oldest}回〜第{range_latest}回（{total}回分）</b><br>'
        f'<span style="color:#d4af37;">■</span> 当選 '
        f'<span style="color:#9c3b2b;">■</span> 連続（前回一致） '
        f'<span style="color:#2f6f4e;">■</span> スライド（前回±1）'
        f'{warn}</div>',
        unsafe_allow_html=True,
    )

    # --- 出目表 ---
    header_cells = "".join(f"<th>{n:02d}</th>" for n in range(1, 38))
    body_rows = []
    for r in rounds:
        nums = history[r]
        num_set = set(nums)
        prev_set = set(history.get(r - 1, []))
        slide_set = {x + 1 for x in prev_set if x + 1 <= 37} | {x - 1 for x in prev_set if x - 1 >= 1}
        odd = sum(1 for x in nums if x % 2 == 1)
        even = 7 - odd
        cells = [
            f'<td class="{"hit-consec" if n in prev_set else ("hit-slide" if n in slide_set else "hit-main")}">{n:02d}</td>'
            if n in num_set else "<td></td>"
            for n in range(1, 38)
        ]
        body_rows.append(
            f"<tr><td>{r}</td><td>{' '.join(f'{n:02d}' for n in nums)}</td>{''.join(cells)}"
            f"<td>{odd}</td><td>{even}</td><td>{sum(nums)}</td></tr>"
        )

    # 各数字の出現回数（表のフッター）
    counter = Counter()
    for r in rounds:
        counter.update(history[r])
    footer_cells = "".join(f"<td><b>{counter[n]}</b></td>" for n in range(1, 38))
    odd_total = sum(1 for r in rounds for x in history[r] if x % 2 == 1)
    sum_avg = sum(sum(history[r]) for r in rounds) / total
    body_rows.append(
        f'<tr><td colspan="2">各数別の合計</td>{footer_cells}'
        f"<td>{odd_total}</td><td>{total * 7 - odd_total}</td><td>{sum_avg:.0f}</td></tr>"
    )

    st.markdown(
        '<div class="loto-table-wrap"><table class="loto-grid"><thead><tr>'
        f'<th>回号</th><th>当選番号</th>{header_cells}<th>奇</th><th>偶</th><th>合計</th>'
        f'</tr></thead><tbody>{"".join(body_rows)}</tbody></table></div>',
        unsafe_allow_html=True,
    )

    st.divider()

    # --- 統計 ---
    stats = [
        {"num": n, "count": counter[n], "pct": counter[n] / total * 100}
        for n in range(1, 38)
    ]
    # 最後に出現してから何回空いているか（全保有データ基準）
    last_seen_gap = {}
    for n in range(1, 38):
        gap = 0
        for r in all_rounds:  # 新しい順
            if n in history[r]:
                break
            gap += 1
        last_seen_gap[n] = gap

    st.markdown(
        f'<div class="note-box">集計対象: <b>{total}回分</b>（第{range_oldest}回〜第{range_latest}回）'
        f'／ 合計の平均 <b>{sum_avg:.1f}</b>'
        f'／ 奇数の平均 <b>{odd_total / total:.2f}</b>個・偶数の平均 <b>{7 - odd_total / total:.2f}</b>個</div>',
        unsafe_allow_html=True,
    )

    def ranking(title: str, items: list[dict]) -> None:
        st.markdown(f"**{title}**")
        for idx, item in enumerate(items, start=1):
            st.markdown(
                f'<div class="result-wrapper" style="display:flex;justify-content:space-between;align-items:center;margin:4px 0;padding:6px 12px;">'
                f'<div><b>#{idx}</b> <span class="rank-ball-mini">{item["num"]:02d}</span></div>'
                f'<div>出現率 <b>{item["pct"]:.1f}%</b>（{item["count"]} / {total}回）'
                f'・{last_seen_gap[item["num"]]}回空き</div></div>',
                unsafe_allow_html=True,
            )

    ranking("よく出る数字 TOP10", sorted(stats, key=lambda x: (-x["count"], x["num"]))[:10])
    ranking("出ていない数字 BOTTOM10", sorted(stats, key=lambda x: (x["count"], x["num"]))[:10])
    ranking(
        "長く出ていない数字 TOP10",
        sorted(stats, key=lambda x: (-last_seen_gap[x["num"]], x["num"]))[:10],
    )

    # 全数字の出現回数（01〜37）
    st.markdown("**全数字の出現回数・出現率**")
    rows_html = "".join(
        f"<tr>{''.join(f'<td><span class=\"rank-ball-mini\">{s['num']:02d}</span><br>{s['count']}回<br>{s['pct']:.1f}%</td>' for s in stats[i:i + 10])}</tr>"
        for i in range(0, 37, 10)
    )
    st.markdown(
        f'<div class="loto-table-wrap" style="max-height:none;"><table class="loto-grid">'
        f"<tbody>{rows_html}</tbody></table></div>",
        unsafe_allow_html=True,
    )
