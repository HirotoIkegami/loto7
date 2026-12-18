import random
from collections import Counter
import streamlit as st
import streamlit.components.v1 as components

from loto7_data import DATA_PATH, fetch_missing, load_history, save_history

CAT_LEFT = (
    '<svg width="56" height="50" viewBox="0 0 80 72" fill="none" xmlns="http://www.w3.org/2000/svg">'
    '<g stroke="#C98A5E" stroke-width="2.5" stroke-linejoin="round" stroke-linecap="round" fill="none">'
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
    '<svg width="56" height="50" viewBox="0 0 80 72" fill="none" xmlns="http://www.w3.org/2000/svg">'
    '<g stroke="#C98A5E" stroke-width="2.5" stroke-linejoin="round" stroke-linecap="round" fill="none">'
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
@import url('https://fonts.googleapis.com/css2?family=M+PLUS+Rounded+1c:wght@500;700;800&family=Noto+Sans+JP:wght@400;500;700&display=swap');

html, body, [class*="css"] {
    color: #4B4036 !important;
    font-family: 'Noto Sans JP', sans-serif;
    font-size: 14px !important;
}
.stApp {
    background:
        radial-gradient(ellipse 70% 45% at 15% 0%, #FDEBD7 0%, transparent 60%),
        radial-gradient(ellipse 70% 45% at 90% 0%, #E3F0E4 0%, transparent 60%),
        linear-gradient(180deg, #FFF9F0 0%, #FDF3E7 100%) !important;
    background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='140' height='140' viewBox='0 0 140 140'%3E%3Cg fill='%23E8B98A' fill-opacity='0.13'%3E%3Cellipse cx='35' cy='48' rx='13' ry='10'/%3E%3Cellipse cx='18' cy='34' rx='6' ry='8' transform='rotate(-20 18 34)'/%3E%3Cellipse cx='32' cy='28' rx='6' ry='8'/%3E%3Cellipse cx='47' cy='34' rx='6' ry='8' transform='rotate(20 47 34)'/%3E%3Cellipse cx='105' cy='112' rx='13' ry='10'/%3E%3Cellipse cx='88' cy='98' rx='6' ry='8' transform='rotate(-20 88 98)'/%3E%3Cellipse cx='102' cy='92' rx='6' ry='8'/%3E%3Cellipse cx='117' cy='98' rx='6' ry='8' transform='rotate(20 117 98)'/%3E%3C/g%3E%3C/svg%3E") !important;
    background-size: 140px 140px !important;
}
.block-container {
    max-width: 720px !important;
    padding-top: 1rem !important;
    padding-bottom: 1.6rem !important;
    padding-left: 1rem !important;
    padding-right: 1rem !important;
}
header[data-testid="stHeader"] { height: 0 !important; min-height: 0 !important; }
footer, #MainMenu { display: none !important; }

/* タイトル */
.title-area {
    text-align: center;
    background: rgba(255, 254, 250, 0.85);
    border: 1px solid #F0E2D0;
    border-radius: 24px;
    box-shadow: 0 6px 24px rgba(180, 140, 90, 0.12);
    padding: 16px 12px 14px;
    margin-bottom: 14px;
}
.cat-header {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 12px;
}
.title-area h1 {
    font-family: 'M PLUS Rounded 1c', sans-serif;
    font-weight: 800;
    color: #C96F4A;
    font-size: 30px !important;
    letter-spacing: 0.18em;
    margin: 0;
    line-height: 1.15;
}
.title-area p {
    color: #A08B76;
    font-size: 13px !important;
    letter-spacing: 0.08em;
    margin: 4px 0 0;
}

/* ページ切替・集計範囲のラジオ（ピル型） */
div[data-testid="stRadio"] div[role="radiogroup"] {
    gap: 8px !important;
    flex-wrap: wrap;
}
div[data-testid="stRadio"] label {
    background: #FFFEFA !important;
    border: 1.5px solid #EADBC8 !important;
    border-radius: 999px !important;
    padding: 7px 16px !important;
    cursor: pointer;
    transition: background 0.12s ease, border-color 0.12s ease;
}
div[data-testid="stRadio"] label:hover { border-color: #F2B880 !important; }
div[data-testid="stRadio"] label:has(input:checked) {
    background: #FDE8D8 !important;
    border-color: #E8836B !important;
}
div[data-testid="stRadio"] label p {
    color: #6B5B4A !important;
    font-weight: 700 !important;
    font-size: 14px !important;
}

/* 通常ボタン（全選択・全解除など） */
div[data-testid="stButton"] button {
    background: #FFFEFA !important;
    border: 1.5px solid #EADBC8 !important;
    border-radius: 999px !important;
    color: #6B5B4A !important;
    font-weight: 700 !important;
    min-height: 44px !important;
    box-shadow: 0 2px 8px rgba(180, 140, 90, 0.08);
    transition: background 0.12s ease, border-color 0.12s ease, transform 0.08s ease;
    touch-action: manipulation;
}
div[data-testid="stButton"] button:hover {
    background: #FFF3E6 !important;
    border-color: #F2B880 !important;
    color: #C96F4A !important;
}
div[data-testid="stButton"] button:active { transform: scale(0.98); }

/* 案内ボックス */
.note-box {
    background: #FFFEFA;
    border: 1px solid #F0E2D0;
    border-radius: 16px;
    box-shadow: 0 4px 16px rgba(180, 140, 90, 0.10);
    padding: 12px 16px;
    color: #6B5B4A;
    font-size: 14px !important;
    line-height: 1.65;
    margin: 10px 0 14px;
}
.note-box b { color: #C96F4A; }

/* 見出し（**...**） */
div[data-testid="stMarkdownContainer"] p strong {
    color: #5A4A3A;
    font-family: 'M PLUS Rounded 1c', sans-serif;
    font-size: 16px;
}

/* 1ページ目：数字ボタン（丸全体＋周囲までクリック判定） */
.st-key-number_grid div[data-testid="stHorizontalBlock"] { gap: 6px !important; }
.st-key-number_grid div[data-testid="column"] { padding: 0 !important; }
.st-key-number_grid button {
    position: relative !important;
    width: 100% !important;
    max-width: 84px !important;
    aspect-ratio: 1 / 1 !important;
    height: auto !important;
    min-height: 56px !important;
    margin: 5px auto !important;
    padding: 0 !important;
    border-radius: 50% !important;
    background: #FFFEFA !important;
    border: 2px solid #EADBC8 !important;
    color: #6B5B4A !important;
    box-shadow: 0 3px 10px rgba(180, 140, 90, 0.12) !important;
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
    cursor: pointer !important;
    transition: transform 0.08s ease, border-color 0.12s ease, background 0.12s ease;
    -webkit-tap-highlight-color: transparent;
    touch-action: manipulation;
}
.st-key-number_grid button::after {
    content: "" !important;
    position: absolute !important;
    inset: -8px !important;
    border-radius: 50% !important;
}
.st-key-number_grid button:hover {
    background: #FFF3E6 !important;
    border-color: #F2B880 !important;
    color: #C96F4A !important;
    transform: scale(1.06);
}
.st-key-number_grid button:active { transform: scale(0.96); }
.st-key-number_grid button p {
    font-family: 'M PLUS Rounded 1c', sans-serif;
    font-size: 19px !important;
    font-weight: 800 !important;
    line-height: 1 !important;
    margin: 0 !important;
    pointer-events: none !important;
}
/* 選択中（primary） */
.st-key-number_grid button[data-testid="stBaseButton-primary"],
.st-key-number_grid button[kind="primary"] {
    background: radial-gradient(circle at 35% 30%, #FFD9A8, #F2997A) !important;
    border-color: #F6B17A !important;
    color: #5A341F !important;
    box-shadow: 0 6px 16px rgba(242, 153, 122, 0.45) !important;
}
.st-key-number_grid button[data-testid="stBaseButton-primary"]:hover,
.st-key-number_grid button[kind="primary"]:hover { color: #5A341F !important; }
.st-key-number_grid button::before {
    content: "🐾";
    position: absolute;
    top: -4px;
    right: -2px;
    font-size: 15px;
    line-height: 1;
    opacity: 0;
    transform: rotate(18deg) scale(0.6);
    transition: opacity 0.12s ease, transform 0.12s ease;
    pointer-events: none;
    z-index: 2;
}
.st-key-number_grid button:hover::before { opacity: 0.35; transform: rotate(18deg) scale(1); }
.st-key-number_grid button[data-testid="stBaseButton-primary"]::before,
.st-key-number_grid button[kind="primary"]::before {
    opacity: 1;
    transform: rotate(18deg) scale(1.15);
}

/* 抽選ボタン */
.st-key-draw_button button {
    height: 58px !important;
    border-radius: 999px !important;
    margin-top: 12px !important;
    background: linear-gradient(90deg, #F2997A, #F2B880) !important;
    border: none !important;
    color: #FFFFFF !important;
    box-shadow: 0 8px 20px rgba(242, 153, 122, 0.45) !important;
}
.st-key-draw_button button p {
    font-family: 'M PLUS Rounded 1c', sans-serif;
    font-size: 18px !important;
    font-weight: 800 !important;
    letter-spacing: 0.06em;
}
.st-key-draw_button button:hover { filter: brightness(1.05); color: #FFFFFF !important; }
.st-key-draw_button button:disabled { opacity: 0.45 !important; box-shadow: none !important; }

/* 2ページ目：出目表 */
.loto-table-wrap {
    overflow-x: auto;
    max-height: 68vh;
    border: 1px solid #F0E2D0;
    border-radius: 16px;
    background: #FFFEFA;
    box-shadow: 0 4px 16px rgba(180, 140, 90, 0.10);
}
table.loto-grid {
    width: 100%;
    border-collapse: collapse;
    font-size: 12.5px !important;
    white-space: nowrap;
    color: #6B5B4A;
}
table.loto-grid th, table.loto-grid td {
    border: 1px solid #F1E6D8;
    padding: 4px 5px;
    text-align: center;
    font-size: 12.5px !important;
}
table.loto-grid tbody tr:nth-child(even) td { background: #FFF9F1; }
table.loto-grid th {
    background: #EAF3EA;
    color: #4E6B52;
    font-weight: 700;
    position: sticky;
    top: 0;
    z-index: 1;
}
table.loto-grid td.hit-main { background: #FBD9A0; color: #6B4A1F; font-weight: 700; }
table.loto-grid td.hit-slide { background: #CDE8D2; color: #2F5D3A; font-weight: 700; }
table.loto-grid td.hit-consec { background: #F8C4B8; color: #7A3524; font-weight: 700; }

/* 結果・ランキングカード */
.result-wrapper {
    background: #FFFEFA;
    border: 1px solid #F0E2D0;
    border-radius: 20px;
    box-shadow: 0 4px 16px rgba(180, 140, 90, 0.10);
    padding: 14px 16px;
    text-align: center;
    margin-top: 12px;
    font-size: 14px !important;
    color: #6B5B4A;
}
.result-wrapper b { color: #C96F4A; }
.result-ball {
    width: 48px;
    height: 48px;
    border-radius: 50%;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    font-family: 'M PLUS Rounded 1c', sans-serif;
    font-weight: 800;
    font-size: 16px !important;
    margin: 0 4px;
    box-shadow: 0 4px 12px rgba(180, 140, 90, 0.25);
}
.rank-ball-mini {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 30px;
    height: 30px;
    border-radius: 50%;
    background: radial-gradient(circle at 35% 30%, #FFD9A8, #F2997A);
    color: #5A341F;
    font-family: 'M PLUS Rounded 1c', sans-serif;
    font-weight: 800;
    font-size: 13px !important;
    box-shadow: 0 3px 8px rgba(242, 153, 122, 0.35);
}
.paw-trail {
    text-align: center;
    color: #D9BFA3;
    font-size: 15px;
    letter-spacing: 0.9em;
    margin: 22px 0 4px;
    opacity: 0.75;
    user-select: none;
}
</style>
""", unsafe_allow_html=True)


@st.cache_data(ttl=3600, show_spinner=False)
def load_history_auto(_mtime: float):
    """ローカルJSONを読み、不足している回を umiduki から自動取得して補う。

    デプロイ先（Streamlit Cloud等）では update_data.py を手で実行できないため、
    アプリ側で最新化する。結果は1時間キャッシュされるので、抽選日の翌日には
    新しい回が自動で増える。取得に失敗してもローカルデータで表示を続ける。
    戻り値: (履歴, エラーメッセージ or None)
    """
    try:
        local = load_history()
    except Exception:
        local = {}
    try:
        merged, added, _latest = fetch_missing(local)
    except Exception as e:  # ネットワーク・サイト仕様変更など
        return local, str(e)
    if added:
        try:
            save_history(merged)  # 書けなくても表示には影響しない
        except Exception:
            pass
    return merged, None

if "result" not in st.session_state:
    st.session_state.result = None
if "selected_numbers" not in st.session_state:
    st.session_state.selected_numbers = set()


def toggle_number(n: int) -> None:
    selected = st.session_state.selected_numbers
    if n in selected:
        selected.discard(n)
    else:
        selected.add(n)
if "scroll_to_result" not in st.session_state:
    st.session_state.scroll_to_result = False

st.markdown(
    "<div class='title-area'><div class='cat-header'>"
    + CAT_LEFT + "<h1>LOTO 7</h1>" + CAT_RIGHT
    + "</div><p>🐾 すきな数字を選んで、ゆっくり抽選 🐾</p></div>",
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
            st.session_state.selected_numbers = set(range(1, 38))
            st.session_state.result = None
            st.rerun()
    with c2:
        if st.button("全解除", use_container_width=True):
            st.session_state.selected_numbers = set()
            st.session_state.result = None
            st.rerun()

    selected = sorted(st.session_state.selected_numbers)
    current_count = len(selected)
    msg = (
        f"あと <b>{7 - current_count}</b> 個以上選んでにゃ（現在 {current_count} / 37 個）"
        if current_count < 7
        else f"🐱 {current_count} 個選択中！抽選の準備ができたにゃ 🐾"
    )
    st.markdown(f'<div class="note-box">{msg}</div>', unsafe_allow_html=True)

    with st.container(key="number_grid"):
        for row_start in range(1, 38, 7):
            cols = st.columns(7, gap="small")
            for i, n in enumerate(range(row_start, min(row_start + 7, 38))):
                with cols[i]:
                    st.button(
                        f"{n:02d}",
                        key=f"num{n:02d}",
                        type="primary" if n in st.session_state.selected_numbers else "secondary",
                        on_click=toggle_number,
                        args=(n,),
                        use_container_width=True,
                    )

    with st.container(key="draw_button"):
        if st.button("🐾 抽選するにゃ", type="primary", disabled=(current_count < 7), use_container_width=True):
            st.session_state.result = sorted(random.sample(selected, 7))
            st.session_state.scroll_to_result = True
            st.rerun()

    if st.session_state.result:
        colors = [
            ("#F8C4B8", "#7A3524"), ("#FBD9A0", "#6B4A1F"), ("#F7E7A1", "#6B5A1F"),
            ("#CDE8D2", "#2F5D3A"), ("#BCDCF2", "#2F4E6B"), ("#DCCBF2", "#4E356B"),
            ("#F6B17A", "#5A341F"),
        ]
        balls = "".join(
            f'<span class="result-ball" style="background:{bg};color:{tc};">{num:02d}</span>'
            for (bg, tc), num in zip(colors, st.session_state.result)
        )
        st.markdown(
            f'<div class="result-wrapper"><div>🐱 にゃーん！抽選結果 🐾</div><div style="margin-top:8px;">{balls}</div></div>',
            unsafe_allow_html=True,
        )
        if st.session_state.scroll_to_result:
            st.session_state.scroll_to_result = False
            components.html(
                "<script>window.parent.document.querySelector('[data-testid=\"stAppViewContainer\"]').scrollTo({top:99999,behavior:'smooth'});</script>",
                height=0,
            )

else:
    with st.spinner("🐱 当選番号を最新化してるにゃ…（初回は第1回から取得するため少し時間がかかります）"):
        history, update_error = load_history_auto(
            DATA_PATH.stat().st_mtime if DATA_PATH.exists() else 0.0
        )
    all_rounds = sorted(history.keys(), reverse=True)
    if not all_rounds:
        st.error("当選番号データを取得できませんでした。時間をおいて再読み込みしてください。")
        st.stop()
    if update_error:
        st.warning(f"最新データの取得に失敗したため、保有データのみで表示しています。（{update_error}）")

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

    warn = f'<br>⚠ 第{oldest_round}〜{latest_round}回のうち{missing_count}回分が未取得です。再読み込みで自動取得を再試行します。' if missing_count else ""
    st.markdown(
        f'<div class="note-box">'
        f'現在の回は<b>{latest_round}</b>回です（保有データ: 第{oldest_round}回〜第{latest_round}回 / {total_available}回分）<br>'
        f'表示・集計中: <b>第{range_oldest}回〜第{range_latest}回（{total}回分）</b><br>'
        f'<span style="color:#F2B880;">■</span> 当選 '
        f'<span style="color:#E8836B;">■</span> 連続（前回一致） '
        f'<span style="color:#8FB996;">■</span> スライド（前回±1）'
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

    ranking("🐾 よく出る数字 TOP10", sorted(stats, key=lambda x: (-x["count"], x["num"]))[:10])
    ranking("🐾 出ていない数字 BOTTOM10", sorted(stats, key=lambda x: (x["count"], x["num"]))[:10])
    ranking(
        "🐾 長く出ていない数字 TOP10",
        sorted(stats, key=lambda x: (-last_seen_gap[x["num"]], x["num"]))[:10],
    )

    # 全数字の出現回数（01〜37）
    st.markdown("**🐾 全数字の出現回数・出現率**")
    rows_html = "".join(
        f"<tr>{''.join(f'<td><span class=\"rank-ball-mini\">{s['num']:02d}</span><br>{s['count']}回<br>{s['pct']:.1f}%</td>' for s in stats[i:i + 10])}</tr>"
        for i in range(0, 37, 10)
    )
    st.markdown(
        f'<div class="loto-table-wrap" style="max-height:none;"><table class="loto-grid">'
        f"<tbody>{rows_html}</tbody></table></div>",
        unsafe_allow_html=True,
    )

st.markdown('<div class="paw-trail">🐾🐾🐾</div>', unsafe_allow_html=True)
