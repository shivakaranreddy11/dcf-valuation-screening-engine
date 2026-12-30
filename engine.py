"""Automated DCF Valuation & Fundamental Financial Screening Engine.

Pure Python standard-library implementation backed by SQLite (using an ANSI SQL
schema compatible with MySQL). All included company figures are *illustrative
sample profiles* designed to demonstrate end-to-end financial modeling and SQL
screening pipelines; do not interpret them as live investment advice or audited
regulatory filings.
"""

from __future__ import annotations

import csv
import html
import json
import sqlite3
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
DB_PATH = ROOT / "financials.db"
SCHEMA_PATH = ROOT / "schema.sql"
RESULTS_DIR = ROOT / "results"


# Six illustrative multi-year benchmark company profiles (INR Cr)
# Note: Synthetic/illustrative figures modeled on realistic sector ratios.
SAMPLE_COMPANIES: list[dict[str, Any]] = [
    {
        "ticker": "INFOSYS_EX",
        "company_name": "Meridian IT Systems (Sample)",
        "sector": "IT Services",
        "shares_out_cr": 415.0,
        "current_price": 1480.0,
        "beta": 0.92,
        "tax_rate": 0.25,
        "risk_free_rate": 0.068,
        "erp": 0.055,
        "cost_of_debt": 0.075,
        "terminal_growth": 0.045,
        "exit_ev_ebitda": 18.5,
        "rev_growth_y1": 0.11,
        "rev_growth_fade": 0.012,
        "target_ebit_mgn": 0.22,
        "base_rev": 105000.0,
        "hist_growth": [0.10, 0.12, 0.09, 0.08],
        "cogs_pct": 0.62,
        "opex_pct": 0.13,
        "dep_pct": 0.032,
        "debt": 4200.0,
        "cash": 26500.0,
        "rec_days": 62,
        "inv_days": 0,
        "pay_days": 28,
        "ppe_pct": 0.16,
        "capex_pct": 0.035,
    },
    {
        "ticker": "TCS_EX",
        "company_name": "Apex Cloud Solutions (Sample)",
        "sector": "IT Services",
        "shares_out_cr": 362.0,
        "current_price": 3420.0,
        "beta": 0.85,
        "tax_rate": 0.252,
        "risk_free_rate": 0.068,
        "erp": 0.055,
        "cost_of_debt": 0.072,
        "terminal_growth": 0.045,
        "exit_ev_ebitda": 20.0,
        "rev_growth_y1": 0.10,
        "rev_growth_fade": 0.010,
        "target_ebit_mgn": 0.245,
        "base_rev": 172000.0,
        "hist_growth": [0.09, 0.11, 0.08, 0.07],
        "cogs_pct": 0.59,
        "opex_pct": 0.135,
        "dep_pct": 0.028,
        "debt": 6100.0,
        "cash": 42800.0,
        "rec_days": 66,
        "inv_days": 0,
        "pay_days": 30,
        "ppe_pct": 0.15,
        "capex_pct": 0.032,
    },
    {
        "ticker": "FMCG_A",
        "company_name": "Deccan Consumer Foods (Sample)",
        "sector": "Consumer Staples",
        "shares_out_cr": 235.0,
        "current_price": 2380.0,
        "beta": 0.68,
        "tax_rate": 0.255,
        "risk_free_rate": 0.068,
        "erp": 0.055,
        "cost_of_debt": 0.078,
        "terminal_growth": 0.045,
        "exit_ev_ebitda": 28.0,
        "rev_growth_y1": 0.095,
        "rev_growth_fade": 0.008,
        "target_ebit_mgn": 0.215,
        "base_rev": 46000.0,
        "hist_growth": [0.08, 0.09, 0.10, 0.085],
        "cogs_pct": 0.50,
        "opex_pct": 0.26,
        "dep_pct": 0.026,
        "debt": 1500.0,
        "cash": 11200.0,
        "rec_days": 22,
        "inv_days": 52,
        "pay_days": 68,
        "ppe_pct": 0.22,
        "capex_pct": 0.030,
    },
    {
        "ticker": "FMCG_B",
        "company_name": "Vindhya HomeCare Ltd (Sample)",
        "sector": "Consumer Staples",
        "shares_out_cr": 176.0,
        "current_price": 560.0,
        "beta": 0.78,
        "tax_rate": 0.25,
        "risk_free_rate": 0.068,
        "erp": 0.055,
        "cost_of_debt": 0.082,
        "terminal_growth": 0.042,
        "exit_ev_ebitda": 22.0,
        "rev_growth_y1": 0.085,
        "rev_growth_fade": 0.009,
        "target_ebit_mgn": 0.175,
        "base_rev": 11200.0,
        "hist_growth": [0.07, 0.08, 0.065, 0.075],
        "cogs_pct": 0.53,
        "opex_pct": 0.265,
        "dep_pct": 0.030,
        "debt": 1100.0,
        "cash": 2100.0,
        "rec_days": 28,
        "inv_days": 64,
        "pay_days": 55,
        "ppe_pct": 0.26,
        "capex_pct": 0.036,
    },
    {
        "ticker": "IND_A",
        "company_name": "Coromandel Precision Eng (Sample)",
        "sector": "Industrials",
        "shares_out_cr": 138.0,
        "current_price": 2650.0,
        "beta": 1.18,
        "tax_rate": 0.255,
        "risk_free_rate": 0.068,
        "erp": 0.055,
        "cost_of_debt": 0.088,
        "terminal_growth": 0.042,
        "exit_ev_ebitda": 15.5,
        "rev_growth_y1": 0.135,
        "rev_growth_fade": 0.015,
        "target_ebit_mgn": 0.135,
        "base_rev": 145000.0,
        "hist_growth": [0.12, 0.14, 0.11, 0.13],
        "cogs_pct": 0.67,
        "opex_pct": 0.16,
        "dep_pct": 0.042,
        "debt": 62000.0,
        "cash": 29000.0,
        "rec_days": 78,
        "inv_days": 46,
        "pay_days": 64,
        "ppe_pct": 0.44,
        "capex_pct": 0.058,
    },
    {
        "ticker": "IND_B",
        "company_name": "Kaveri Power & Infra (Sample)",
        "sector": "Industrials",
        "shares_out_cr": 320.0,
        "current_price": 310.0,
        "beta": 1.32,
        "tax_rate": 0.25,
        "risk_free_rate": 0.068,
        "erp": 0.055,
        "cost_of_debt": 0.094,
        "terminal_growth": 0.038,
        "exit_ev_ebitda": 10.5,
        "rev_growth_y1": 0.09,
        "rev_growth_fade": 0.010,
        "target_ebit_mgn": 0.155,
        "base_rev": 52000.0,
        "hist_growth": [0.06, 0.09, 0.07, 0.08],
        "cogs_pct": 0.60,
        "opex_pct": 0.18,
        "dep_pct": 0.068,
        "debt": 48500.0,
        "cash": 7800.0,
        "rec_days": 68,
        "inv_days": 38,
        "pay_days": 52,
        "ppe_pct": 0.92,
        "capex_pct": 0.085,
    },
]


def init_database(db_path: Path = DB_PATH) -> sqlite3.Connection:
    if db_path.exists():
        db_path.unlink()
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))

    years = [2021, 2022, 2023, 2024, 2025]
    for c in SAMPLE_COMPANIES:
        conn.execute(
            """
            INSERT INTO companies (
                ticker, company_name, sector, currency, shares_out_cr,
                current_price, beta, tax_rate, risk_free_rate, erp,
                cost_of_debt, terminal_growth, exit_ev_ebitda,
                rev_growth_y1, rev_growth_fade, target_ebit_mgn
            ) VALUES (?, ?, ?, 'INR Cr', ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                c["ticker"],
                c["company_name"],
                c["sector"],
                c["shares_out_cr"],
                c["current_price"],
                c["beta"],
                c["tax_rate"],
                c["risk_free_rate"],
                c["erp"],
                c["cost_of_debt"],
                c["terminal_growth"],
                c["exit_ev_ebitda"],
                c["rev_growth_y1"],
                c["rev_growth_fade"],
                c["target_ebit_mgn"],
            ),
        )

        rev = c["base_rev"]
        prev_nwc = None
        for idx, yr in enumerate(years):
            if idx > 0:
                rev *= 1.0 + c["hist_growth"][idx - 1]
            cogs = round(rev * c["cogs_pct"], 2)
            opex = round(rev * c["opex_pct"], 2)
            dep = round(rev * c["dep_pct"], 2)
            ebit = rev - cogs - opex - dep
            scale = 0.85 + 0.0375 * idx
            debt = round(c["debt"] * (0.94 + 0.015 * idx), 2)
            interest = round(debt * c["cost_of_debt"], 2)
            ebt = max(ebit - interest, 0.0)
            tax = round(ebt * c["tax_rate"], 2)

            conn.execute(
                """
                INSERT INTO income_statements (
                    ticker, fiscal_year, revenue, cogs, opex,
                    depreciation, interest_expense, tax_expense
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (c["ticker"], yr, round(rev, 2), cogs, opex, dep, interest, tax),
            )

            cash = round(c["cash"] * scale, 2)
            receivables = round(rev * c["rec_days"] / 365.0, 2)
            inventory = round(cogs * c["inv_days"] / 365.0, 2)
            payables = round(cogs * c["pay_days"] / 365.0, 2)
            ppe_net = round(rev * c["ppe_pct"], 2)
            nwc = receivables + inventory - payables
            change_nwc = 0.0 if prev_nwc is None else round(nwc - prev_nwc, 2)
            prev_nwc = nwc
            equity = round(cash + receivables + inventory + ppe_net - payables - debt, 2)

            conn.execute(
                """
                INSERT INTO balance_sheets (
                    ticker, fiscal_year, cash, receivables, inventory,
                    ppe_net, payables, total_debt, shareholders_equity
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    c["ticker"],
                    yr,
                    cash,
                    receivables,
                    inventory,
                    ppe_net,
                    payables,
                    debt,
                    equity,
                ),
            )

            capex = round(rev * c["capex_pct"], 2)
            conn.execute(
                """
                INSERT INTO cash_flows (ticker, fiscal_year, capex, change_in_nwc)
                VALUES (?, ?, ?, ?)
                """,
                (c["ticker"], yr, capex, change_nwc),
            )

    conn.commit()
    return conn


def compute_wacc(company: sqlite3.Row, total_debt: float) -> dict[str, float]:
    market_cap = company["shares_out_cr"] * company["current_price"]
    total_cap = market_cap + total_debt
    weight_e = market_cap / total_cap
    weight_d = total_debt / total_cap
    cost_of_equity = company["risk_free_rate"] + company["beta"] * company["erp"]
    after_tax_kd = company["cost_of_debt"] * (1.0 - company["tax_rate"])
    wacc = weight_e * cost_of_equity + weight_d * after_tax_kd
    return {
        "market_cap": market_cap,
        "cost_of_equity": cost_of_equity,
        "after_tax_kd": after_tax_kd,
        "weight_e": weight_e,
        "weight_d": weight_d,
        "wacc": wacc,
    }


def run_dcf(
    last_rev: float,
    shares_out: float,
    net_debt: float,
    tax_rate: float,
    wacc: float,
    terminal_growth: float,
    exit_multiple: float,
    rev_growth_y1: float,
    rev_growth_fade: float,
    target_ebit_margin: float,
    dep_pct: float,
    capex_pct: float,
    nwc_pct_of_delta_rev: float,
    horizon: int = 5,
) -> dict[str, Any]:
    if wacc <= terminal_growth:
        raise ValueError(f"WACC ({wacc:.4f}) must exceed terminal growth ({terminal_growth:.4f}).")

    rev = last_rev
    pv_fcffs = 0.0
    projections = []
    last_ebitda = 0.0
    last_fcff = 0.0

    for yr in range(1, horizon + 1):
        growth = max(rev_growth_y1 - rev_growth_fade * (yr - 1), terminal_growth)
        prev_rev = rev
        rev = rev * (1.0 + growth)
        ebit = rev * target_ebit_margin
        nopat = ebit * (1.0 - tax_rate)
        dep = rev * dep_pct
        capex = rev * capex_pct
        delta_nwc = (rev - prev_rev) * nwc_pct_of_delta_rev
        fcff = nopat + dep - capex - delta_nwc
        disc = (1.0 + wacc) ** yr
        pv_fcff = fcff / disc
        pv_fcffs += pv_fcff
        last_ebitda = ebit + dep
        last_fcff = fcff
        projections.append(
            {
                "year": 2025 + yr,
                "revenue": round(rev, 1),
                "growth": round(growth, 4),
                "ebit": round(ebit, 1),
                "fcff": round(fcff, 1),
                "pv_fcff": round(pv_fcff, 1),
            }
        )

    tv_gordon = last_fcff * (1.0 + terminal_growth) / (wacc - terminal_growth)
    pv_tv_gordon = tv_gordon / ((1.0 + wacc) ** horizon)
    ev_gordon = pv_fcffs + pv_tv_gordon
    price_gordon = max((ev_gordon - net_debt) / shares_out, 0.0)

    tv_multiple = last_ebitda * exit_multiple
    pv_tv_multiple = tv_multiple / ((1.0 + wacc) ** horizon)
    ev_multiple = pv_fcffs + pv_tv_multiple
    price_multiple = max((ev_multiple - net_debt) / shares_out, 0.0)

    blended_price = 0.5 * (price_gordon + price_multiple)
    return {
        "projections": projections,
        "pv_fcffs": pv_fcffs,
        "ev_gordon": ev_gordon,
        "ev_multiple": ev_multiple,
        "price_gordon": price_gordon,
        "price_multiple": price_multiple,
        "blended_price": blended_price,
    }


def fetch_latest_fundamentals(conn: sqlite3.Connection) -> list[dict[str, Any]]:
    query = """
    WITH hist AS (
        SELECT
            i.ticker,
            i.fiscal_year,
            i.revenue,
            i.cogs,
            i.opex,
            i.depreciation,
            i.interest_expense,
            i.tax_expense,
            (i.revenue - i.cogs - i.opex - i.depreciation) AS ebit,
            (i.revenue - i.cogs - i.opex) AS ebitda,
            b.cash,
            b.receivables,
            b.inventory,
            b.ppe_net,
            b.payables,
            b.total_debt,
            b.shareholders_equity,
            cf.capex,
            cf.change_in_nwc,
            LAG(i.revenue) OVER (PARTITION BY i.ticker ORDER BY i.fiscal_year) AS prev_rev
        FROM income_statements i
        JOIN balance_sheets b
          ON i.ticker = b.ticker AND i.fiscal_year = b.fiscal_year
        JOIN cash_flows cf
          ON i.ticker = cf.ticker AND i.fiscal_year = cf.fiscal_year
    )
    SELECT
        h.*,
        c.company_name,
        c.sector,
        c.shares_out_cr,
        c.current_price,
        c.beta,
        c.tax_rate,
        c.risk_free_rate,
        c.erp,
        c.cost_of_debt,
        c.terminal_growth,
        c.exit_ev_ebitda,
        c.rev_growth_y1,
        c.rev_growth_fade,
        c.target_ebit_mgn
    FROM hist h
    JOIN companies c ON h.ticker = c.ticker
    WHERE h.fiscal_year = (SELECT MAX(fiscal_year) FROM income_statements)
    ORDER BY h.ticker;
    """
    return [dict(row) for row in conn.execute(query).fetchall()]


def compute_ratios_and_score(row: dict[str, Any]) -> dict[str, float]:
    rev = row["revenue"]
    ebit = row["ebit"]
    ebitda = row["ebitda"]
    net_income = ebit - row["interest_expense"] - row["tax_expense"]
    nopat = ebit * (1.0 - row["tax_rate"])
    fcff = nopat + row["depreciation"] - row["capex"] - row["change_in_nwc"]
    invested_cap = max(row["total_debt"] + row["shareholders_equity"] - row["cash"], 1.0)
    current_assets = row["cash"] + row["receivables"] + row["inventory"]
    current_liab = max(row["payables"], 1.0)

    yoy_growth = (rev / row["prev_rev"] - 1.0) if row["prev_rev"] else 0.0
    op_margin = ebit / rev
    ebitda_margin = ebitda / rev
    fcf_margin = fcff / rev
    roe = net_income / max(row["shareholders_equity"], 1.0)
    roic = nopat / invested_cap
    de_ratio = row["total_debt"] / max(row["shareholders_equity"], 1.0)
    current_ratio = current_assets / current_liab
    int_cov = ebit / max(row["interest_expense"], 1.0)

    # Fundamental screening score (0-100): Profitability, Growth, Balance Sheet, Cash Flow
    score = 0.0
    score += min(max(roic / 0.25, 0.0), 1.0) * 25.0
    score += min(max(op_margin / 0.25, 0.0), 1.0) * 20.0
    score += min(max(fcf_margin / 0.20, 0.0), 1.0) * 20.0
    score += min(max(yoy_growth / 0.14, 0.0), 1.0) * 15.0
    score += (1.0 - min(max(de_ratio / 1.5, 0.0), 1.0)) * 10.0
    score += min(max(int_cov / 15.0, 0.0), 1.0) * 10.0

    return {
        "yoy_growth": yoy_growth,
        "op_margin": op_margin,
        "ebitda_margin": ebitda_margin,
        "fcf_margin": fcf_margin,
        "roe": roe,
        "roic": roic,
        "de_ratio": de_ratio,
        "current_ratio": current_ratio,
        "int_cov": int_cov,
        "fcff": fcff,
        "score": round(score, 1),
    }


def build_sensitivity_matrix(
    row: dict[str, Any],
    base_wacc: float,
    net_debt: float,
    dep_pct: float,
    capex_pct: float,
    nwc_pct: float,
) -> tuple[list[float], list[float], list[list[float]]]:
    waccs = [round(base_wacc + d, 4) for d in (-0.015, -0.0075, 0.0, 0.0075, 0.015)]
    growths = [round(row["terminal_growth"] + d, 4) for d in (-0.01, -0.005, 0.0, 0.005, 0.01)]
    grid: list[list[float]] = []
    for w in waccs:
        r_vals = []
        for g in growths:
            out = run_dcf(
                last_rev=row["revenue"],
                shares_out=row["shares_out_cr"],
                net_debt=net_debt,
                tax_rate=row["tax_rate"],
                wacc=w,
                terminal_growth=g,
                exit_multiple=row["exit_ev_ebitda"],
                rev_growth_y1=row["rev_growth_y1"],
                rev_growth_fade=row["rev_growth_fade"],
                target_ebit_margin=row["target_ebit_mgn"],
                dep_pct=dep_pct,
                capex_pct=capex_pct,
                nwc_pct_of_delta_rev=nwc_pct,
            )
            r_vals.append(round(out["price_gordon"], 1))
        grid.append(r_vals)
    return waccs, growths, grid


def render_svg_bar_chart(valuations: list[dict[str, Any]]) -> str:
    w, h = 760, 260
    pad_l, pad_r, pad_t, pad_b = 58, 24, 24, 52
    plot_w = w - pad_l - pad_r
    plot_h = h - pad_t - pad_b
    max_val = max(max(v["current_price"], v["blended_price"]) for v in valuations) * 1.15
    bar_group_w = plot_w / len(valuations)
    bw = bar_group_w * 0.30

    parts = [
        f'<svg viewBox="0 0 {w} {h}" width="100%" role="img" aria-label="Current vs DCF Intrinsic Price">',
        f'<rect width="{w}" height="{h}" fill="#ffffff" rx="8"/>',
    ]
    for k in range(5):
        val = max_val * k / 4.0
        y = pad_t + plot_h - (val / max_val) * plot_h
        parts.append(f'<line x1="{pad_l}" y1="{y:.1f}" x2="{w - pad_r}" y2="{y:.1f}" stroke="#e2e8f0" stroke-width="1"/>')
        parts.append(f'<text x="{pad_l - 8}" y="{y + 4:.1f}" font-size="11" fill="#475569" text-anchor="end">{val:.0f}</text>')

    for idx, v in enumerate(valuations):
        cx = pad_l + idx * bar_group_w + bar_group_w / 2.0
        h_cur = (v["current_price"] / max_val) * plot_h
        h_dcf = (v["blended_price"] / max_val) * plot_h
        parts.append(f'<rect x="{cx - bw - 3:.1f}" y="{pad_t + plot_h - h_cur:.1f}" width="{bw:.1f}" height="{h_cur:.1f}" fill="#64748b" rx="2"/>')
        parts.append(f'<rect x="{cx + 3:.1f}" y="{pad_t + plot_h - h_dcf:.1f}" width="{bw:.1f}" height="{h_dcf:.1f}" fill="#1b365d" rx="2"/>')
        parts.append(f'<text x="{cx:.1f}" y="{h - 28}" font-size="10.5" fill="#1e293b" text-anchor="middle">{html.escape(v["ticker"])}</text>')
        upside = v["upside_pct"]
        color = "#15803d" if upside >= 0 else "#b91c1c"
        parts.append(f'<text x="{cx:.1f}" y="{h - 13}" font-size="10" fill="{color}" text-anchor="middle">{upside:+.1f}%</text>')

    parts.append('<rect x="530" y="6" width="12" height="10" fill="#64748b" rx="2"/>')
    parts.append('<text x="546" y="15" font-size="11" fill="#334155">Current Price</text>')
    parts.append('<rect x="635" y="6" width="12" height="10" fill="#1b365d" rx="2"/>')
    parts.append('<text x="651" y="15" font-size="11" fill="#334155">DCF Blended Value</text>')
    parts.append("</svg>")
    return "\n".join(parts)


def write_html_dashboard(
    valuations: list[dict[str, Any]],
    focus_company: dict[str, Any],
    waccs: list[float],
    growths: list[float],
    grid: list[list[float]],
) -> None:
    rows_html = []
    for v in valuations:
        cls = "pos" if v["upside_pct"] >= 0 else "neg"
        rows_html.append(
            f"<tr>"
            f"<td><strong>{html.escape(v['company_name'])}</strong><br><span class='muted'>{html.escape(v['sector'])}</span></td>"
            f"<td>{v['wacc']*100:.2f}%</td>"
            f"<td>{v['current_price']:.0f}</td>"
            f"<td>{v['price_gordon']:.0f}</td>"
            f"<td>{v['price_multiple']:.0f}</td>"
            f"<td><strong>{v['blended_price']:.0f}</strong></td>"
            f"<td class='{cls}'>{v['upside_pct']:+.1f}%</td>"
            f"<td>{v['roic']*100:.1f}%</td>"
            f"<td>{v['op_margin']*100:.1f}%</td>"
            f"<td>{v['de_ratio']:.2f}x</td>"
            f"<td><strong>{v['score']:.1f}</strong></td>"
            f"</tr>"
        )

    cur_p = focus_company["current_price"]
    sens_rows = []
    for w_val, r_vals in zip(waccs, grid):
        cells = [f"<th>{w_val*100:.2f}%</th>"]
        for p in r_vals:
            diff = (p / cur_p - 1.0)
            bg = "#dcfce7" if diff >= 0.05 else ("#fee2e2" if diff <= -0.05 else "#f8fafc")
            cells.append(f"<td style='background:{bg}'>{p:.0f}</td>")
        sens_rows.append("<tr>" + "".join(cells) + "</tr>")

    g_headers = "".join(f"<th>{g*100:.2f}%</th>" for g in growths)
    doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<title>DCF Valuation &amp; Financial Screening Dashboard</title>
<style>
  body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; margin: 28px auto; max-width: 980px; color: #1e293b; background: #f8fafc; line-height: 1.45; }}
  h1 {{ color: #1b365d; margin-bottom: 4px; }}
  .sub {{ color: #475569; margin-bottom: 20px; font-size: 14px; }}
  .card {{ background: #fff; border: 1px solid #e2e8f0; border-radius: 10px; padding: 18px 20px; margin-bottom: 18px; }}
  table {{ width: 100%; border-collapse: collapse; font-size: 13px; }}
  th, td {{ padding: 8px 9px; border-bottom: 1px solid #e2e8f0; text-align: right; }}
  th:first-child, td:first-child {{ text-align: left; }}
  th {{ color: #1b365d; background: #f1f5f9; font-weight: 600; }}
  .muted {{ color: #64748b; font-size: 11.5px; }}
  .pos {{ color: #15803d; font-weight: 600; }}
  .neg {{ color: #b91c1c; font-weight: 600; }}
</style>
</head>
<body>
  <h1>Automated DCF Valuation &amp; Financial Screening Engine</h1>
  <p class="sub">SQL-backed 5-year FCFF Discounted Cash Flow model &bull; CAPM WACC &bull; Fundamental Scorecard (Illustrative Sample Data)</p>
  <div class="card">
    <h2 style="margin-top:0;color:#1b365d;font-size:16px;">Current Price vs. Blended DCF Intrinsic Value (INR)</h2>
    {render_svg_bar_chart(valuations)}
  </div>
  <div class="card">
    <h2 style="margin-top:0;color:#1b365d;font-size:16px;">Screening &amp; Valuation Summary (FY2025 Base)</h2>
    <table>
      <thead><tr><th>Company</th><th>WACC</th><th>Price</th><th>Gordon DCF</th><th>Exit Mult DCF</th><th>Blended</th><th>Upside</th><th>ROIC</th><th>EBIT Mgn</th><th>D/E</th><th>Score</th></tr></thead>
      <tbody>{"".join(rows_html)}</tbody>
    </table>
  </div>
  <div class="card">
    <h2 style="margin-top:0;color:#1b365d;font-size:16px;">WACC &times; Terminal Growth Sensitivity &mdash; {html.escape(focus_company['company_name'])} (Current: {cur_p:.0f})</h2>
    <table>
      <thead><tr><th>WACC \\ g</th>{g_headers}</tr></thead>
      <tbody>{"".join(sens_rows)}</tbody>
    </table>
  </div>
</body>
</html>"""
    (RESULTS_DIR / "dashboard.html").write_text(doc, encoding="utf-8")


def run_pipeline() -> list[dict[str, Any]]:
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    conn = init_database()
    latest_rows = fetch_latest_fundamentals(conn)
    valuations: list[dict[str, Any]] = []

    focus_bundle = None
    for row in latest_rows:
        ratios = compute_ratios_and_score(row)
        wacc_info = compute_wacc(row, row["total_debt"])
        net_debt = row["total_debt"] - row["cash"]
        dep_pct = row["depreciation"] / row["revenue"]
        capex_pct = row["capex"] / row["revenue"]
        nwc_pct = (row["receivables"] + row["inventory"] - row["payables"]) / row["revenue"]

        base = run_dcf(
            last_rev=row["revenue"],
            shares_out=row["shares_out_cr"],
            net_debt=net_debt,
            tax_rate=row["tax_rate"],
            wacc=wacc_info["wacc"],
            terminal_growth=row["terminal_growth"],
            exit_multiple=row["exit_ev_ebitda"],
            rev_growth_y1=row["rev_growth_y1"],
            rev_growth_fade=row["rev_growth_fade"],
            target_ebit_margin=row["target_ebit_mgn"],
            dep_pct=dep_pct,
            capex_pct=capex_pct,
            nwc_pct_of_delta_rev=nwc_pct,
        )
        bear = run_dcf(
            last_rev=row["revenue"],
            shares_out=row["shares_out_cr"],
            net_debt=net_debt,
            tax_rate=row["tax_rate"],
            wacc=wacc_info["wacc"] + 0.01,
            terminal_growth=row["terminal_growth"] - 0.0075,
            exit_multiple=row["exit_ev_ebitda"] - 2.0,
            rev_growth_y1=max(row["rev_growth_y1"] - 0.025, 0.03),
            rev_growth_fade=row["rev_growth_fade"],
            target_ebit_margin=row["target_ebit_mgn"] - 0.02,
            dep_pct=dep_pct,
            capex_pct=capex_pct,
            nwc_pct_of_delta_rev=nwc_pct,
        )
        bull = run_dcf(
            last_rev=row["revenue"],
            shares_out=row["shares_out_cr"],
            net_debt=net_debt,
            tax_rate=row["tax_rate"],
            wacc=max(wacc_info["wacc"] - 0.0075, row["terminal_growth"] + 0.02),
            terminal_growth=row["terminal_growth"] + 0.005,
            exit_multiple=row["exit_ev_ebitda"] + 2.0,
            rev_growth_y1=row["rev_growth_y1"] + 0.025,
            rev_growth_fade=row["rev_growth_fade"],
            target_ebit_margin=row["target_ebit_mgn"] + 0.015,
            dep_pct=dep_pct,
            capex_pct=capex_pct,
            nwc_pct_of_delta_rev=nwc_pct,
        )

        upside_pct = (base["blended_price"] / row["current_price"] - 1.0) * 100.0
        item = {
            "ticker": row["ticker"],
            "company_name": row["company_name"],
            "sector": row["sector"],
            "current_price": row["current_price"],
            "wacc": round(wacc_info["wacc"], 4),
            "cost_of_equity": round(wacc_info["cost_of_equity"], 4),
            "price_gordon": round(base["price_gordon"], 2),
            "price_multiple": round(base["price_multiple"], 2),
            "blended_price": round(base["blended_price"], 2),
            "bear_price": round(bear["blended_price"], 2),
            "bull_price": round(bull["blended_price"], 2),
            "upside_pct": round(upside_pct, 2),
            "yoy_growth": round(ratios["yoy_growth"], 4),
            "op_margin": round(ratios["op_margin"], 4),
            "fcf_margin": round(ratios["fcf_margin"], 4),
            "roe": round(ratios["roe"], 4),
            "roic": round(ratios["roic"], 4),
            "de_ratio": round(ratios["de_ratio"], 2),
            "current_ratio": round(ratios["current_ratio"], 2),
            "int_cov": round(ratios["int_cov"], 2),
            "score": ratios["score"],
        }
        valuations.append(item)

        if row["ticker"] == "INFOSYS_EX":
            waccs, growths, grid = build_sensitivity_matrix(
                row, wacc_info["wacc"], net_debt, dep_pct, capex_pct, nwc_pct
            )
            focus_bundle = (item, waccs, growths, grid)

    valuations.sort(key=lambda x: x["score"], reverse=True)
    conn.close()

    with (RESULTS_DIR / "valuation_summary.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(valuations[0].keys()))
        writer.writeheader()
        writer.writerows(valuations)

    (RESULTS_DIR / "valuation_summary.json").write_text(json.dumps(valuations, indent=2), encoding="utf-8")

    md_lines = [
        "# DCF Valuation & Fundamental Screening Results (Illustrative Sample Data)",
        "",
        "| Ticker | Sector | WACC | Price | Gordon DCF | Exit Mult | Blended | Bear | Bull | Upside | ROIC | Score |",
        "| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]
    for v in valuations:
        md_lines.append(
            f"| {v['ticker']} | {v['sector']} | {v['wacc']*100:.2f}% | {v['current_price']:.0f} | "
            f"{v['price_gordon']:.0f} | {v['price_multiple']:.0f} | **{v['blended_price']:.0f}** | "
            f"{v['bear_price']:.0f} | {v['bull_price']:.0f} | {v['upside_pct']:+.1f}% | "
            f"{v['roic']*100:.1f}% | **{v['score']:.1f}** |"
        )
    (RESULTS_DIR / "valuation_report.md").write_text("\n".join(md_lines) + "\n", encoding="utf-8")

    if focus_bundle is not None:
        write_html_dashboard(valuations, *focus_bundle)

    return valuations


if __name__ == "__main__":
    results = run_pipeline()
    print(f"Valued {len(results)} companies. Top-ranked: {results[0]['ticker']} (score={results[0]['score']})")
    for r in results:
        print(
            f"  {r['ticker']:10s} | WACC {r['wacc']*100:5.2f}% | Price {r['current_price']:7.1f} | "
            f"DCF {r['blended_price']:7.1f} ({r['upside_pct']:+6.1f}%) | Score {r['score']:4.1f}"
        )
