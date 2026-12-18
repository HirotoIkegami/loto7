def page_draw():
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
        st.markdown(
            f'<div class="note-box">あと <b>{7 - current_count}</b> 個以上選んでください（現在 {current_count} / 37 個）</div>',
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            f'<div class="note-box">✦ {current_count} 個選択中 ✦ 抽選の準備ができています！</div>',
            unsafe_allow_html=True,
        )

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
            f'<div class="result-wrapper"><div>◆ WINNING NUMBERS ◆</div><div style="margin-top:6px;">{balls}</div></div>',
            unsafe_allow_html=True,
        )
        if st.session_state.scroll_to_result:
            st.session_state.scroll_to_result = False
            components.html(
                "<script>window.parent.document.querySelector('[data-testid=\"stAppViewContainer\"]').scrollTo({top:99999,behavior:'smooth'});</script>",
                height=0,
            )


def page_analysis():
    # --- 出目表・連続/スライド ---
    st.markdown(
        f'<div class="note-box">'
        f'現在の回は<b>{latest_round}</b>回です（保存済み: 第{oldest_round}回〜第{latest_round}回 / {total_available}回分）。<br>'
        f'<span style="color:#d4af37;">■</span> 当選 '
        f'<span style="color:#9c3b2b;">■</span> 連続（前回一致） '
        f'<span style="color:#2f6f4e;">■</span> スライド（前回±1）'
        f'</div>',
        unsafe_allow_html=True,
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
        _ = st.toggle("ボーナス数字を含む場合はON", value=False, disabled=True)

    show_all = st.checkbox("全件（最新〜第1回）を表示", value=False)
    target_rounds = all_rounds if show_all else [r for r in all_rounds if r <= start_round][:span_count]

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
                cls = "hit-consec" if n in prev_set else ("hit-slide" if n in slide_set else "hit-main")
                cells.append(f'<td class="{cls}">{n:02d}</td>')
            else:
                cells.append("<td></td>")

        nums_txt = " ".join(f"{n:02d}" for n in nums)
        body_rows.append(
            f"<tr><td>{r}</td><td>{nums_txt}</td>{''.join(cells)}<td>{odd}</td><td>{even}</td><td>{total}</td></tr>"
        )

    st.markdown(
        '<div class="loto-table-wrap"><table class="loto-grid"><thead><tr>'
        f'<th>回号</th><th>当選番号</th>{header_cells}<th>奇</th><th>偶</th><th>合計</th>'
        f'</tr></thead><tbody>{"".join(body_rows)}</tbody></table></div>',
        unsafe_allow_html=True,
    )

    st.divider()

    # --- 出現率 TOP10（StreamlitInvalidMinMaxError 対策） ---
    if total_available <= 1:
        span_stats = total_available
    else:
        min_stats = 1 if total_available < 10 else 10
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

    top10 = sorted(
        [{"num": n, "count": counter[n], "pct": counter[n] / len(rounds) * 100} for n in range(1, 38)],
        key=lambda x: (-x["count"], x["num"]),
    )[:10]

    st.markdown(
        f'<div class="note-box">集計対象: <b>{len(rounds)} 回分</b>（第{rounds[-1]}回〜第{rounds[0]}回）</div>',
        unsafe_allow_html=True,
    )
    for idx, item in enumerate(top10, start=1):
        st.markdown(
            f'<div class="result-wrapper" style="display:flex;justify-content:space-between;align-items:center;margin:4px 0;padding:6px 10px;">'
            f'<div><b>#{idx}</b> <span class="rank-ball-mini">{item["num"]:02d}</span></div>'
            f'<div>出現率 <b>{item["pct"]:.1f}%</b>（{item["count"]} / {len(rounds)}回）</div></div>',
            unsafe_allow_html=True,
        )


nav = st.navigation([
    st.Page(page_draw, title="抽選シミュレーター", icon="🎰"),
    st.Page(page_analysis, title="出目表・統計", icon="📊"),
])
nav.run()