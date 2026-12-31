#!/usr/bin/env python3
"""alert-smart-money-trades: daily check for NEW trades by Trump, Pelosi and Berkshire Hathaway
in stocks the user holds or watches. Prints a block the chat run relays verbatim and sends one Telegram message.

Sources (all free, no login; trade parsers are vendored from stocks-report as smart_money_sources.py):
  Trump     GetSignal president-trades.json (OGE 278-T) + CREW table
  Pelosi    House Clerk YYYYFD.zip index -> PTR PDFs (pdftotext)
  Berkshire SEC EDGAR submissions JSON (CIK 0001067983): 13F-HR (latest vs previous quarter),
            Form 4 where Berkshire is a reporting owner, SC 13D/13G where Berkshire files on another company.

Usage: python3 smart_money_alert.py [--holdings PATH] [--state PATH] [--dry-run] [--test-notify]
Exit 0 = ran (even with n/d sources); 2 = every source failed (nothing checked).
"""
import argparse
import datetime as dt
import json
import os
import re
import shlex
import subprocess
import sys
import time
import xml.etree.ElementTree as ET

import importlib.util as _private_importlib
import os as _private_os

_private_spec = _private_importlib.spec_from_file_location(
    "_private_config_alert_smart_money_trades",
    _private_os.path.join(_private_os.path.dirname(_private_os.path.realpath(__file__)), '../private_config.py'))
_private_config = _private_importlib.module_from_spec(_private_spec)
_private_spec.loader.exec_module(_private_config)


HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import smart_money_sources as S  # noqa: E402

BRK_CIK = "0001067983"
SEC_UA = "alert-smart-money-trades research contact@example.com"
SUBMISSIONS = f"https://data.sec.gov/submissions/CIK{BRK_CIK}.json"
SEC_ARCHIVE = "https://www.sec.gov/Archives/edgar/data/1067983"
HOME = os.path.expanduser("~")
DEFAULT_STATE = os.path.join(HOME, ".cache/alert-smart-money-trades/state.json")
DEFAULT_CACHE = os.path.join(HOME, ".cache/alert-smart-money-trades/cache")
DEFAULT_NOTIFY = os.path.join(HOME, ".config/alert-smart-money-trades/notify.json")
DEFAULT_HOLDINGS = [os.path.join(HOME, ".config/alert-smart-money-trades/holdings.json"),
                    os.path.join(HERE, "..", "config", "holdings.json")]
POOL_DIR = os.path.join(HOME, os.path.expanduser(_private_config.get('MARKET_DATA_DIR', '.config/alert-smart-money-trades/market-data')))  # same root convergence.py reads
TODAY = dt.date.today()

ALWAYS_REFRESH = ("getsignal_president_trades.json", "crew_trump_trades.json")


# ------------------------------------------------------------------ helpers
def fmt_date(iso):
    try:
        d = dt.date.fromisoformat(str(iso)[:10])
    except ValueError:
        return str(iso)
    return d.strftime("%b %-d") if d.year == TODAY.year else d.strftime("%b %-d, %Y")


def short(n):
    n = float(n)
    if n >= 1e9:
        return f"${n/1e9:.1f}B".replace(".0B", "B")
    if n >= 1e6:
        return f"${n/1e6:.1f}M".replace(".0M", "M")
    if n >= 1e3:
        return f"${n/1e3:.0f}K"
    return f"${n:,.0f}"


def amount_text(t):
    lo, hi, mid = t.get("lo"), t.get("hi"), t.get("mid")
    if mid is None:
        return "amount n/d"
    if lo == hi:
        return f"about ${mid:,.0f}"
    return f"${lo:,.0f}–${hi:,.0f} (midpoint ${mid:,.0f})"


def short_amount(t):
    lo, hi = t.get("lo"), t.get("hi")
    if t.get("mid") is None:
        return "an undisclosed amount of"
    if lo == hi:
        return f"about {short(lo)}"
    a, b = short(lo), short(hi)
    if a[-1] == b[-1] and a[-1] in "MKB":
        return f"{a[:-1]}–{b[1:]}"
    return f"{a}–{b[1:]}" if b.startswith("$") else f"{a}–{b}"


def load_json(path, default):
    try:
        return json.load(open(path))
    except (OSError, ValueError):
        return default


def sec_get(url):
    time.sleep(0.15)
    b, _ = S.http_get(url, headers={"User-Agent": SEC_UA, "Accept-Encoding": "identity"})
    return b


def strip_ns(root):
    for e in root.iter():
        if isinstance(e.tag, str) and "}" in e.tag:
            e.tag = e.tag.split("}", 1)[1]
    return root


def txt(e, path, default=""):
    x = e.find(path) if e is not None else None
    return (x.text or "").strip() if x is not None and x.text else default


class Holdings:
    def __init__(self, path):
        d = load_json(path, None)
        if d is None:
            raise SystemExit(f"n/d: holdings config not readable at {path}")
        self.path = path
        self.aliases = {k.upper(): v.upper() for k, v in d.get("aliases", {}).items()}
        self.aliases.setdefault("GOOGL", "GOOG")
        self.held = {self.canon(t) for t in d.get("held", [])}
        self.watch = {self.canon(t) for t in d.get("watchlist", [])}
        self.all = self.held | self.watch

    def canon(self, t):
        t = (t or "").upper().strip()
        return self.aliases.get(t, t)

    def tag(self, t):
        return "you hold" if t in self.held else "on your watchlist"


# ------------------------------------------------------------------ sources
def patch_cache():
    """Daily run: refresh the feeds that change, keep downloaded PDFs and filings cached."""
    orig = S.cached

    def cached(cache_dir, name, fetch, refresh=False):
        p = os.path.join(cache_dir, name)
        force = refresh or name in ALWAYS_REFRESH or (re.match(r"house_\d{4}FD\.zip$", name) is not None) or \
            (name == "sec_company_tickers.json" and os.path.exists(p) and time.time() - os.path.getmtime(p) > 7 * 86400)
        return orig(cache_dir, name, fetch, force)
    S.cached = cached


def trade(person, source, ticker, action, lo, hi, mid, trade_date, filed, filing_id, url, note, extra_key="", kind="trade"):
    return dict(person=person, source=source, ticker=ticker, action=action, lo=lo, hi=hi, mid=mid, trade_date=trade_date,
                filed=filed, filing_id=filing_id, url=url, note=note, kind=kind, extra=extra_key)


def src_trump(log, h, cache, start, end):
    rows, flags = [], None
    resolver = S.TickerResolver(log, cache, False)
    try:
        trades, ok_gs, ok_crew = S.build_trump_trades(log, resolver, cache, False, start, end)
    except Exception as e:  # noqa: BLE001
        return None, f"{type(e).__name__}: {e}"
    if not (ok_gs or ok_crew):
        return None, "GetSignal and CREW both failed"
    for t in trades:
        tk = h.canon(t["ticker"])
        if not tk or tk not in h.all or t["category"] not in ("stock", "fund", "option"):
            continue
        filed = t["filed"] if t["filed"] and t["filed"] != "n/d" else ""
        rows.append(trade("Trump", "trump", tk, t["action"], t["range_low"], t["range_high"], t["midpoint"], t["trade_date"], filed,
                          f"OGE278T-{filed or 'nofiled'}", "https://www.citizensforethics.org/reports-investigations/crew-investigations/tracking-trumps-tens-of-thousands-of-stock-trades/",
                          f"{t['source']}; filing link is the CREW table that lists the OGE 278-T"))
    note = "GetSignal ok" if ok_gs else "GetSignal n/d"
    note += ", CREW ok" if ok_crew else ", CREW n/d"
    return rows, note


def src_pelosi(log, h, cache, start, end, fetch_from):
    try:
        trades, filings, ok_primary, _ = S.build_pelosi_trades(log, cache, False, start, end, fetch_from=fetch_from)
    except Exception as e:  # noqa: BLE001
        return None, f"{type(e).__name__}: {e}"
    fails = [i for i in log.items if i["role"].startswith(("Pelosi", "House filings")) and i["status"] == "FAILED"]
    if not trades and not filings:
        return None, "; ".join(f"{i['source']}: {i['detail']}" for i in fails[-2:]) or "no House index"
    rows = []
    for t in trades:
        tk = h.canon(t["ticker"])
        if not tk or tk not in h.all or t["category"] not in ("stock", "fund", "option") or t["action"] == "exchange":
            continue
        gift = t["action"] == "sell_gift"
        action = "sell" if gift else t["action"]
        note = ("gift or donation, " if gift else "") + (f"option, " if t["category"] == "option" else "") + (t.get("note") or "")[:100]
        doc = t["source"].split()[-1]
        rows.append(trade("Pelosi", "pelosi", tk, action, t["range_low"], t["range_high"], t["midpoint"], t["trade_date"], t["filed"],
                          f"HOUSEPTR-{doc}", t.get("url") or S.HOUSE_PTR_PDF.format(year=dt.date.fromisoformat(t["filed"]).year, doc=doc),
                          note.strip(", "), extra_key=f"{t.get('owner','')}"))
    n_ptr = len({r['filing_id'] for r in rows})
    return rows, ("primary House PTR parse" if ok_primary else "fallback publicfilings.org (PTR ranges)") + f", {len(filings)} filings for member"


def parse_13f(xml_bytes):
    root = strip_ns(ET.fromstring(xml_bytes))
    out = []
    for it in root.iter("infoTable"):
        out.append(dict(name=txt(it, "nameOfIssuer"), cusip=txt(it, "cusip"), value=float(txt(it, "value") or 0),
                        shares=float(txt(it, "shrsOrPrnAmt/sshPrnamt") or 0), kind=txt(it, "shrsOrPrnAmt/sshPrnamtType"),
                        putcall=txt(it, "putCall")))
    return out


def src_berkshire(log, h, cache, window_days, resolver):
    """-> (rows, note) for 13F, Form 4 and 13D/G; rows is None only when EDGAR itself is unreachable."""
    try:
        sub = json.loads(sec_get(SUBMISSIONS))
    except Exception as e:  # noqa: BLE001
        return None, f"EDGAR submissions JSON: {e}"
    rec = sub["filings"]["recent"]
    filings = [dict(form=rec["form"][i], filed=rec["filingDate"][i], report=rec["reportDate"][i], acc=rec["accessionNumber"][i],
                    doc=rec["primaryDocument"][i]) for i in range(len(rec["form"]))]
    rows, notes = [], []
    cutoff = (TODAY - dt.timedelta(days=window_days)).isoformat()

    def idx_url(f):
        return f"{SEC_ARCHIVE}/{f['acc'].replace('-', '')}/{f['acc']}-index.htm"

    # ---- 13F-HR: latest vs previous quarter
    try:
        f13 = [f for f in filings if f["form"] == "13F-HR"][:2]
        if len(f13) < 2:
            raise RuntimeError("fewer than two 13F-HR filings in EDGAR recent list")
        tables = []
        for f in f13:
            ck = os.path.join(cache, f"brk13f_{f['acc']}.json")
            if os.path.exists(ck):
                tables.append(json.load(open(ck)))
                continue
            ix = json.loads(sec_get(f"{SEC_ARCHIVE}/{f['acc'].replace('-', '')}/index.json"))
            names = [x["name"] for x in ix["directory"]["item"] if x["name"].lower().endswith(".xml") and x["name"] != "primary_doc.xml"]
            if not names:
                raise RuntimeError(f"no infotable XML in {f['acc']}")
            tab = parse_13f(sec_get(f"{SEC_ARCHIVE}/{f['acc'].replace('-', '')}/{names[0]}"))
            json.dump(tab, open(ck, "w"))
            tables.append(tab)

        # fallback: 13F abbreviations ("OCCIDENTAL PETE CORP") matched against the SEC title of tickers you hold or watch only
        title_by_tk = {}
        try:
            b, _ = S.cached(cache, "sec_company_tickers.json", lambda: sec_get(S.SEC_TICKERS))
            for v in json.loads(b).values():
                tkc = h.canon(v["ticker"])
                if tkc in h.all:
                    title_by_tk.setdefault(tkc, S.norm_name(v["title"]))
        except Exception:  # noqa: BLE001
            pass

        def title_match(name):
            nm = S.norm_name(name)
            if len(nm) < 5:
                return ""
            hits = [t for t, ti in title_by_tk.items() if ti and (ti == nm or ti.startswith(nm) or nm.startswith(ti))]
            return hits[0] if len(hits) == 1 else ""

        def by_ticker(tab):
            d, unres = {}, 0
            for r in tab:
                if r["putcall"] or r["kind"] != "SH":
                    continue
                tk, kind = resolver.resolve(r["name"])
                tk = h.canon(tk)
                if not tk or kind != "stock":
                    tk, kind = title_match(r["name"]), "stock"
                if not tk:
                    unres += 1
                    continue
                e = d.setdefault(tk, dict(shares=0.0, value=0.0))
                e["shares"] += r["shares"]
                e["value"] += r["value"]
            return d, unres
        cur, u1 = by_ticker(tables[0])
        prev, u2 = by_ticker(tables[1])
        notes.append(f"13F {f13[0]['report']} vs {f13[1]['report']} ok ({len(cur)} names mapped, {u1} lines without a stock ticker)")
        f = f13[0]
        for tk in sorted(h.all):
            c, p = cur.get(tk, dict(shares=0, value=0)), prev.get(tk, dict(shares=0, value=0))
            if c["shares"] == p["shares"]:
                continue
            d = c["shares"] - p["shares"]
            if p["shares"] and abs(d) / p["shares"] < 0.01:
                continue
            px = (c["value"] / c["shares"]) if c["shares"] else (p["value"] / p["shares"])
            amt = abs(d) * px
            kind = "new position" if not p["shares"] else "exited" if not c["shares"] else ("added" if d > 0 else "reduced")
            rows.append(trade("Berkshire", "berkshire", tk, "buy" if d > 0 else "sell", amt, amt, amt, f["report"], f["filed"],
                              f"BRK13F-{f['acc']}", idx_url(f),
                              f"13F-HR {kind}: {abs(d):,.0f} shares ({'+' if d > 0 else '-'}{abs(d)/p['shares']*100:.0f}%)" if p["shares"] else f"13F-HR {kind}: {abs(d):,.0f} shares",
                              kind="13f", extra_key=kind))
    except Exception as e:  # noqa: BLE001
        notes.append(f"13F n/d: {type(e).__name__}: {e}")

    # ---- Form 4 and 13D/G where Berkshire is the reporting owner / filer
    sec_titles = {}
    try:
        b, _ = S.cached(cache, "sec_company_tickers.json", lambda: sec_get(S.SEC_TICKERS))
        for v in json.loads(b).values():
            sec_titles[str(v["cik_str"]).zfill(10)] = v["ticker"]
    except Exception as e:  # noqa: BLE001
        notes.append(f"SEC ticker table n/d: {e}")
    cand = sorted([f for f in filings if f["filed"] >= cutoff and (f["form"] in ("4", "4/A") or re.match(r"(SC |SCHEDULE )13[DG]", f["form"]))],
                  key=lambda f: (f["filed"], f["acc"]))
    nfetch = nfail = 0
    dg_last = {}
    for f in cand:
        ck = os.path.join(cache, f"brk_{f['acc']}.xml")
        try:
            if os.path.exists(ck):
                xml = open(ck, "rb").read()
            else:
                xml = sec_get(f"{SEC_ARCHIVE}/{f['acc'].replace('-', '')}/{f['doc'].split('/')[-1]}")
                open(ck, "wb").write(xml)
                nfetch += 1
            root = strip_ns(ET.fromstring(xml))
            if f["form"].startswith("4"):
                owners = [txt(o, "reportingOwnerId/rptOwnerCik") for o in root.findall("reportingOwner")]
                if BRK_CIK not in owners:
                    continue
                issuer_cik, sym = txt(root, "issuer/issuerCik"), txt(root, "issuer/issuerTradingSymbol")
                tk = h.canon(sym) or h.canon(sec_titles.get(issuer_cik.zfill(10), ""))
                if issuer_cik == BRK_CIK or tk not in h.all:
                    continue
                agg = {}
                for tr in root.findall("nonDerivativeTable/nonDerivativeTransaction"):
                    code = txt(tr, "transactionCoding/transactionCode")
                    if code not in ("P", "S"):
                        continue
                    sh = float(txt(tr, "transactionAmounts/transactionShares/value") or 0)
                    px = float(txt(tr, "transactionAmounts/transactionPricePerShare/value") or 0)
                    d = txt(tr, "transactionDate/value")
                    e = agg.setdefault((d, code), [0.0, 0.0])
                    e[0] += sh
                    e[1] += sh * px
                for (d, code), (sh, val) in agg.items():
                    rows.append(trade("Berkshire", "berkshire", tk, "buy" if code == "P" else "sell", val, val, val, d, f["filed"],
                                      f"BRKF4-{f['acc']}", idx_url(f), f"Form 4 open-market {'purchase' if code == 'P' else 'sale'} of {sh:,.0f} shares",
                                      kind="form4", extra_key=code))
            else:
                icik = (txt(root, ".//issuerCIK") or txt(root, ".//issuerCik")).zfill(10)
                iname = txt(root, ".//issuerName")
                people = [e.text.strip() for e in root.iter("reportingPersonCIK") if e.text]
                filer = txt(root, "headerData/filerInfo/filer/filerCredentials/cik")
                if icik == BRK_CIK or (BRK_CIK not in people and filer != BRK_CIK):
                    continue
                tk = h.canon(sec_titles.get(icik, "")) or h.canon(resolver.resolve(iname)[0])
                vals = [float(e.text) for e in root.iter() if e.tag in ("aggregateAmountOwned", "reportingPersonBeneficiallyOwnedAggregateNumberOfShares") and e.text and re.match(r"^[\d.,]+$", e.text.strip())]
                shares = max(vals) if vals else None
                pcts = [e.text.strip() for e in root.iter() if e.tag in ("percentOfClass", "classPercent") and e.text and re.match(r"^[\d.]+$", e.text.strip())]
                pct = pcts[vals.index(shares)] if vals and len(pcts) == len(vals) else (pcts[0] if pcts else "n/d")
                ev = txt(root, ".//eventDateRequiresFilingThisStatement") or txt(root, ".//dateOfEvent")
                m = re.match(r"(\d\d)/(\d\d)/(\d{4})", ev)
                f["event"] = f"{m.group(3)}-{m.group(1)}-{m.group(2)}" if m else ""
                if not tk:
                    continue
                prev = dg_last.get(tk)
                if shares is not None:
                    dg_last[tk] = shares
                if tk not in h.all:
                    continue
                if prev is None or shares is None:
                    action, note = "update", f"{f['form']}: Berkshire reports {shares:,.0f} shares ({pct}% of class)" if shares else f"{f['form']}: ownership report"
                else:
                    action = "buy" if shares > prev else "sell" if shares < prev else "update"
                    note = f"{f['form']}: Berkshire now reports {shares:,.0f} shares ({pct}% of class), previously {prev:,.0f}"
                rows.append(trade("Berkshire", "berkshire", tk, action, None, None, None, f.get("event") or f["filed"], f["filed"],
                                  f"BRK13DG-{f['acc']}", idx_url(f), note, kind="13dg", extra_key=f["form"]))
        except Exception as e:  # noqa: BLE001
            nfail += 1
            notes.append(f"{f['form']} {f['acc']} n/d: {type(e).__name__}: {e}")
    notes.append(f"Form 4 and 13D/G: {len(cand)} filings since {cutoff}, {nfetch} fetched, {nfail} failed")
    return rows, "; ".join(notes)


# ------------------------------------------------------------------ keys, state, output
def make_keys(rows):
    seen = {}
    for r in rows:
        base = f"{r['source']}|{r['filing_id']}|{r['ticker']}|{r['trade_date']}|{r['action']}|{r['kind']}|{r['extra']}|{r['lo']}-{r['hi']}"
        n = seen.get(base, 0) + 1
        seen[base] = n
        r["key"] = base if n == 1 else f"{base}#{n}"
    return rows


def context_line(r):
    who = r["person"]
    verb = {"buy": "bought", "sell": "sold"}.get(r["action"], "reported")
    if r["kind"] == "13f":
        what = r["note"].split(": ", 1)[1] if ": " in r["note"] else ""
        return f"{who} 13F change in {r['ticker']}: {what.replace('shares', 'shares', 1)}, worth about {short(r['mid'])}. Quarter ending {fmt_date(r['trade_date'])}, filed {fmt_date(r['filed'])}."
    if r["kind"] == "13dg":
        return f"{who} filed a {r['extra']} on {r['ticker']}: {r['note'].split(': ', 1)[1]}. Filed {fmt_date(r['filed'])}."
    if r["kind"] == "form4":
        return f"{who} {verb} about {short(r['mid'])} of {r['ticker']} on the open market (Form 4), trade {fmt_date(r['trade_date'])}, filed {fmt_date(r['filed'])}."
    many = f"{r['n']} trades, " if r.get("n", 1) > 1 else ""
    when = fmt_date(r["trade_date"]) + (f" to {fmt_date(r['trade_date_end'])}" if r.get("trade_date_end") not in (None, r["trade_date"]) else "")
    return f"{who} {verb} {short_amount(r)} {r['ticker']} ({many}trade {when}), filed {fmt_date(r['filed'])}."


def group_rows(new):
    """Same person, ticker, direction and filing -> one line (the keys stay per trade for dedupe)."""
    g = {}
    for r in new:
        k = (r["person"], r["ticker"], r["action"], r["filing_id"], r["kind"], r["extra"] if r["kind"] != "trade" else "")
        if k not in g:
            g[k] = dict(r, n=0, dates=[])
        e = g[k]
        e["n"] += 1
        e["dates"].append(r["trade_date"])
        if e["n"] > 1 and r["mid"] is not None and e["mid"] is not None:
            e["lo"] += r["lo"]; e["hi"] += r["hi"]; e["mid"] += r["mid"]
    for e in g.values():
        e["trade_date"] = min(e["dates"])
        e["trade_date_end"] = max(e["dates"])
    return list(g.values())


def render_block(new, h, status, limit=None):
    grp = group_rows(new)
    lines = [f"=== SMART-MONEY TRADE ALERT {TODAY.isoformat()} (relay verbatim) ===",
             f"{len(new)} new trade{'s' if len(new) != 1 else ''} ({len(grp)} line{'s' if len(grp) != 1 else ''}) by Trump, Pelosi or Berkshire in stocks you hold or watch."]
    for i, r in enumerate(grp, 1):
        verb = {"buy": "BOUGHT", "sell": "SOLD"}.get(r["action"], "REPORTED")
        multi = f" ({r['n']} trades combined)" if r["n"] > 1 else ""
        td = fmt_date(r["trade_date"]) + (f" to {fmt_date(r['trade_date_end'])}" if r["trade_date_end"] != r["trade_date"] else "")
        lines += [f"{i}. {r['person']} {verb} {r['ticker']} ({h.tag(r['ticker'])}){multi}",
                  f"   Amount: {amount_text(r)}",
                  f"   Trade date: {td}; filing date: {fmt_date(r['filed'])}",
                  f"   {context_line(r)}",
                  f"   Filing: {r['url']}"]
    for name, rows, why in status:
        if rows is None:
            lines.append(f"n/d: {name}: {why}")
    lines.append("Disclosures lag the trade by days to weeks, and amounts are ranges. Educational only, not advice.")
    lines.append("=== END SMART-MONEY TRADE ALERT ===")
    return "\n".join(lines)


def telegram_text(block, limit=3800):
    if len(block) <= limit:
        return block
    cut = block[:limit].rsplit("\n", 1)[0]
    return cut + "\n... more lines in the chat message (Telegram length limit)."


def telegram_send(text, cfg_path):
    cfg = load_json(cfg_path, {})
    cmd = cfg.get("notify_cmd") or (shlex.split(os.environ["SMART_MONEY_NOTIFY_CMD"]) if os.environ.get("SMART_MONEY_NOTIFY_CMD") else None)
    chat = cfg.get("chat_id") or os.environ.get("SMART_MONEY_CHAT_ID")
    if not chat:
        return f"TELEGRAM PENDING: no chat_id (set it in {cfg_path} or SMART_MONEY_CHAT_ID)"
    if not cmd:
        return f"TELEGRAM PENDING: no notify_cmd (set it in {cfg_path} or SMART_MONEY_NOTIFY_CMD)"
    try:
        r = subprocess.run(list(cmd) + [str(chat), text], capture_output=True, text=True, timeout=60)
    except Exception as e:  # noqa: BLE001
        return f"NOTIFY FAILED: {type(e).__name__}"
    if r.returncode != 0:
        return f"NOTIFY FAILED: {(r.stderr.strip() or r.stdout.strip())[:200]}"
    return "TELEGRAM SENT"


def pool_paths(pool_dir):
    def p(env, rel):
        return os.environ.get(env) or os.path.join(pool_dir, rel)
    return {"all": p("SMART_MONEY_LOG", "smart-money/trades.jsonl"),
            "congress": p("CONGRESS_LEDGER", "congress/recommended.jsonl"),
            "13f": p("THIRTEENF_LEDGER", "13f/recommended.jsonl"),
            "13d": p("THIRTEEND_LEDGER", "13d/recommended.jsonl"),
            "form4": p("FORM4_LEDGER", "form4/recommended.jsonl")}


def append_pool(rows, pool_dir, seeded):
    """One line per trade in the full log; buys also go to the ledgers this skill's signal-convergence check reads
    (it counts buys: congress, 13f, 13d, form4). Fields match convergence.py: ticker, date (ISO), note."""
    paths = pool_paths(pool_dir)
    for r in rows:
        line = dict(ticker=r["ticker"], date=r["filed"] or r["trade_date"], ts=dt.datetime.now().astimezone().isoformat(timespec="seconds"),
                    person=r["person"], action=r["action"], trade_date=r["trade_date"], filed=r["filed"],
                    amount_low=r["lo"], amount_high=r["hi"], midpoint=r["mid"], url=r["url"], key=r["key"], seeded=seeded,
                    note=f"{context_line(r)}", source="alert-smart-money-trades")
        targets = ["all"]
        if r["action"] == "buy":
            targets.append({"13f": "13f", "form4": "form4", "13dg": "13d"}.get(r["kind"], "congress"))
        for t in targets:
            os.makedirs(os.path.dirname(paths[t]), exist_ok=True)
            with open(paths[t], "a") as fh:
                fh.write(json.dumps(line) + "\n")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--holdings")
    ap.add_argument("--state", default=DEFAULT_STATE)
    ap.add_argument("--cache-dir", default=DEFAULT_CACHE)
    ap.add_argument("--notify-config", default=DEFAULT_NOTIFY)
    ap.add_argument("--pool-dir", default=POOL_DIR)
    ap.add_argument("--window-days", type=int, default=180, help="trade-date window read from Trump and Pelosi sources")
    ap.add_argument("--max-age-days", type=int, default=60, help="a trade filed longer ago than this never alerts (re-filed or amended copies)")
    ap.add_argument("--dry-run", action="store_true", help="print only: no state, pool or Telegram writes")
    ap.add_argument("--test-notify", action="store_true", help="send the one labeled setup test message and exit")
    a = ap.parse_args()

    if a.test_notify:
        msg = "test: smart-money trade alert setup. If you can read this, Telegram delivery works. No trade is being reported."
        print(telegram_send(msg, a.notify_config))
        return 0
    hp = a.holdings or next((p for p in DEFAULT_HOLDINGS if os.path.exists(p)), None)
    if not hp:
        print("n/d: no holdings config found")
        return 2
    h = Holdings(hp)
    os.makedirs(a.cache_dir, exist_ok=True)
    patch_cache()
    log = S.SourceLog()
    state = load_json(a.state, {"seeded": {}, "alerted": {}})
    start = (TODAY - dt.timedelta(days=a.window_days)).isoformat()
    end = TODAY.isoformat()
    resolver = S.TickerResolver(log, a.cache_dir, False)

    status, per_src = [], {}
    for name, fn in (("Trump (GetSignal + CREW)", lambda: src_trump(log, h, a.cache_dir, start, end)),
                     ("Pelosi (House Clerk PTR)", lambda: src_pelosi(log, h, a.cache_dir, start, end, start)),
                     ("Berkshire (SEC EDGAR)", lambda: src_berkshire(log, h, a.cache_dir, 120, resolver))):
        try:
            rows, note = fn()
        except Exception as e:  # noqa: BLE001
            rows, note = None, f"{type(e).__name__}: {e}"
        key = name.split()[0].lower()
        status.append((name, rows, note if rows is None else note))
        per_src[key] = rows
    for name, rows, note in status:
        print(f"[{'ok' if rows is not None else 'n/d':>4}] {name}: {note}")
    if all(v is None for v in per_src.values()):
        print("n/d: every source failed, nothing was checked")
        return 2

    cutoff = (TODAY - dt.timedelta(days=a.max_age_days)).isoformat()
    new, seeded_rows, seed_sources = [], [], []
    for src, rows in per_src.items():
        if rows is None:
            continue
        make_keys(rows)
        first = src not in state["seeded"]
        for r in rows:
            if r["key"] in state["alerted"]:
                continue
            (seeded_rows if first else new).append(r)
        if first:
            seed_sources.append(src)
    new = [r for r in new if (r["filed"] or r["trade_date"]) >= cutoff]
    new.sort(key=lambda r: (r["filed"] or r["trade_date"], r["person"]))

    now = dt.datetime.now().astimezone().isoformat(timespec="seconds")
    if seed_sources:
        recent = sorted(seeded_rows, key=lambda r: (r["filed"] or r["trade_date"]), reverse=True)
        print(f"SEED RUN for {', '.join(seed_sources)}: recorded {len(seeded_rows)} existing matching trades silently; no alert sent.")
        shown = {}
        for r in recent:
            if shown.get(r["person"], 0) < 2:
                shown[r["person"]] = shown.get(r["person"], 0) + 1
                print(f"  most recent {r['person']}: {context_line(r)}")
        if not recent:
            print("  no matching trades in the window.")
    if not new:
        if not seed_sources:
            print("smart-money: quiet. No new Trump, Pelosi or Berkshire trades in your stocks since the last run.")
    else:
        block = render_block(new, h, status)
        print(block)
        if not a.dry_run:
            print(telegram_send(telegram_text(block), a.notify_config))
    if not a.dry_run:
        for r in seeded_rows + new:
            state["alerted"][r["key"]] = dict(at=now, seed=r in seeded_rows, summary=context_line(r)[:160])
        for s in seed_sources:
            state["seeded"][s] = now
        os.makedirs(os.path.dirname(a.state), exist_ok=True)
        json.dump(state, open(a.state, "w"), indent=1)
        recent_seed = [r for r in seeded_rows if (r["filed"] or r["trade_date"]) >= (TODAY - dt.timedelta(days=14)).isoformat()]
        append_pool(recent_seed, a.pool_dir, True)
        append_pool(new, a.pool_dir, False)
    return 0


if __name__ == "__main__":
    sys.exit(main())
