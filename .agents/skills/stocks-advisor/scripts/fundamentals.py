#!/usr/bin/env python3
"""
Pull current fundamentals + price levels for ONE stock via yfinance, so the
stocks-advisor orchestrator can inject them into the data package the
analyst seats reason over. Subagents cannot call yfinance (no network tools), so
the orchestrator runs this once per ticker and merges the output.

IMPORTANT — point-in-time UNSAFE: yfinance returns *today's* fundamentals. That
is correct for CURRENT screening/entry analysis (what this skill does), but it
is look-ahead-biased for backtesting. Never feed this script's output into a
historical screen backtest — route those to strategy-discovery-backtest with a
point-in-time vendor (Sharadar/SimFin). See the fundamental-analysis skill.

INPUT (JSON file passed as argv[1]):
  {"symbol": "AVGO", "period": "1y"}

OUTPUT (written to {out-dir}/{symbol}.out.json, also printed to stdout):
  symbol, company, quote_type, long_name, sector, price, 52w_high, 52w_low, ma50, ma200,
  forward_pe, trailing_pe, peg_ratio, revenue_growth, earnings_growth,
  gross_margin, operating_margin, fcf, market_cap, fcf_yield, roe,
  short_percent, institutional_pct, recommendation_mean, analyst_count,
  dd_from_52wh, vs_200d_ma, vs_50d_ma, rsi14, swing_low_20d,
  next_earnings_date, days_to_earnings, earnings_date_confirmed
  (any field yfinance does not provide is emitted as null — never invented)

  rsi14 / swing_low_20d exist so the scorecard's exhaustion guard (scripts/scorecard.py)
  can tell "trend broken, about to roll over" apart from "trend broken, already crashed
  and oversold" WITHOUT needing TradingView — this is the default fundamentals-only
  screen (Step 0.8), so RSI must be computable from the same price history already
  pulled here. rsi14 is Wilder-smoothed RSI(14) on daily closes; swing_low_20d is the
  lowest daily LOW over the trailing 20 sessions (a stop-level proxy distinct from the
  52w low, which is a real stop for a crashed name).

  Earnings fields come from yfinance Ticker.calendar, which is BEST-EFFORT — like
  the rest of this file it is point-in-time-unsafe and additionally can be stale
  or entirely missing for small-caps and ADRs; never fabricate a date when absent.

  --out-dir defaults to .cache/stocks-advisor/fundamentals/ and is created if
  missing. Output NEVER lands next to the input file or inside this scripts/
  directory — the skill's own source tree must stay free of runtime artifacts.

USAGE:
  python3 fundamentals.py /path/to/AVGO.json [--out-dir DIR]
"""
import json
import os
import sys
from datetime import date, timedelta


def pct(numer, denom):
    """Percent change of numer vs denom, rounded to 1 dp; None if unusable."""
    if numer is None or denom in (None, 0):
        return None
    return round((numer / denom - 1) * 100, 1)


def ratio_pct(part, whole):
    """part/whole as a percentage (e.g. fcf_yield, short %), 2 dp; None if unusable."""
    if part is None or whole in (None, 0):
        return None
    return round(part / whole * 100, 2)


def to_pct(frac, dp=1):
    """yfinance gives margins/growth/ownership as fractions (0.48 = 48%)."""
    if frac is None:
        return None
    return round(frac * 100, dp)


def compute_rsi14(closes):
    """Wilder-smoothed RSI(14) from a pandas Series of daily closes.

    Standalone (no TradingView dependency) so the fundamentals-only screen (Step 0.8)
    and DEGRADED_TECH mode both get a real oversold read, not just MA distance. Uses
    the standard Wilder method: seed the average gain/loss with a simple mean over the
    first `period` deltas, then smooth every subsequent bar. Returns None (never a
    fabricated number) when there isn't enough history.
    """
    period = 14
    if closes is None or len(closes) < period + 1:
        return None
    delta = closes.diff().dropna()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)
    avg_gain = gain.rolling(period).mean()
    avg_loss = loss.rolling(period).mean()
    for i in range(period, len(gain)):
        avg_gain.iloc[i] = (avg_gain.iloc[i - 1] * (period - 1) + gain.iloc[i]) / period
        avg_loss.iloc[i] = (avg_loss.iloc[i - 1] * (period - 1) + loss.iloc[i]) / period
    last_gain, last_loss = avg_gain.iloc[-1], avg_loss.iloc[-1]
    if last_loss == 0:
        return 100.0 if last_gain > 0 else 50.0
    rs = last_gain / last_loss
    return round(100 - (100 / (1 + rs)), 1)


def trading_days_between(start, end):
    """Simple Mon-Fri weekday count from start to end (inclusive of end); None if
    end is missing or already in the past. No holiday calendar, no numpy dependency
    (numpy is not otherwise imported in this file) -- an approximation, not exact."""
    if start is None or end is None or end < start:
        return None
    days = 0
    d = start
    while d < end:
        d += timedelta(days=1)
        if d.weekday() < 5:
            days += 1
    return days


def _annual_row(df, names):
    """Annual series oldest-first plus FY labels for the first matching row."""
    if df is None or getattr(df, "empty", True):
        return [], []
    for n in names:
        if n in df.index:
            ser = df.loc[n].dropna().sort_index()
            return [float(v) for v in ser.values], [str(getattr(i, "year", i)) for i in ser.index]
    return [], []


def _yoy(series):
    if len(series) < 2 or series[-2] == 0 or series[-2] < 0:
        return None
    return round((series[-1] / series[-2] - 1.0) * 100.0, 1)


def _cagr(series, years=3):
    if len(series) < 2:
        return None
    n = min(years, len(series) - 1)
    a, b = series[-1 - n], series[-1]
    if a <= 0 or b <= 0:
        return None
    return round(((b / a) ** (1.0 / n) - 1.0) * 100.0, 1)


def annual_fundamentals(t):
    """Fiscal-year growth from the annual income statement + annual FCF.

    1-quarter YoY (info.revenueGrowth / earningsGrowth) is distorted by M&A and
    one-offs; these FY / 3y figures are what triage reads first."""
    inc = t.income_stmt
    rev, rev_fy = _annual_row(inc, ["Total Revenue", "Operating Revenue"])
    eps, _ = _annual_row(inc, ["Diluted EPS", "Basic EPS"])
    fcf, _ = _annual_row(t.cashflow, ["Free Cash Flow"])
    return {
        "fy_latest": ("FY" + rev_fy[-1]) if rev_fy else None,
        "revenue_growth_fy": _yoy(rev), "eps_growth_fy": _yoy(eps),
        "revenue_cagr_3y": _cagr(rev), "eps_cagr_3y": _cagr(eps),
        "fcf_annual": fcf[-1] if fcf else None,
    }


def fundamentals(symbol, period="1y"):
    import yfinance as yf

    # Reasons any field ended up null travel WITH the record. Swallowing them
    # (`except: pass`) leaves a downstream reader unable to distinguish "this
    # company has no FCF" from "the fetch broke" — the silent-default bug class.
    data_errors = []

    t = yf.Ticker(symbol)
    info = t.info or {}

    # Price: prefer the live quote, fall back to the last historical close.
    price = info.get("currentPrice") or info.get("regularMarketPrice")
    hi = info.get("fiftyTwoWeekHigh")
    lo = info.get("fiftyTwoWeekLow")
    ma50 = info.get("fiftyDayAverage")
    ma200 = info.get("twoHundredDayAverage")

    # Recompute MAs and 52w levels from history when possible — more transparent
    # than the .info rollups and resilient when those fields are missing.
    rsi14 = None
    swing_low_20d = None
    try:
        hist = t.history(period=period)
        if not hist.empty:
            closes = hist["Close"].dropna()
            if price is None and len(closes):
                price = float(closes.iloc[-1])
            if len(closes) >= 200:
                ma200 = float(closes.rolling(200).mean().iloc[-1])
            if len(closes) >= 50:
                ma50 = float(closes.rolling(50).mean().iloc[-1])
            if hi is None:
                hi = float(closes.max())
            if lo is None:
                lo = float(closes.min())
            rsi14 = compute_rsi14(closes)
            lows = hist["Low"].dropna()
            if len(lows) >= 1:
                swing_low_20d = float(lows.tail(20).min())
    except Exception as e:
        # keep the .info values; never crash on a data gap — but NAME the gap.
        data_errors.append(f"history/{period}: {type(e).__name__}: {e} "
                           f"(ma50/ma200/rsi14/52w/swing_low may be null)")

    market_cap = info.get("marketCap")
    fcf = info.get("freeCashflow")
    fcf_source = "yfinance info.freeCashflow (TTM)" if fcf is not None else None
    annual = {}
    try:
        annual = annual_fundamentals(t)
    except Exception as e:
        data_errors.append(f"annual statements: {type(e).__name__}: {e} "
                           f"(FY growth / 3y CAGR / annual FCF null)")
    if fcf is None and annual.get("fcf_annual") is not None:
        fcf = annual["fcf_annual"]
        fcf_source = f"yfinance annual cashflow Free Cash Flow ({annual.get('fy_latest')})"
    if fcf is None:
        data_errors.append("fcf: absent from info and annual cashflow (fcf_yield null)")

    # Earnings date: yfinance .calendar is BEST-EFFORT -- often stale or missing for
    # small-caps/ADRs, and "Earnings Date" may come back as a multi-day estimated
    # range rather than a single confirmed date; never fabricate, null on any failure.
    next_earnings_date = None
    days_to_earnings = None
    earnings_date_confirmed = None
    try:
        cal = t.calendar or {}
        edates = cal.get("Earnings Date")
        if edates:
            if not isinstance(edates, (list, tuple)):
                edates = [edates]
            edates = [e for e in edates if e is not None]
            if edates:
                e_lo, e_hi = min(edates), max(edates)
                next_earnings_date = e_lo.isoformat()
                earnings_date_confirmed = (e_hi - e_lo).days <= 1
                days_to_earnings = trading_days_between(date.today(), e_lo)
    except Exception as e:
        # keep all three null; never crash or fabricate on a data gap — but NAME it.
        data_errors.append(f"calendar/earnings: {type(e).__name__}: {e} "
                           f"(next_earnings_date/days_to_earnings null)")

    out = {
        "symbol": symbol,
        # Non-empty means some field below is null for a KNOWN reason, not because
        # the company lacks the datum. Consumers must surface this, not ignore it.
        "data_errors": data_errors,
        "company": info.get("longName") or info.get("shortName") or symbol,
        # Instrument classification — the cleanest signal that a name is a
        # fund/basket (ETF/MUTUALFUND/INDEX) with NO company-level fundamentals for
        # the scorecard's VALUE×TREND spine. quoteType for a common stock is "EQUITY".
        # scorecard.py's REVIEW_THESIS guard reads quote_type first, then falls back
        # to the "all fundamental inputs null" test when quote_type is absent.
        "quote_type": info.get("quoteType"),
        "long_name": info.get("longName"),
        "sector": info.get("sector"),
        "price": round(price, 2) if price is not None else None,
        "52w_high": round(hi, 2) if hi is not None else None,
        "52w_low": round(lo, 2) if lo is not None else None,
        "ma50": round(ma50, 2) if ma50 is not None else None,
        "ma200": round(ma200, 2) if ma200 is not None else None,
        # Valuation
        "forward_pe": info.get("forwardPE"),
        "trailing_pe": info.get("trailingPE"),
        "peg_ratio": info.get("trailingPegRatio") or info.get("pegRatio"),
        # Growth (fractions -> %)
        "revenue_growth": to_pct(info.get("revenueGrowth")),
        "earnings_growth": to_pct(
            info.get("earningsGrowth") or info.get("earningsQuarterlyGrowth")
        ),
        # Margins / quality (fractions -> %)
        "gross_margin": to_pct(info.get("grossMargins")),
        "operating_margin": to_pct(info.get("operatingMargins")),
        "roe": to_pct(info.get("returnOnEquity")),
        # Cash flow
        "fcf": fcf,
        "fcf_source": fcf_source,
        # Annual, fiscal-year based growth (preferred by triage over the 1-quarter
        # YoY fields above, which acquisitions / divestitures distort).
        "fy_latest": annual.get("fy_latest"),
        "revenue_growth_fy": annual.get("revenue_growth_fy"),
        "eps_growth_fy": annual.get("eps_growth_fy"),
        "revenue_cagr_3y": annual.get("revenue_cagr_3y"),
        "eps_cagr_3y": annual.get("eps_cagr_3y"),
        "market_cap": market_cap,
        "fcf_yield": ratio_pct(fcf, market_cap),
        # Positioning / sentiment
        "short_percent": to_pct(info.get("shortPercentOfFloat"), dp=2),
        "institutional_pct": to_pct(info.get("heldPercentInstitutions")),
        "recommendation_mean": info.get("recommendationMean"),
        "analyst_count": info.get("numberOfAnalystOpinions"),
        # Derived price-level context
        "dd_from_52wh": pct(price, hi),
        "vs_200d_ma": pct(price, ma200),
        "vs_50d_ma": pct(price, ma50),
        "rsi14": rsi14,
        "swing_low_20d": round(swing_low_20d, 2) if swing_low_20d is not None else None,
        # Earnings timing (best-effort, see comment above)
        "next_earnings_date": next_earnings_date,
        "days_to_earnings": days_to_earnings,
        "earnings_date_confirmed": earnings_date_confirmed,
    }
    return out


DEFAULT_OUT_DIR = os.path.join(".cache", "stocks-advisor", "fundamentals")


def main():
    args = sys.argv[1:]
    usage = "usage: fundamentals.py <input.json> [--out-dir DIR]  (input: {\"symbol\":\"AVGO\",\"period\":\"1y\"})"

    out_dir = None
    if "--out-dir" in args:
        i = args.index("--out-dir")
        if i + 1 >= len(args):
            sys.exit(usage)
        out_dir = args[i + 1]
        del args[i : i + 2]

    if not args:
        sys.exit(usage)

    path = args[0]
    with open(path) as f:
        spec = json.load(f)

    symbol = spec["symbol"].upper().strip()
    period = spec.get("period", "1y")

    # Guard against the space-joined-ticker-list bug: a caller that accidentally
    # passes "CRM GOOG ABBV ..." as one symbol must fail loudly here, not create
    # a garbage-named output file.
    if not symbol or any(ch.isspace() for ch in symbol) or "," in symbol:
        sys.exit(
            f"error: symbol {symbol!r} looks like multiple tickers, not one. "
            "Run this script once per ticker with a single-symbol input JSON."
        )

    try:
        out = fundamentals(symbol, period)
    except Exception as e:
        out = {"symbol": symbol, "error": f"{type(e).__name__}: {e}"}

    out_dir = out_dir or DEFAULT_OUT_DIR
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, f"{symbol}.out.json")
    with open(out_path, "w") as f:
        json.dump(out, f, indent=2)
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
