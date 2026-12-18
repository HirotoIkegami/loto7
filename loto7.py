import json
from pathlib import Path
import streamlit as st

DATA_PATH = Path("data/loto7_history.json")
history = json.loads(DATA_PATH.read_text(encoding="utf-8")) if DATA_PATH.exists() else {}
all_rounds = sorted((int(k) for k in history.keys()), reverse=True)

if not all_rounds:
    st.error("data/loto7_history.json が空です。先に update_data.py を実行してください。")
    st.stop()

latest_round = all_rounds[0]
oldest_round = all_rounds[-1]

tab_table, tab_stats = st.tabs(["研究用テーブル", "集計"])

with tab_table:
    c_start, c_span, c_bonus = st.columns([2, 2, 2])
    with c_start:
        start_round = st.number_input(
            "第", min_value=oldest_round, max_value=latest_round, value=latest_round, step=1
        )
    with c_span:
        span_count = st.number_input(
            "～ 何回前まで表示",
            min_value=1,
            max_value=len(all_rounds),
            value=min(10, len(all_rounds)),
            step=1,
        )
    with c_bonus:
        _ = st.toggle("ボーナス数字を含む場合はON", value=False, disabled=True)

    target_rounds = [r for r in all_rounds if r <= start_round][: int(span_count)]
    st.write(f"表示中: 第{target_rounds[0]}回 〜 第{target_rounds[-1]}回（{len(target_rounds)}件）")

with tab_stats:
    span_stats = st.slider(
        "集計対象（直近N回分）",
        min_value=min(10, len(all_rounds)),
        max_value=len(all_rounds),
        value=len(all_rounds),
        step=1,
    )
    st.write(f"集計件数: {span_stats}")