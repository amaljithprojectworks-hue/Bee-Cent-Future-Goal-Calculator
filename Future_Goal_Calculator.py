import base64
from pathlib import Path
import pandas as pd
import streamlit as st


def bee_cent_future_goal_calculator(logo_filename: str = "bee_cent_logo.png"):
    """All-in-one Bee Cent Future Goal Calculator with reliable logo loading and bold headers."""

    # ---------- Helper functions ----------
    def format_inr(value: float) -> str:
        if pd.isna(value) or value == 0:
            return "₹0"
        is_neg = value < 0
        num_str = str(int(round(abs(value))))
        if len(num_str) <= 3:
            formatted = num_str
        else:
            last_three = num_str[-3:]
            rest = num_str[:-3]
            groups = []
            while len(rest) > 2:
                groups.insert(0, rest[-2:])
                rest = rest[:-2]
            if rest:
                groups.insert(0, rest)
            formatted = ",".join(groups) + "," + last_three
        return f"-₹{formatted}" if is_neg else f"₹{formatted}"

    def calculate_required_sip(target_fv: float, current_corpus: float, corpus_return_pct: float,
                               sip_return_pct: float, years: float) -> float:
        """Beginning-of-month (annuity due) monthly SIP calculation."""
        if target_fv <= 0 or years <= 0:
            return 0.0
        fv_existing = current_corpus * ((1 + corpus_return_pct / 100) ** years)
        shortfall = max(0.0, target_fv - fv_existing)
        if shortfall == 0:
            return 0.0

        months = int(round(years * 12))
        r = (sip_return_pct / 100) / 12
        if r == 0:
            return shortfall / months
        annuity_due_factor = (((1 + r) ** months - 1) / r) * (1 + r)
        return shortfall / annuity_due_factor

    def calculate_projected_corpus(chosen_sip: float, current_corpus: float, corpus_return_pct: float,
                                   sip_return_pct: float, years: float) -> float:
        if years <= 0:
            return max(0.0, current_corpus)
        fv_existing = current_corpus * ((1 + corpus_return_pct / 100) ** years)
        if chosen_sip <= 0:
            return fv_existing

        months = int(round(years * 12))
        r = (sip_return_pct / 100) / 12
        if r == 0:
            fv_sip = chosen_sip * months
        else:
            fv_sip = chosen_sip * (((1 + r) ** months - 1) / r) * (1 + r)
        return fv_existing + fv_sip

    # ---------- Robust Logo Loader ----------
    def load_logo_b64() -> tuple[str | None, str]:
        script_dir = Path(__file__).resolve().parent
        candidates = [
            script_dir / logo_filename,
            script_dir / "bee_cent_logo.png",
            script_dir / "bee_cent_logo.jpg",
            script_dir / "bee_cent_logo.jpeg",
            Path(logo_filename),
        ]
        for p in candidates:
            if p.exists() and p.is_file():
                ext = p.suffix.lower().lstrip(".")
                mime = "jpeg" if ext in ("jpg", "jpeg") else "png"
                return base64.b64encode(p.read_bytes()).decode("utf-8"), mime
        return None, "png"

    logo_b64, logo_mime = load_logo_b64()

    # Fallback uploader if the image file isn't in the folder yet
    if logo_b64 is None:
        uploaded = st.sidebar.file_uploader(
            "Upload Bee Cent Logo (optional)",
            type=["png", "jpg", "jpeg"],
            help="Or save your logo as 'bee_cent_logo.png' in the same folder as this script.",
        )
        if uploaded is not None:
            ext = Path(uploaded.name).suffix.lower().lstrip(".")
            logo_mime = "jpeg" if ext in ("jpg", "jpeg") else "png"
            logo_b64 = base64.b64encode(uploaded.getvalue()).decode("utf-8")

    if logo_b64:
        logo_html = f'<img src="data:image/{logo_mime};base64,{logo_b64}" class="bc-logo" alt="Bee Cent Logo">'
    else:
        logo_html = '<div class="bc-logo-missing">Save <b>bee_cent_logo.png</b> next to this .py file<br>or upload it in the left sidebar</div>'

    # ---------- Black & Gold Theme + Bold Table Styles ----------
    st.markdown(
        """
        <style>
        .stApp {
            background: linear-gradient(180deg, #faf8f5 0%, #f3efe6 100%);
        }
        h1, h2, h3, h4, .stMarkdown strong, .bc-section-title, .bc-section-alt {
            font-weight: 800 !important;
        }
        /* Bold column headers in Streamlit editors/tables */
        [data-testid="stDataFrameResizable"] th,
        [data-testid="stDataFrame"] th,
        .glideDataEditor th {
            font-weight: 900 !important;
        }
        /* Header banner */
        .bc-header-wrapper {
            background: linear-gradient(135deg, #0d0d0d 0%, #1f1f1f 65%, #2b2416 100%);
            border: 2px solid #d4a017;
            border-radius: 16px;
            padding: 1.25rem 1.8rem;
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 1.5rem;
            box-shadow: 0 10px 26px rgba(13, 13, 13, 0.28);
            margin-bottom: 1.4rem;
            flex-wrap: wrap;
        }
        .bc-logo-box {
            background: #ffffff;
            padding: 0.55rem 0.95rem;
            border-radius: 12px;
            border: 2px solid #e5b82a;
            box-shadow: 0 4px 12px rgba(212, 160, 23, 0.25);
            display: flex;
            align-items: center;
            justify-content: center;
        }
        .bc-logo {
            max-height: 76px;
            width: auto;
            display: block;
        }
        .bc-logo-missing {
            color: #1f1f1f;
            font-size: 0.8rem;
            text-align: center;
            padding: 0.35rem 0.65rem;
        }
        .bc-title-box {
            flex: 1;
            min-width: 260px;
        }
        .bc-title-box h1 {
            margin: 0;
            font-size: 2.05rem;
            font-weight: 900 !important;
            letter-spacing: 0.4px;
            background: linear-gradient(90deg, #f5c542 0%, #d4a017 50%, #ffdf73 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            text-transform: uppercase;
        }
        .bc-title-box p {
            margin: 0.35rem 0 0 0;
            color: #f3f4f6;
            font-size: 0.95rem;
            font-weight: 600;
        }
        .bc-section-title {
            background: linear-gradient(90deg, #111111 0%, #2a2415 100%);
            color: #ffd54f;
            border-left: 6px solid #d4a017;
            padding: 0.6rem 1rem;
            border-radius: 8px;
            font-weight: 800;
            letter-spacing: 0.3px;
            margin: 1.2rem 0 0.6rem 0;
        }
        .bc-section-alt {
            background: linear-gradient(90deg, #1a1a1a 0%, #3a2d12 100%);
            color: #ffe082;
            border-left: 6px solid #f5c542;
            padding: 0.6rem 1rem;
            border-radius: 8px;
            font-weight: 800;
            letter-spacing: 0.3px;
            margin: 1.5rem 0 0.6rem 0;
        }
        .bc-card {
            background: #ffffff;
            border-left: 6px solid #d4a017;
            border-top: 1px solid #ead9a4;
            border-right: 1px solid #ead9a4;
            border-bottom: 1px solid #ead9a4;
            border-radius: 10px;
            padding: 0.9rem 1.1rem;
            box-shadow: 0 4px 12px rgba(20, 20, 20, 0.08);
            margin-bottom: 1rem;
        }
        .bc-card-cream {
            border-left-color: #1a1a1a;
            background: linear-gradient(135deg, #fffdf7 0%, #f5eed9 100%);
        }
        .bc-card-gold {
            border-left-color: #c69214;
            background: linear-gradient(135deg, #fffdf5 0%, #f9efc8 100%);
        }
        .bc-card-dark {
            border-left-color: #b8860b;
            background: linear-gradient(135deg, #1a1a1a 0%, #2d2616 100%);
        }
        .bc-label {
            font-size: 0.8rem;
            color: #5c4b1f;
            font-weight: 800;
            text-transform: uppercase;
        }
        .bc-value {
            font-size: 1.45rem;
            color: #111111;
            font-weight: 900;
            margin-top: 0.15rem;
        }
        .bc-card-dark .bc-label { color: #f5c542; }
        .bc-card-dark .bc-value { color: #ffffff; }

        /* Custom HTML Table with guaranteed BOLD headers */
        .bc-table-wrap {
            overflow-x: auto;
            border-radius: 10px;
            box-shadow: 0 4px 14px rgba(15, 15, 15, 0.08);
            margin-bottom: 1rem;
        }
        table.bc-table {
            width: 100%;
            border-collapse: collapse;
            font-size: 0.9rem;
            background: #ffffff;
        }
        table.bc-table thead th {
            background: linear-gradient(180deg, #1a1a1a 0%, #2d2412 100%);
            color: #ffd54f;
            font-weight: 900 !important;
            text-align: left;
            padding: 0.7rem 0.8rem;
            border-bottom: 2px solid #d4a017;
            white-space: nowrap;
        }
        table.bc-table tbody td {
            padding: 0.55rem 0.8rem;
            border-bottom: 1px solid #ece6d8;
            color: #111827;
            white-space: nowrap;
        }
        table.bc-table tbody tr:hover {
            background-color: #faf6eb;
        }
        table.bc-table tbody td.col-fv {
            background-color: #fef3c7;
            color: #78350f;
            font-weight: 700;
        }
        table.bc-table tbody td.col-sip {
            background-color: #fde68a;
            color: #111111;
            font-weight: 800;
        }
        table.bc-table tbody td.prog-green {
            background-color: #bbf7d0;
            color: #166534;
            font-weight: 800;
        }
        table.bc-table tbody td.prog-amber {
            background-color: #fde68a;
            color: #92400e;
            font-weight: 800;
        }
        table.bc-table tbody td.prog-red {
            background-color: #fecdd3;
            color: #9f1239;
            font-weight: 800;
        }
        table.bc-table tbody tr.total-row td {
            background: #111111 !important;
            color: #ffd54f !important;
            font-weight: 900 !important;
            border-top: 2px solid #d4a017;
        }
        </style>
        """
        + f"""
        <div class="bc-header-wrapper">
            <div class="bc-logo-box">{logo_html}</div>
            <div class="bc-title-box">
                <h1>Bee Cent Future Goal Calculator</h1>
                <p>INSURANCE &nbsp;|&nbsp; INVESTMENTS &nbsp;|&nbsp; WEALTH — Edit any cell below to automatically calculate Target FV, Required SIP, and Progress.</p>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # ---------- Default Data ----------
    if "bc_main_inputs" not in st.session_state:
        st.session_state.bc_main_inputs = pd.DataFrame([
            {"Goal": "Retirement", "Present Value (₹)": 15000000.0, "Years": 30, "Inflation (%)": 6.0, "Return (%)": 12.0, "Current Corpus (₹)": 0.0, "Corpus Return (%)": 6.5},
            {"Goal": "House down payment", "Present Value (₹)": 1000000.0, "Years": 10, "Inflation (%)": 6.0, "Return (%)": 12.0, "Current Corpus (₹)": 0.0, "Corpus Return (%)": 8.0},
            {"Goal": "Child education", "Present Value (₹)": 1000000.0, "Years": 20, "Inflation (%)": 6.0, "Return (%)": 12.0, "Current Corpus (₹)": 0.0, "Corpus Return (%)": 10.0},
        ] + [
            {"Goal": f"Goal Misc {i}", "Present Value (₹)": 0.0, "Years": 0, "Inflation (%)": 6.0, "Return (%)": 12.0, "Current Corpus (₹)": 0.0, "Corpus Return (%)": 8.0}
            for i in range(1, 9)
        ])

    if "bc_chosen_sips" not in st.session_state:
        st.session_state.bc_chosen_sips = pd.DataFrame([
            {"Goal": "Retirement", "Chosen SIP / month (₹)": 15000.0},
            {"Goal": "House down payment", "Chosen SIP / month (₹)": 5000.0},
            {"Goal": "Child education", "Chosen SIP / month (₹)": 0.0},
        ] + [
            {"Goal": f"Goal Misc {i}", "Chosen SIP / month (₹)": 0.0}
            for i in range(1, 9)
        ])

    # ---------- Table 1: Editable Goal Inputs ----------
    st.markdown('<div class="bc-section-title">1. PLAN YOUR FUTURE GOALS (EDITABLE INPUTS)</div>', unsafe_allow_html=True)

    edited_inputs = st.data_editor(
        st.session_state.bc_main_inputs,
        num_rows="dynamic",
        use_container_width=True,
        hide_index=True,
        column_config={
            "Goal": st.column_config.TextColumn("Goal", width="medium"),
            "Present Value (₹)": st.column_config.NumberColumn("Present Value (₹ today)", min_value=0.0, step=50000.0, format="₹%.0f"),
            "Years": st.column_config.NumberColumn("Years", min_value=0, max_value=80, step=1),
            "Inflation (%)": st.column_config.NumberColumn("Inflation (annual %)", min_value=0.0, max_value=30.0, step=0.1, format="%.1f%%"),
            "Return (%)": st.column_config.NumberColumn("Return (annual %)", min_value=0.0, max_value=50.0, step=0.1, format="%.1f%%"),
            "Current Corpus (₹)": st.column_config.NumberColumn("Current Corpus (₹)", min_value=0.0, step=25000.0, format="₹%.0f"),
            "Corpus Return (%)": st.column_config.NumberColumn("Expected Return % on Corpus", min_value=0.0, max_value=30.0, step=0.1, format="%.2f%%"),
        },
        key="bc_editor_main",
    )

    # Calculate Target FV & Required SIP
    calc_rows = []
    for _, row in edited_inputs.iterrows():
        pv = float(row["Present Value (₹)"] or 0)
        yrs = float(row["Years"] or 0)
        inf = float(row["Inflation (%)"] or 0)
        ret = float(row["Return (%)"] or 0)
        corp = float(row["Current Corpus (₹)"] or 0)
        corp_ret = float(row["Corpus Return (%)"] or 0)

        target_fv = pv * ((1 + inf / 100) ** yrs) if (pv > 0 and yrs > 0) else 0.0
        req_sip = calculate_required_sip(target_fv, corp, corp_ret, ret, yrs)

        calc_rows.append({
            "Goal": row["Goal"] or "",
            "Present Value (₹)": pv,
            "Years": int(yrs),
            "Inflation (%)": inf,
            "Return (%)": ret,
            "Target Future Value (₹)": target_fv,
            "Current Corpus (₹)": corp,
            "Corpus Return (%)": corp_ret,
            "Required SIP / month (₹)": req_sip,
        })

    results_df = pd.DataFrame(calc_rows)
    total_target_fv = results_df["Target Future Value (₹)"].sum()
    total_req_sip = results_df["Required SIP / month (₹)"].sum()

    # Keep Table 2 aligned with Table 1 goals
    existing_sips = dict(zip(st.session_state.bc_chosen_sips["Goal"], st.session_state.bc_chosen_sips["Chosen SIP / month (₹)"]))
    aligned_sips = pd.DataFrame([
        {"Goal": g, "Chosen SIP / month (₹)": float(existing_sips.get(g, 0.0))}
        for g in results_df["Goal"]
    ])

    # ---------- KPI Cards Row ----------
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(f'<div class="bc-card"><div class="bc-label">Total Target Future Value</div><div class="bc-value">{format_inr(total_target_fv)}</div></div>', unsafe_allow_html=True)
    with c2:
        st.markdown(f'<div class="bc-card bc-card-cream"><div class="bc-label">Total Required SIP / Mo</div><div class="bc-value">{format_inr(total_req_sip)}</div></div>', unsafe_allow_html=True)

    # ---------- Table 1: Calculated Results (Bold HTML Table) ----------
    st.markdown("**CALCULATED TARGET FUTURE VALUE & REQUIRED SIP**")
    rows_html_1 = ""
    for _, r in results_df.iterrows():
        rows_html_1 += (
            "<tr>"
            f"<td><b>{r['Goal']}</b></td>"
            f"<td>{format_inr(r['Present Value (₹)'])}</td>"
            f"<td>{r['Years']}</td>"
            f"<td>{r['Inflation (%)']:.1f}%</td>"
            f"<td>{r['Return (%)']:.1f}%</td>"
            f"<td class='col-fv'>{format_inr(r['Target Future Value (₹)'])}</td>"
            f"<td>{format_inr(r['Current Corpus (₹)'])}</td>"
            f"<td>{r['Corpus Return (%)']:.2f}%</td>"
            f"<td class='col-sip'>{format_inr(r['Required SIP / month (₹)'])}</td>"
            "</tr>"
        )
    rows_html_1 += (
        "<tr class='total-row'>"
        "<td>TOTAL</td>"
        f"<td>{format_inr(results_df['Present Value (₹)'].sum())}</td>"
        "<td></td><td></td><td></td>"
        f"<td>{format_inr(total_target_fv)}</td>"
        f"<td>{format_inr(results_df['Current Corpus (₹)'].sum())}</td>"
        "<td></td>"
        f"<td>{format_inr(total_req_sip)}</td>"
        "</tr>"
    )
    table_1_html = f"""
    <div class="bc-table-wrap">
      <table class="bc-table">
        <thead>
          <tr>
            <th>Goal</th>
            <th>Present Value (₹)</th>
            <th>Years</th>
            <th>Inflation (%)</th>
            <th>Return (%)</th>
            <th>Target Future Value (₹)</th>
            <th>Current Corpus (₹)</th>
            <th>Corpus Return (%)</th>
            <th>Required SIP / month (₹)</th>
          </tr>
        </thead>
        <tbody>{rows_html_1}</tbody>
      </table>
    </div>
    """
    st.markdown(table_1_html, unsafe_allow_html=True)

    # ---------- Table 2: Chosen SIP Scenario ----------
    st.markdown('<div class="bc-section-alt">2. IF YOU CANNOT START AN SIP FOR THIS AMOUNT AND GOALS CANNOT BE MODIFIED</div>', unsafe_allow_html=True)

    col_left, col_right = st.columns([1, 2])
    with col_left:
        st.markdown("**Edit Chosen SIP / month (₹):**")
        edited_sips = st.data_editor(
            aligned_sips,
            use_container_width=True,
            hide_index=True,
            disabled=["Goal"],
            column_config={
                "Goal": st.column_config.TextColumn("Goal"),
                "Chosen SIP / month (₹)": st.column_config.NumberColumn("Chosen SIP / month (₹)", min_value=0.0, step=1000.0, format="₹%.0f"),
            },
            key="bc_editor_alt",
        )
        st.session_state.bc_chosen_sips = edited_sips.copy()

    alt_rows = []
    for i in range(len(results_df)):
        goal_name = results_df.iloc[i]["Goal"]
        target_fv = results_df.iloc[i]["Target Future Value (₹)"]
        corp = results_df.iloc[i]["Current Corpus (₹)"]
        corp_ret = results_df.iloc[i]["Corpus Return (%)"]
        ret = results_df.iloc[i]["Return (%)"]
        yrs = results_df.iloc[i]["Years"]
        chosen_sip = float(edited_sips.iloc[i]["Chosen SIP / month (₹)"] or 0)

        proj_corpus = calculate_projected_corpus(chosen_sip, corp, corp_ret, ret, yrs)
        progress = (proj_corpus / target_fv * 100) if target_fv > 0 else 0.0

        alt_rows.append({
            "Goal": goal_name,
            "Chosen SIP / month (₹)": chosen_sip,
            "Projected Corpus (₹)": proj_corpus,
            "Progress (%)": progress,
        })

    alt_df = pd.DataFrame(alt_rows)
    total_chosen_sip = alt_df["Chosen SIP / month (₹)"].sum()
    total_proj_corpus = alt_df["Projected Corpus (₹)"].sum()
    overall_progress = (total_proj_corpus / total_target_fv * 100) if total_target_fv > 0 else 0.0

    with c3:
        st.markdown(f'<div class="bc-card bc-card-gold"><div class="bc-label">Total Chosen SIP / Mo</div><div class="bc-value">{format_inr(total_chosen_sip)}</div></div>', unsafe_allow_html=True)
    with c4:
        st.markdown(f'<div class="bc-card bc-card-dark"><div class="bc-label">Total Projected Corpus</div><div class="bc-value">{format_inr(total_proj_corpus)}</div></div>', unsafe_allow_html=True)

    with col_right:
        st.markdown("**Projected Corpus & Progress to Target:**")
        rows_html_2 = ""
        for _, r in alt_df.iterrows():
            pct = r["Progress (%)"]
            prog_cls = "prog-green" if pct >= 100 else ("prog-amber" if pct >= 75 else "prog-red")
            rows_html_2 += (
                "<tr>"
                f"<td><b>{r['Goal']}</b></td>"
                f"<td>{format_inr(r['Chosen SIP / month (₹)'])}</td>"
                f"<td>{format_inr(r['Projected Corpus (₹)'])}</td>"
                f"<td class='{prog_cls}'>{pct:.1f}%</td>"
                "</tr>"
            )
        rows_html_2 += (
            "<tr class='total-row'>"
            "<td>TOTAL</td>"
            f"<td>{format_inr(total_chosen_sip)}</td>"
            f"<td>{format_inr(total_proj_corpus)}</td>"
            f"<td>{overall_progress:.1f}%</td>"
            "</tr>"
        )
        table_2_html = f"""
        <div class="bc-table-wrap">
          <table class="bc-table">
            <thead>
              <tr>
                <th>Goal</th>
                <th>Chosen SIP / month (₹)</th>
                <th>Projected Corpus (₹)</th>
                <th>Progress to target</th>
              </tr>
            </thead>
            <tbody>{rows_html_2}</tbody>
          </table>
        </div>
        """
        st.markdown(table_2_html, unsafe_allow_html=True)


if __name__ == "__main__":
    st.set_page_config(page_title="Bee Cent Future Goal Calculator", page_icon="🐝", layout="wide")
    bee_cent_future_goal_calculator("bee_cent_logo.png")


