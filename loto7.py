import json
import random
from collections import Counter
from pathlib import Path
import streamlit as st
import streamlit.components.v1 as components

DATA_PATH = Path("data/loto7_history.json")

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

st.set_page_config(page_title="LOTO 7", page_icon="🃏", layout="wide")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@700;900&family=Oswald:wght@400;600&display=swap');

html, body, [class*="css"] {
    background-color: #0a0f0a !important;
    color: #f0e6c8 !important;
    font-family: 'Oswald', sans-serif;
    font-size: 12px !important;
}
.stApp {
    background: radial-gradient(ellipse at 50% 0%, #132013 0%, #0a0f0a 55%) !important;
}
.block-container {
    padding-top: 0.5rem !important;
    padding-bottom: 1rem !important;
    padding-left: 0.7rem !important;
    padding-right: 0.7rem !important;
    font-size: 12px !important;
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
    font-size: 24px !important;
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
    padding: 8px 10px;
    color: #b8b094;
    font-size: 12px !important;
    line-height: 1.5;
    margin-bottom: 8px;
}

.loto-table-wrap {
    overflow-x: auto;
    max-height: 70vh;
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
td.hit-main {
    background: #d4af37;
    color: #100900;
    font-weight: 700;
}
td.hit-slide {
    background: #2f6f4e;
    color: #f0fff6;
    font-weight: 700;
}
td.hit-consec {
    background: #9c3b2b;
    color: #fff5f2;
    font-weight: 700;
}

div[data-testid="stCheckbox"] {
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
    width: 38px !important;
    height: 38px !important;
    border-radius: 50% !important;
    background: #141a14 !important;
    border: 1.5px solid #2a2a1a !important;
    margin: 2px auto !important;
    padding: 0 !important;
}
div[data-testid="stCheckbox"]:has(input:checked) {
    background: radial-gradient(circle at 38% 35%, #f0c845, #c8920a) !important;
    border-color: #e8c040 !important;
}
div[data-testid="stCheckbox"] label {
    font-size: 12px !important;
    font-weight: 700 !important;
    color: #7a7258 !important;
    margin: 0 !important;
    padding: 0 !important;
}
div[data-testid="stCheckbox"]:has(input:checked) label { color: #1a0800 !important; }
div[data-testid="stCheckbox"] svg { display: none !important; }
div[data-testid="stCheckbox"] input[type="checkbox"] {
    position: absolute !important;
    width: 38px !important;
    height: 38px !important;
    opacity: 0 !important;
    cursor: pointer !important;
}

.result-wrapper {
    background: #0d120d;
    border: 1px solid #2a332a;
    border-radius: 10px;
    padding: 10px;
    text-align: center;
    margin-top: 8px;
    font-size: 12px !important;
}
.result-ball {
    width: 38px;
    height: 38px;
    border-radius: 50%;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    font-weight: 900;
    font-size: 12px !important;
    margin: 0 3px;
}
.rank-ball-mini {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 24px;
    height: 24px;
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
def load_history() -> dict[int, list[int]]:
    if not DATA_PATH.exists():
        return {}
    raw = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    return {int(k): sorted(int(x) for x in v) for k, v in raw.items()}


history = load_history()
all_rounds = sorted(history.keys(), reverse=True)

if not all_rounds:
    st.error("data/loto7_history.json が見つかりません。先に `python update_data.py` を実行してください。")
    st.stop()

latest_round = all_rounds[0]
oldest_round = all_rounds[-1]
total_available = len(all_rounds)

if "result" not in st.session_state:
    st.session_state.result = None
if "scroll_to_result" not in st.session_state:
    st.session_state.scroll_to_result = False

st.markdown(
    "<div class='title-area'><div class='cat-header'>"
    + CAT_LEFT + "<h1>LOTO 7</h1>" + CAT_RIGHT
    + "</div><p>PICK YOUR NUMBERS · DRAW 7 · FEEL THE LUCK</p></div>",
    unsafe_allow_html=True
)

tab_draw, tab_table, tab_stats = st.tabs([
    "🎰 抽選シミュレーター",
    "📋 出目表・連続/スライド",
    "📊 出現率 TOP10",
])

with tab_draw:
    _, c1, c2, _ = st.columns([2, 1, 1, 2])
    with c1:
        if st.button("全選択"):
            for n in range(1, 38):
                st.session_state[f"n{n}"] = True
            st.session_state.result = None
            st.rerun()
    with c2:
        if st.button("全解除"):
            for n in range(1, 38):
                st.session_state[f"n{n}"] = False
            st.session_state.result = None
            st.rerun()

    current_count = sum(1 for x in range(1, 38) if st.session_state.get(f"n{x}", False))
    if current_count < 7:
        st.markdown(f'<div class="note-box">あと <b>{7 - current_count}</b> 個以上選んでください（現在 {current_count} / 37 個）</div>', unsafe_allow_html=True)
    else:
        st.markdown(f'<div class="note-box">✦ {current_count} 個選択中 ✦ 抽選の準備ができています！</div>', unsafe_allow_html=True)

    selected = []
    for row_start in range(1, 38, 7):
        row_nums = list(range(row_start, min(row_start + 7, 38)))
        is_last = (row_start == 36)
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
        st.markdown(f'<div class="result-wrapper"><div>◆ WINNING NUMBERS ◆</div><div style="margin-top:6px;">{balls}</div></div>', unsafe_allow_html=True)
        if st.session_state.scroll_to_result:
            st.session_state.scroll_to_result = False
            components.html(
                "<script>window.parent.document.querySelector('[data-testid=\"stAppViewContainer\"]').scrollTo({top:99999,behavior:'smooth'});</script>",
                height=0,
            )

with tab_table:
    st.markdown(
        f'<div class="note-box">'
        f'現在の回は<b>{latest_round}</b>回です（保存済み: 第{oldest_round}回〜第{latest_round}回 / {total_available}回分）。<br>'
        f'下記は回別を変えるとシミュレーションが出来、研究に役立つデータを分かりやすく表示し、連続やスライドする番号が一目で分かりやすく、ロト7の速報としてもご利用下さい。また当選結果はみずほの公式サイトでもご確認ください。<br>'
        f'<span style="color:#d4af37;">■</span> 当選 '
        f'<span style="color:#9c3b2b;">■</span> 連続（前回一致） '
        f'<span style="color:#2f6f4e;">■</span> スライド（前回±1）'
        f'</div>',
        unsafe_allow_html=True
    )

    c_start, c_span, c_bonus = st.columns([2, 2, 2])
    with c_start:
        start_round = int(
            st.number_input("第", min_value=oldest_round, max_value=latest_round, value=latest_round, step=1)
        )
    with c_span:
        default_span = min(10, total_available)
        span_count = int(
            st.number_input("～ 何回前まで表示", min_value=1, max_value=max(1, total_available), value=default_span, step=1)
        )
    with c_bonus:
        _ = st.toggle(
            "ボーナス数字を含む場合はON",
            value=False,
            disabled=True,
            help="現在のデータソース（umiduki.net）は本数字7個のみ収録",
        )

    show_all = st.checkbox("全件（最新〜第1回）を表示", value=False)
    if show_all:
        target_rounds = all_rounds
    else:
        target_rounds = [r for r in all_rounds if r <= start_round][:span_count]

    header_cells = "".join(f"<th>{n:02d}</th>" for n in range(1, 38))
    body_rows = []
    for r in target_rounds:
        nums = history[r]
        num_set = set(nums)
        prev_set = set(history.get(r - 1, []))
        slide_set = {x + 1 for x in prev_set if x + 1 <= 37} | {x - 1 for x in prev_set if x - 1 >= 1}

        odd = sum(1 for x in nums if x % 2 == 1)
        even = 7 - odd
        total = sum(nums)

        cells = []
        for n in range(1, 38):
            if n in num_set:
                if n in prev_set:
                    cls = "hit-consec"
                elif n in slide_set:
                    cls = "hit-slide"
                else:
                    cls = "hit-main"
                cells.append(f'<td class="{cls}">{n:02d}</td>')
            else:
                cells.append("<td></td>")

        nums_txt = " ".join(f"{n:02d}" for n in nums)
        body_rows.append(
            f"<tr><td>{r}</td><td>{nums_txt}</td>{''.join(cells)}<td>{odd}</td><td>{even}</td><td>{total}</td></tr>"
        )

    table_html = (
        '<div class="loto-table-wrap"><table class="loto-grid"><thead><tr>'
        f'<th>回号</th><th>当選番号</th>{header_cells}<th>奇</th><th>偶</th><th>合計</th>'
        f'</tr></thead><tbody>{"".join(body_rows)}</tbody></table></div>'
    )
    st.markdown(table_html, unsafe_allow_html=True)

with tab_stats:
    if total_available <= 1:
        span_stats = total_available
        st.info(f"集計対象: {total_available} 回分")
    else:
        min_stats = min(10, total_available)
        span_stats = st.slider(
            "集計対象（直近N回分）",
            min_value=min_stats,
            max_value=total_available,
            value=total_available,
            step=1,
        )

    rounds = all_rounds[:span_stats]
    counter = Counter()
    for r in rounds:
        counter.update(history[r])

    ranking = sorted(
        [{"num": n, "count": counter[n], "pct": counter[n] / len(rounds) * 100} for n in range(1, 38)],
        key=lambda x: (-x["count"], x["num"]),
    )
    top10 = ranking[:10]

    st.markdown(
        f'<div class="note-box">集計対象: <b>{len(rounds)} 回分</b>（第{rounds[-1]}回〜第{rounds[0]}回）</div>',
        unsafe_allow_html=True
    )
    for idx, item in enumerate(top10, start=1):
        st.markdown(
            f'<div class="result-wrapper" style="display:flex;justify-content:space-between;align-items:center;margin:4px 0;padding:6px 10px;">'
            f'<div><b>#{idx}</b> <span class="rank-ball-mini">{item["num"]:02d}</span></div>'
            f'<div>出現率 <b>{item["pct"]:.1f}%</b>（{item["count"]} / {len(rounds)}回）</div></div>',
            unsafe_allow_html=True
        )