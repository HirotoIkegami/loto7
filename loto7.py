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
        _ = st.toggle(
            "ボーナス数字を含む場合はON",
            value=False,
            disabled=True,
            help="現在のデータソース（umiduki.net）は本数字7個のみ収録",
        )

    if st.button("全件（最新〜第1回）を表示"):
        start_round = latest_round
        span_count = len(all_rounds)