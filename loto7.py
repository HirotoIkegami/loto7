import streamlit as st
import streamlit.components.v1 as components
import random
import re
import time
import requests
from html.parser import HTMLParser
from collections import Counter
from datetime import datetime

MONTHS_BACK = 60  # 5年分（固定）

CAT_LEFT = (
    '<svg width="60" height="56" viewBox="0 0 80 72" fill="none" xmlns="http://www.w3.org/2000/svg">'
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
    '<svg width="60" height="56" viewBox="0 0 80 72" fill="none" xmlns="http://www.w3.org/2000/svg">'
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
}
.stApp {
    background: radial-gradient(ellipse at 50% 0%, #132013 0%, #0a0f0a 55%) !important;
}
.block-container {
    padding-top: 0.5rem !important;
    padding-bottom: 1rem !important;
    padding-left: 0.8rem !important;
    padding-right: 0.8rem !important;
}
header[data-testid="stHeader"] { height: 0 !important; min-height: 0 !important; }

.title-area {
    text-align: center;
    padding: 0 0 0.8rem;
    border-bottom: 1.5px solid #d4af37;
    margin-bottom: 0.8rem;
}
.cat-header {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 12px;
}
.title-area h1 {
    font-family: 'Playfair Display', serif;
    color: #d4af37;
    font-size: clamp(1.6rem, 7vw, 3rem);
    letter-spacing: 0.15em;
    text-shadow: 0 0 18px rgba(212,175,55,0.35);
    margin: 0.3rem 0 0.1rem;
    line-height: 1;
    white-space: nowrap;
}
.title-area p {
    color: #7a6530;
    font-size: clamp(0.5rem, 2vw, 0.78rem);
    letter-spacing: 0.2em;
    margin: 0.2rem 0 0;
    white-space: nowrap;
}

.stTabs [data-baseweb="tab-list"] {
    justify-content: center;
    gap: 12px;
    border-bottom: 1px solid #2a2a1a;
}
.stTabs [data-baseweb="tab"] {
    color: #8a7a50 !important;
    font-family: 'Oswald', sans-serif !important;
    letter-spacing: 0.1em;
    background-color: transparent !important;
}
.stTabs [aria-selected="true"] {
    color: #d4af37 !important;
    border-bottom-color: #d4af37 !important;
}

.status-bar {
    text-align: center;
    padding: 0.3rem;
    font-size: clamp(0.75rem, 3vw, 0.95rem);
    letter-spacing: 0.06em;
    margin: 0 0 0.3rem;
}
.status-ok   { color: #5dbf70; }
.status-warn { color: #d4af37; }
.status-err  { color: #c05050; }

.divider-gold {
    border: none;
    height: 1px;
    background: linear-gradient(to right, transparent, #d4af37, transparent);
    margin: 0.8rem 0;
}

div[data-testid="stCheckbox"] {
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
    width: clamp(36px, 11vw, 52px) !important;
    height: clamp(36px, 11vw, 52px) !important;
    border-radius: 50% !important;
    background: #141a14 !important;
    border: 2px solid #2a2a1a !important;
    margin: 2px auto !important;
    cursor: pointer !important;
    transition: all 0.15s ease !important;
    padding: 0 !important;
}
div[data-testid="stCheckbox"]:hover { border-color: #665520 !important; }
div[data-testid="stCheckbox"]:has(input:checked) {
    background: radial-gradient(circle at 38% 35%, #f0c845, #c8920a) !important;
    border-color: #e8c040 !important;
    box-shadow: 0 0 8px rgba(212,175,55,0.5) !important;
}
div[data-testid="stCheckbox"] label {
    font-family: 'Playfair Display', serif !important;
    font-size: clamp(0.65rem, 2.5vw, 1rem) !important;
    font-weight: 700 !important;
    color: #4a4a3a !important;
    cursor: pointer !important;
    padding: 0 !important;
    margin: 0 !important;
    width: 100% !important;
    text-align: center !important;
    line-height: 1 !important;
}
div[data-testid="stCheckbox"]:has(input:checked) label { color: #1a0800 !important; }
div[data-testid="stCheckbox"] label p { margin: 0 !important; text-align: center !important; }
div[data-testid="stCheckbox"] svg { display: none !important; }
div[data-testid="stCheckbox"] input[type="checkbox"] {
    position: absolute !important;
    width: clamp(36px, 11vw, 52px) !important;
    height: clamp(36px, 11vw, 52px) !important;
    opacity: 0 !important;
    cursor: pointer !important;
    margin: 0 !important;
}

[data-testid="column"] { padding-left: 2px !important; padding-right: 2px !important; }

.ctrl-btn .stButton > button {
    background: transparent !important;
    border: 1px solid #3a3a2a !important;
    color: #8a7a50 !important;
    font-size: 0.82rem !important;
    padding: 0.3rem 1rem !important;
    letter-spacing: 0.08em !important;
    box-shadow: none !important;
}
.ctrl-btn .stButton > button:hover {
    border-color: #d4af37 !important;
    color: #d4af37 !important;
}

.draw-btn-inline .stButton > button {
    background: linear-gradient(135deg, #b8860b 0%, #e8c84a 50%, #b8860b 100%) !important;
    color: #0a0800 !important;
    font-family: 'Playfair Display', serif !important;
    font-size: clamp(0.5rem, 1.8vw, 0.8rem) !important;
    font-weight: 900 !important;
    border: none !important;
    border-radius: 8px !important;
    height: clamp(36px, 11vw, 52px) !important;
    box-shadow: 0 3px 14px rgba(212,175,55,0.35) !important;
    transition: all 0.18s !important;
    padding: 2px !important;
    line-height: 1.2 !important;
    white-space: normal !important;
}
.draw-btn-inline .stButton > button:hover:not(:disabled) {
    transform: translateY(-2px) !important;
    box-shadow: 0 7px 22px rgba(212,175,55,0.55) !important;
}
.draw-btn-inline .stButton > button:disabled {
    background: #1a1a1a !important;
    color: #3a3a3a !important;
    box-shadow: none !important;
}

.result-wrapper {
    background: #0d120d;
    border: 1px solid #222;
    border-radius: 14px;
    padding: 1.2rem 0.8rem;
    text-align: center;
    margin-top: 0.8rem;
}
.result-title {
    font-family: 'Playfair Display', serif;
    color: #d4af37;
    font-size: clamp(0.85rem, 4vw, 1.4rem);
    letter-spacing: 0.15em;
    margin-bottom: 0.8rem;
}
.result-balls { display: flex; justify-content: center; flex-wrap: wrap; gap: 6px; }
.result-ball {
    width: clamp(36px, 10vw, 66px);
    height: clamp(36px, 10vw, 66px);
    border-radius: 50%;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    font-family: 'Playfair Display', serif;
    font-size: clamp(0.75rem, 3vw, 1.4rem);
    font-weight: 900;
    box-shadow: 0 5px 18px rgba(0,0,0,0.6);
}

.rank-podium { display: flex; justify-content: center; gap: 10px; margin: 1rem 0; }
.podium-card {
    flex: 1;
    background: #111811;
    border: 1px solid #3a3a2a;
    border-radius: 12px;
    padding: 0.8rem 0.4rem;
    text-align: center;
}
.podium-card.rank-1 { border-color: #d4af37; box-shadow: 0 0 15px rgba(212,175,55,0.25); }
.podium-label { font-size: 0.78rem; color: #d4af37; letter-spacing: 0.1em; margin-bottom: 0.3rem; }
.podium-num { font-family: 'Playfair Display', serif; font-size: 2rem; font-weight: 900; color: #f0e6c8; line-height: 1.1; }
.podium-pct { font-size: 0.85rem; color: #5dbf70; margin-top: 0.2rem; }
.rank-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    background: #0e140e;
    border: 1px solid #1f261f;
    border-radius: 8px;
    padding: 0.5rem 0.9rem;
    margin-bottom: 6px;
}
.rank-badge { font-family: 'Playfair Display', serif; font-weight: 700; color: #d4af37; width: 45px; }
.rank-ball-mini {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 32px;
    height: 32px;
    border-radius: 50%;
    background: radial-gradient(circle at 38% 35%, #f0c845, #c8920a);
    color: #1a0800;
    font-family: 'Playfair Display', serif;
    font-weight: 900;
    font-size: 0.95rem;
}
.rank-stat { color: #b8b094; font-size: 0.9rem; }
footer, #MainMenu { display: none !important; }
</style>
""", unsafe_allow_html=True)


class TableRowParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.in_tr = False
        self.in_cell = False
        self.rows = []
        self.current_row = []
        self.current_cell = []

    def handle_starttag(self, tag, attrs):
        if tag == "tr":
            self.in_tr = True
            self.current_row = []
        elif tag in ("td", "th") and self.in_tr:
            self.in_cell = True
            self.current_cell = []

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


def _iter_recent_yyyymm(months_back: int):
    now = datetime.now()
    y, m = now.year, now.month
    for _ in range(months_back):
        yield f"{y:04d}{m:02d}"
        m -= 1
        if m == 0:
            m = 12
            y -= 1


def _parse_draws_from_html(html: str) -> dict:
    parser = TableRowParser()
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
            if "回" in cell or "年" in cell or "月" in cell or "円" in cell or "口" in cell:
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
            draws[round_num] = nums

    return draws


@st.cache_data(ttl=86400, show_spinner=False)
def fetch_rakuten_loto7_bulk(months_back: int = MONTHS_BACK):
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/131.0.0.0 Safari/537.36"
        ),
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "ja,en-US;q=0.9,en;q=0.8",
    }

    urls = [
        "https://takarakuji.rakuten.co.jp/backnumber/loto7/lastresults/",
        "https://takarakuji.rakuten.co.jp/backnumber/loto7/",
    ] + [
        f"https://takarakuji.rakuten.co.jp/backnumber/loto7/{ym}/"
        for ym in _iter_recent_yyyymm(months_back)
    ]

    all_draws = {}
    fetched_pages = 0

    for url in urls:
        try:
            res = requests.get(url, headers=headers, timeout=8)
            if res.status_code == 200:
                res.encoding = res.apparent_encoding or "utf-8"
                parsed = _parse_draws_from_html(res.text)
                if parsed:
                    fetched_pages += 1
                    for r_num, nums in parsed.items():
                        all_draws.setdefault(r_num, nums)
        except Exception:
            pass
        time.sleep(0.15)

    if not all_draws:
        return {"error": "楽天宝くじから当せん番号データを取得できませんでした。"}

    sorted_rounds = sorted(all_draws.keys(), reverse=True)
    latest_round = sorted_rounds[0]
    latest_nums = all_draws[latest_round]
    total_draws = len(all_draws)

    counter = Counter()
    for nums in all_draws.values():
        counter.update(nums)

    ranking = []
    for num in range(1, 38):
        cnt = counter[num]
        pct = (cnt / total_draws) * 100
        ranking.append({"num": num, "count": cnt, "pct": pct})

    ranking.sort(key=lambda x: (-x["count"], x["num"]))
    return {
        "latest_round": latest_round,
        "latest_nums": latest_nums,
        "total_draws": total_draws,
        "fetched_pages": fetched_pages,
        "ranking": ranking,
    }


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

tab_draw, tab_stats = st.tabs(["🎰 抽選シミュレーター", "📊 最新結果・出現率 TOP10"])

with tab_draw:
    _, c1, c2, _ = st.columns([2, 1, 1, 2])
    with c1:
        st.markdown('<div class="ctrl-btn">', unsafe_allow_html=True)
        if st.button("全選択"):
            for n in range(1, 38):
                st.session_state[f"n{n}"] = True
            st.session_state.result = None
            st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)
    with c2:
        st.markdown('<div class="ctrl-btn">', unsafe_allow_html=True)
        if st.button("全解除"):
            for n in range(1, 38):
                st.session_state[f"n{n}"] = False
            st.session_state.result = None
            st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)

    current_count = sum(1 for x in range(1, 38) if st.session_state.get(f"n{x}", False))
    if current_count < 7:
        st.markdown(
            f'<div class="status-bar status-err">あと <b>{7 - current_count}</b> 個以上選んでください（現在 {current_count} / 37 個）</div>',
            unsafe_allow_html=True
        )
    else:
        st.markdown(
            f'<div class="status-bar status-ok">✦ {current_count} 個選択中 ✦ 抽選の準備ができています！</div>',
            unsafe_allow_html=True
        )

    selected = []
    for row_start in range(1, 38, 7):
        row_nums = list(range(row_start, min(row_start + 7, 38)))
        is_last = (row_start == 36)
        cols = st.columns([1, 1, 1, 1, 3, 1, 1, 1] if is_last else 7)
        for i, n in enumerate(row_nums):
            with cols[i]:
                val = st.checkbox(f"{n:02d}", key=f"n{n}")
                if val:
                    selected.append(n)
        if is_last:
            with cols[4]:
                count_now = len(selected)
                st.markdown('<div class="draw-btn-inline">', unsafe_allow_html=True)
                if st.button("👇 抽選する", disabled=(count_now < 7), use_container_width=True):
                    st.session_state.result = sorted(random.sample(selected, 7))
                    st.session_state.scroll_to_result = True
                    st.rerun()
                st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<hr class="divider-gold">', unsafe_allow_html=True)

    if st.session_state.result:
        colors = [
            ("linear-gradient(135deg,#c82020,#8a0a0a)", "#fff"),
            ("linear-gradient(135deg,#e86030,#a03010)", "#fff"),
            ("linear-gradient(135deg,#e8c030,#a07808)", "#1a0800"),
            ("linear-gradient(135deg,#30a040,#186020)", "#fff"),
            ("linear-gradient(135deg,#2070d0,#0a3890)", "#fff"),
            ("linear-gradient(135deg,#7830b0,#420878)", "#fff"),
            ("linear-gradient(135deg,#d4af37,#886010)", "#1a0800"),
        ]
        balls = "".join(
            f'<span class="result-ball" style="background:{bg};color:{tc};">{num:02d}</span>'
            for (bg, tc), num in zip(colors, st.session_state.result)
        )
        nums_str = "  ·  ".join(f"{n:02d}" for n in st.session_state.result)
        st.markdown(
            f'<div class="result-wrapper" id="result-anchor">'
            f'<div class="result-title">◆ WINNING NUMBERS ◆</div>'
            f'<div class="result-balls">{balls}</div>'
            f'<div style="margin-top:0.8rem;color:#7a6530;letter-spacing:0.15em;font-size:clamp(0.65rem,2.5vw,0.82rem);">{nums_str}</div>'
            f'</div>',
            unsafe_allow_html=True
        )
        if st.session_state.scroll_to_result:
            st.session_state.scroll_to_result = False
            components.html("""
            <script>
            window.parent.document.querySelector('[data-testid="stAppViewContainer"]').scrollTo({
                top: 99999, behavior: 'smooth'
            });
            </script>
            """, height=0)

with tab_stats:
    col_info, col_ref = st.columns([3, 1])
    with col_ref:
        st.markdown('<div class="ctrl-btn">', unsafe_allow_html=True)
        if st.button("🔄 更新", use_container_width=True):
            fetch_rakuten_loto7_bulk.clear()
            st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)

    with st.spinner(f"楽天宝くじから最大{MONTHS_BACK // 12}年分（{MONTHS_BACK}ヶ月分）のデータを収集中..."):
        stats = fetch_rakuten_loto7_bulk(MONTHS_BACK)

    if not stats or "error" in stats:
        err_msg = stats.get("error", "不明なエラー") if isinstance(stats, dict) else "不明なエラー"
        st.error(f"データの取得に失敗しました: {err_msg}")
    else:
        with col_info:
            st.markdown(
                f'<div style="color:#8a7a50;font-size:0.85rem;padding-top:0.3rem;">'
                f'集計対象: <b>{stats["total_draws"]} 回分</b>（最大{MONTHS_BACK // 12}年分 / {stats["fetched_pages"]} ページ取得 / 最新: <b>第{stats["latest_round"]}回</b>）'
                f'</div>',
                unsafe_allow_html=True
            )

        latest_balls = "".join(
            f'<span class="rank-ball-mini" style="margin:0 3px;">{n:02d}</span>'
            for n in stats["latest_nums"]
        )
        st.markdown(
            f'<div class="result-wrapper" style="padding:0.8rem;margin-top:0.4rem;">'
            f'<div style="color:#d4af37;font-size:0.85rem;letter-spacing:0.12em;margin-bottom:0.5rem;">'
            f'LATEST DRAW · 第{stats["latest_round"]}回 本数字</div>'
            f'<div>{latest_balls}</div></div>',
            unsafe_allow_html=True
        )

        st.markdown('<hr class="divider-gold">', unsafe_allow_html=True)
        st.markdown(
            '<div class="result-title" style="text-align:center;margin-bottom:0.2rem;">'
            '◆ 出現率ランキング TOP 10 ◆</div>',
            unsafe_allow_html=True
        )

        top10 = stats["ranking"][:10]
        medals = ["👑 1st", "🥈 2nd", "🥉 3rd"]
        podium_cards = []
        for idx in range(3):
            item = top10[idx]
            card_cls = "podium-card rank-1" if idx == 0 else "podium-card"
            podium_cards.append(
                f'<div class="{card_cls}">'
                f'<div class="podium-label">{medals[idx]}</div>'
                f'<div class="podium-num">{item["num"]:02d}</div>'
                f'<div class="podium-pct">{item["pct"]:.1f}% '
                f'<span style="font-size:0.72rem;color:#8a7a50;">({item["count"]}回)</span></div></div>'
            )
        st.markdown(
            '<div class="rank-podium">' + "".join(podium_cards) + '</div>',
            unsafe_allow_html=True
        )

        rows_html = "".join(
            f'<div class="rank-row">'
            f'<div style="display:flex;align-items:center;gap:12px;">'
            f'<span class="rank-badge">#{idx}</span>'
            f'<span class="rank-ball-mini">{item["num"]:02d}</span></div>'
            f'<div class="rank-stat">出現率 <b style="color:#5dbf70;font-size:1.05rem;">{item["pct"]:.1f}%</b>'
            f'<span style="color:#7a6530;font-size:0.8rem;margin-left:6px;">（{item["count"]} / {stats["total_draws"]}回）</span></div></div>'
            for idx, item in enumerate(top10, start=1)
        )
        st.markdown(rows_html, unsafe_allow_html=True)

st.markdown(
    '<div style="text-align:center;color:#2a2a1a;font-size:0.7rem;letter-spacing:0.15em;padding:1rem 0 0.5rem;">'
    'FOR ENTERTAINMENT PURPOSES ONLY</div>',
    unsafe_allow_html=True
)