"""Source readers for build_smart_money_pies.py: Trump (OGE 278-T + 278e) and Pelosi (House PTR + annual FD).

Everything here is free, public and needs no login. Nothing is invented: a source that fails
is logged in SourceLog with the reason, and the caller shows n/d.

Trump  trades   : GetSignal president-trades.json (rows carry tickers) -> CREW wpDataTable (cross-check,
                  plus rows GetSignal does not cover: before its first date, or newer filings).
Trump  holdings : OGE Form 278e annual report, Part 6 (investment accounts), text layer of the OGE PDF.
Pelosi trades   : House Clerk FD index zip (XML) -> PTR PDFs (text PDFs) parsed with pdftotext -layout.
                  Fallback: publicfilings.org member page (same PTRs, ranges only).
Pelosi holdings : House Clerk annual report ("O" filing), Schedule A, same pdftotext route.
"""
import collections
import csv
import datetime as dt
import io
import json
import os
import re
import subprocess
import time
import urllib.error
import urllib.parse
import urllib.request
import zipfile

UA = "Mozilla/5.0 (X11; Linux x86_64) stocks-report-smart-money/1.0"

GETSIGNAL_URL = "https://getsignal.finance/data/president-trades.json"
CREW_PAGE = "https://www.citizensforethics.org/reports-investigations/crew-investigations/tracking-trumps-tens-of-thousands-of-stock-trades/"
CREW_AJAX = "https://www.citizensforethics.org/wp-admin/admin-ajax.php?action=get_wdtable&table_id=124"
OGE_ANNOUNCE = "https://www.oge.gov/web/OGE.nsf/Resources/Now+Available:+The+President%E2%80%99s+and+Vice+President%E2%80%99s+certified+annual+financial+disclosure+reports"
OGE_ANNUAL_FALLBACKS = [
    "https://oge.box.com/shared/static/zycb5i2ny8kssm51uzqm8ygyq2zkpkqq.pdf",
    "https://extapps2.oge.gov/201/Presiden.nsf/PAS+Index/69AEAA9D7455ACD585258E27002DDEE1/$FILE/Donald-J-Trump-2026-278ANNUAL.pdf",
]
HOUSE_ZIP = "https://disclosures-clerk.house.gov/public_disc/financial-pdfs/{year}FD.zip"
HOUSE_PTR_PDF = "https://disclosures-clerk.house.gov/public_disc/ptr-pdfs/{year}/{doc}.pdf"
HOUSE_FD_PDF = "https://disclosures-clerk.house.gov/public_disc/financial-pdfs/{year}/{doc}.pdf"
PUBLICFILINGS = "https://publicfilings.org/congress/members/{bioguide}/"
SEC_TICKERS = "https://www.sec.gov/files/company_tickers.json"

# Ticker fixes for names GetSignal leaves unmapped (from the Dec 9, 2026 reference run) plus dual-class names.
NAME_FIX = {
    "BROADRIDGE FINL SOLUTION": "BR", "IRON MTN INC NEW REIT": "IRM", "AXT INC": "AXTI", "MC CORMICK & CO INC": "MKC",
    "ZOOM COMMUNICATIONS INC": "ZM", "HONEYWELL AEROSPACE INC": "HONA", "PULTOGROUP INC": "PHM", "GENERAL ELEC CO": "GE",
    "LAM RESH CORP": "LRCX", "QUALM INC": "QCOM", "WABTEC": "WAB", "WHIRLPOOL CORP": "WHR", "VERSANT MEDIA GROUP INC": "VSNT",
    "IBM CORP": "IBM", "DIGITAL REALTY TRUST INC": "DLR", "MONDELEZ INTL INC": "MDLZ", "QNITY ELECTRONICS INC": "Q",
    "ALPHABET INC CAP STK CL C": "GOOG", "ALPHABET INC CL C": "GOOG", "ALPHABET INC CLASS C": "GOOG",
    "ALPHABET INC CL A": "GOOGL", "ALPHABET INC CLASS A": "GOOGL", "ALPHABET INC": "GOOG",
}


class SourceError(Exception):
    pass


class SourceLog:
    """Collects what every source did, for sources.md and the JSON summary."""

    def __init__(self):
        self.items = []

    def add(self, role, name, url, status, detail=""):
        self.items.append(dict(role=role, source=name, url=url, status=status, detail=detail))
        print(f"[{status:>6}] {role}: {name} - {detail}")

    def ok(self, role, name, url, detail=""):
        self.add(role, name, url, "ok", detail)

    def fail(self, role, name, url, detail=""):
        self.add(role, name, url, "FAILED", detail)

    def note(self, role, name, url, detail=""):
        self.add(role, name, url, "note", detail)


# ------------------------------------------------------------------ http
def http_get(url, data=None, headers=None, retries=3, timeout=60):
    h = {"User-Agent": UA, "Accept": "*/*"}
    if headers:
        h.update(headers)
    last = None
    for i in range(retries):
        try:
            req = urllib.request.Request(url, data=data, headers=h)
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read(), dict(r.headers)
        except urllib.error.HTTPError as e:
            last = f"HTTP {e.code}"
            if e.code in (403, 404, 401):
                break
        except Exception as e:  # noqa: BLE001
            last = f"{type(e).__name__}: {e}"
        time.sleep(1.5 * (i + 1))
    raise SourceError(f"{url} -> {last}")


def cached(cache_dir, name, fetch, refresh=False):
    """Return bytes from cache_dir/name or fetch() and store them."""
    p = os.path.join(cache_dir, name)
    if os.path.exists(p) and not refresh and os.path.getsize(p) > 0:
        return open(p, "rb").read(), True
    b = fetch()
    os.makedirs(cache_dir, exist_ok=True)
    open(p, "wb").write(b)
    return b, False


def pdf_text(pdf_path):
    try:
        out = subprocess.run(["pdftotext", "-layout", pdf_path, "-"], capture_output=True, timeout=300)
    except FileNotFoundError:
        raise SourceError("pdftotext (poppler-utils) is not installed")
    if out.returncode != 0 and not out.stdout:
        raise SourceError(f"pdftotext failed: {out.stderr.decode()[:200]}")
    return out.stdout.decode("utf-8", "replace")


# ------------------------------------------------------------------ amounts
def parse_amount(s):
    """Disclosure range text -> (low, high, midpoint, flag). Midpoint of the disclosed range."""
    s = s.strip()
    if re.match(r"None\b", s, re.I) or re.match(r"\$?0\b", s):
        return 0, 0, 0.0, "none"
    m = re.match(r"Over \$([\d,]+)", s, re.I)
    if m:
        lo = float(m.group(1).replace(",", ""))
        return lo, None, lo, "open-ended (midpoint = lower bound)"
    nums = [float(x.replace(",", "")) for x in re.findall(r"\$?([\d,]+(?:\.\d+)?)", s) if x.replace(",", "")]
    if len(nums) >= 2:
        return nums[0], nums[1], (nums[0] + nums[1]) / 2, ""
    if len(nums) == 1:
        return nums[0], nums[0], nums[0], "single value"
    raise ValueError(f"cannot parse amount {s!r}")


# ------------------------------------------------------------------ names and tickers
_SUFFIX = re.compile(r"\b(INC|INCORPORATED|CORP|CORPORATION|CO|COMPANY|LTD|LIMITED|PLC|LLC|LP|NEW|COM|COMMON|STOCK|STK|SHS|SHARES|REIT|HOLDINGS|HLDGS|GROUP|THE|CL|CLASS|ORD|ADR|F)\b")


def norm_name(n):
    n = n.upper().replace("***", " ")
    n = re.sub(r"[^A-Z0-9& ]+", " ", n.replace("&", " "))
    return re.sub(r"\s+", " ", n).strip()


def name_keys(n):
    a = norm_name(n)
    b = re.sub(r"\s+", " ", _SUFFIX.sub(" ", a)).strip()
    sq = lambda x: re.sub(r"[^A-Z0-9]", "", x)  # noqa: E731
    return {sq(a), sq(b)} - {""}


CASH_RE = re.compile(r"MONEY MARKET|\(CASH\)|BANKSWEEP|BANK ACCOUNT|BANK SWEEP|GOVT-INST|TREASURY (OBLIG|FD)|CASH RESERVE", re.I)
BOND_RE = re.compile(r"\b(NTS|B/E|DTD|CALL@\S+|DUE|NOTES?|DEBS?|DEBENTURES?|BONDS?|BND|SENIOR|UNSECURED|SECURED|REG INT|CPN|TREAS|BILLS?|MUNI|SR DEBS?|SUB DEB)\b|\b\d\.\d{2,3}\b|\d{2}/\d{2}/\d{2,4}", re.I)
FUND_RE = re.compile(r"\bETF\b|ISHARES|VANGUARD|SPDR|INDEX FD|PROSHARES|WISDOMTREE|\bFUND\b|GOLD TRUST|FLEXSHARES|DIREXION|GLOBAL X|FIRST TRUST|ETN\b|SELECT SECTOR|EXCHANGE TRADED|SPROTT|GRAYSCALE|BITCOIN", re.I)


class TickerResolver:
    """Name -> (ticker, kind). Order: manual fixes, GetSignal names, SEC titles. Unknown stays unknown."""

    def __init__(self, log=None, cache_dir=None, refresh=False):
        self.map = {}      # key -> (ticker, kind, origin)
        self.log = log
        self.sec = None
        self._sec_keys = None
        self.fuzzy = []
        self.cache_dir, self.refresh = cache_dir, refresh
        for n, t in NAME_FIX.items():
            for k in name_keys(n):
                self.map[k] = (t, "stock", "manual")

    def add_getsignal(self, rows):
        for r in rows:
            t, c, k = r.get("t"), r.get("c"), r.get("k")
            if not c:
                continue
            kind = {"stock": "stock", "debt": "bond", "fund": "fund"}.get(k)
            if kind is None:
                continue
            if kind == "stock" and not t:
                continue
            for key in name_keys(c):
                if key not in self.map:
                    self.map[key] = (t or "", kind, "getsignal")

    def _load_sec(self):
        if self.sec is not None:
            return
        self.sec = {}
        try:
            b, _ = cached(self.cache_dir or "/tmp", "sec_company_tickers.json",
                          lambda: http_get(SEC_TICKERS, headers={"User-Agent": "stocks-report research contact@example.com"})[0], self.refresh)
            for v in json.loads(b).values():
                for key in name_keys(v["title"]):
                    self.sec.setdefault(key, v["ticker"])
            if self.log:
                self.log.ok("ticker lookup", "SEC company_tickers.json", SEC_TICKERS, f"{len(self.sec)} names")
        except Exception as e:  # noqa: BLE001
            if self.log:
                self.log.fail("ticker lookup", "SEC company_tickers.json", SEC_TICKERS, str(e))

    def resolve(self, name):
        """-> (ticker or '', kind in stock|fund|bond|unidentified)."""
        keys = name_keys(name)
        for k in keys:
            if k in self.map:
                t, kind, _ = self.map[k]
                return t, kind
        if CASH_RE.search(name):
            return "", "cash"
        if BOND_RE.search(name) or re.search(r"\d+(\.\d+)?%", name):
            return "", "bond"
        if FUND_RE.search(name):
            return "", "fund"
        self._load_sec()
        for k in keys:
            if k in self.sec:
                return self.sec[k], "stock"
        # last resort: close spelling match (OCR slips, abbreviations such as PTS for PARTS), strict cutoff, flagged
        import difflib
        if self._sec_keys is None:
            self._sec_keys = sorted(self.sec)
            self._sec_by_head = collections.defaultdict(list)
            for k in self._sec_keys:
                self._sec_by_head[k[:3]].append(k)
        for k in sorted(keys, key=len):
            if len(k) < 6:
                continue
            cand = self._sec_by_head.get(k[:3], [])
            m = difflib.get_close_matches(k, cand, n=1, cutoff=0.93)
            if m:
                self.fuzzy.append((name, m[0], self.sec[m[0]]))
                return self.sec[m[0]], "stock"
        return "", "unidentified"


# ------------------------------------------------------------------ Trump trades
def _crew_doc_date(url):
    m = re.search(r"-(\d{3,8})-?278", url) or re.search(r"(\d{3,8})278", url)
    if not m:
        m = re.search(r"trump-?(\d{3,8})", url)
    if not m:
        return None
    s = m.group(1)
    if len(s) < 6:
        return None
    y = int(s[-4:])
    md = s[:-4]
    for ml in (2, 1):
        if len(md) > ml:
            try:
                return dt.date(y, int(md[:ml]), int(md[ml:]))
            except ValueError:
                pass
    return None


def fetch_getsignal(log, cache_dir, refresh):
    try:
        b, hit = cached(cache_dir, "getsignal_president_trades.json", lambda: http_get(GETSIGNAL_URL)[0], refresh)
        d = json.loads(b)
        rows = d["rows"]
        log.ok("Trump trades (primary)", "GetSignal president-trades.json", GETSIGNAL_URL,
               f"{len(rows)} rows, asOf {d.get('asOf')}{' (cache)' if hit else ''}")
        return rows
    except Exception as e:  # noqa: BLE001
        log.fail("Trump trades (primary)", "GetSignal president-trades.json", GETSIGNAL_URL, str(e))
        return None


def fetch_crew(log, cache_dir, refresh):
    def go():
        page, hdr = http_get(CREW_PAGE)
        html = page.decode("utf-8", "replace")
        m = re.search(r'name="wdtNonceFrontendServerSide_124" value="([a-z0-9]+)"', html)
        if not m:
            raise SourceError("CREW page has no wdtNonce (page layout changed)")
        cookie = "; ".join(c.split(";")[0] for c in [hdr.get("Set-Cookie")] if c)
        out, start = [], 0
        while True:
            body = urllib.parse.urlencode({"draw": 1, "start": start, "length": 10000, "wdtNonce": m.group(1),
                                           "order[0][column]": 2, "order[0][dir]": "desc"}).encode()
            b, _ = http_get(CREW_AJAX, data=body, headers={"Cookie": cookie, "Content-Type": "application/x-www-form-urlencoded"})
            d = json.loads(b)
            for r in d["data"]:
                dm = re.search(r'href=\\?"([^"\\]+)', r[2])
                out.append(dict(asset=r[0], type=r[1], date=re.search(r"\d{4}-\d\d-\d\d", r[2]).group(0),
                                doc=dm.group(1) if dm else "", low=r[3], high=r[4]))
            start += 10000
            if start >= int(d["recordsFiltered"]):
                break
        return json.dumps(out).encode()
    try:
        b, hit = cached(cache_dir, "crew_trump_trades.json", go, refresh)
        rows = json.loads(b)
        log.ok("Trump trades (cross-check)", "CREW trade table (citizensforethics.org)", CREW_PAGE,
               f"{len(rows)} rows{' (cache)' if hit else ''}")
        return rows
    except Exception as e:  # noqa: BLE001
        log.fail("Trump trades (cross-check)", "CREW trade table", CREW_PAGE, str(e))
        return None


def build_trump_trades(log, resolver, cache_dir, refresh, start, end):
    """Trump 278-T rows (individual rows, trade date in [start, end]).

    GetSignal is primary. CREW adds only rows GetSignal does not cover: trades dated before GetSignal's first
    trade date, and documents filed after GetSignal's last filing. CREW's other 2026 rows are duplicates and
    amendments, so they are only used for the cross-check count.
    """
    gs = fetch_getsignal(log, cache_dir, refresh)
    crew = fetch_crew(log, cache_dir, refresh)
    trades, flags = [], []
    if gs:
        resolver.add_getsignal(gs)
    gs_min = max_filed = None
    if gs:
        gs_min = min(r["d"] for r in gs)
        max_filed = max((r["f"] for r in gs if r.get("f")), default=None)
        for r in gs:
            lo, hi, mid, fl = parse_amount(r["m"])
            t, kind = r.get("t") or "", {"stock": "stock", "debt": "bond", "fund": "fund"}.get(r.get("k"), "unidentified")
            if kind == "stock" and not t:
                t, kind = resolver.resolve(r["c"])
            if kind == "unidentified" and r.get("k") in ("unverified", "unmapped", "when_issued"):
                t2, k2 = resolver.resolve(r["c"])
                if k2 == "stock":
                    t, kind = t2, k2
            filed = r.get("f") or ""
            if not filed and r.get("n") is not None:
                filed = (dt.date.fromisoformat(r["d"]) + dt.timedelta(days=int(r["n"]))).isoformat()
            trades.append(dict(person="Trump", ticker=t, name=r["c"], category=kind, action="buy" if r["a"] == "Purchase" else "sell",
                               trade_date=r["d"], range_low=lo, range_high=hi, midpoint=mid, filed=filed or "n/d",
                               source="GetSignal (OGE 278-T)", note=""))
    if crew:
        have = set()
        if gs:
            # cross-check: every GetSignal row must exist in CREW on (action, date, low, high)
            from collections import Counter
            ck = Counter((r["type"], r["date"], r["low"].replace(",", ""), r["high"].replace(",", "")) for r in crew if r["date"] >= (gs_min or "0"))
            gk = Counter(((("purchase" if r["a"] == "Purchase" else "sale")), r["d"]) + tuple(str(int(x)) for x in parse_amount(r["m"])[:2]) for r in gs)
            miss = sum((gk - ck).values())
            log.note("Trump trades (cross-check)", "GetSignal vs CREW (action, date, range)", CREW_PAGE,
                     f"{sum(gk.values())} GetSignal rows; {miss} not found in CREW; CREW has {sum((ck - gk).values())} more rows in the same dates (amended or re-filed copies, not added)")
        for r in crew:
            d = r["date"]
            cdoc = _crew_doc_date(r["doc"])
            older = gs_min is not None and d < gs_min
            newer = gs is not None and max_filed is not None and cdoc is not None and cdoc.isoformat() > max_filed
            if gs is not None and not (older or newer):
                continue
            if r["type"] not in ("purchase", "sale"):
                continue
            lo, hi, mid, fl = parse_amount(f"${r['low']} - ${r['high']}")
            t, kind = resolver.resolve(r["asset"])
            trades.append(dict(person="Trump", ticker=t, name=r["asset"], category=kind, action="buy" if r["type"] == "purchase" else "sell",
                               trade_date=d, range_low=lo, range_high=hi, midpoint=mid, filed=cdoc.isoformat() if cdoc else "n/d",
                               source="CREW (OGE 278-T / 278e Part 7)", note="name-matched ticker"))
    trades = [t for t in trades if start <= t["trade_date"] <= end]
    return trades, bool(gs), bool(crew)


# ------------------------------------------------------------------ Trump annual (278e)
_AMT = r"(?:\$[\d,]+ (?:-|to) \$[\d,]+|Over \$[\d,]+|None \(or less than \$1,001\)|\$[\d,]+ or less)"
_ROW6 = re.compile(r"^\s*(\d+)\s+(.+?)\s{2,}(N/A|Yes|No|\d)\s+(" + _AMT + r")")
_SEC6 = re.compile(r"^\s{1,}(INVESTMENT ACCOUNT #\d+|DONALD J\.? TRUMP.*|FAMILY TRUST.*|SPOUSE.*|ENTITIES.*|DISSOLVED.*)\s*$", re.I)


def find_trump_annual_url(log):
    try:
        b, _ = http_get(OGE_ANNOUNCE)
        html = b.decode("utf-8", "replace")
        links = re.findall(r"https://oge\.box\.com/shared/static/[a-z0-9]+\.pdf", html)
        if links:
            log.ok("Trump holdings", "OGE announcement page (finds the President's 278e link)", OGE_ANNOUNCE, f"first link {links[0]}")
            return [links[0]] + [u for u in OGE_ANNUAL_FALLBACKS if u != links[0]]
    except Exception as e:  # noqa: BLE001
        log.fail("Trump holdings", "OGE announcement page", OGE_ANNOUNCE, f"{e}; using built-in annual-report URLs")
    return list(OGE_ANNUAL_FALLBACKS)


def read_trump_annual(log, resolver, cache_dir, refresh, pdf=None, url=None):
    """-> dict(asof, year, rows=[{section,name,ticker,category,low,high,mid,flag}], url) or raises SourceError."""
    urls = [url] if url else find_trump_annual_url(log)
    path = pdf
    used = None
    if not path:
        for u in urls:
            try:
                b, hit = cached(cache_dir, "trump_278e_annual.pdf", lambda u=u: http_get(u, timeout=180)[0], refresh)
                if not b.startswith(b"%PDF"):
                    raise SourceError("not a PDF")
                path, used = os.path.join(cache_dir, "trump_278e_annual.pdf"), u
                log.ok("Trump holdings", "OGE Form 278e annual report PDF", u, f"{len(b)/1e6:.1f} MB{' (cache)' if hit else ''}")
                break
            except Exception as e:  # noqa: BLE001
                log.fail("Trump holdings", "OGE Form 278e annual report PDF", u, str(e))
                if os.path.exists(os.path.join(cache_dir, "trump_278e_annual.pdf")) and not refresh:
                    pass
    if not path:
        raise SourceError("could not download the 278e PDF from any URL")
    txt_path = os.path.join(cache_dir, "trump_278e_annual.txt")
    if os.path.exists(txt_path) and not refresh and os.path.getmtime(txt_path) >= os.path.getmtime(path):
        text = open(txt_path, encoding="utf-8").read()
    else:
        text = pdf_text(path)
        open(txt_path, "w", encoding="utf-8").write(text)
    head = text[:3000]
    if "Annual" not in head or "278e" not in head:
        raise SourceError("PDF is not an OGE 278e annual report (header check failed)")
    ym = re.search(r"Year \(Annual Report only\):\s*(\d{4})", head)
    year = int(ym.group(1)) if ym else None
    if not year:
        raise SourceError("annual report year not found in the PDF header")
    rows, part, sec, skipped = [], None, None, 0
    for line in text.split("\n"):
        pm = re.match(r"^\s*Part (\d+):", line)
        if pm:
            part = int(pm.group(1))
            continue
        if part != 6:
            continue
        s = _SEC6.match(line)
        if s and not re.match(r"^\s*\d", line):
            sec = s.group(1).strip().title()
            continue
        m = _ROW6.match(line)
        if not m:
            if re.match(r"^\s*\d+\s+\S", line) and re.search(r"\$[\d,]+|None \(or", line):
                skipped += 1
            continue
        name = m.group(2).strip()
        lo, hi, mid, fl = parse_amount(m.group(4).replace(" to ", " - "))
        rows.append(dict(section=sec or "n/d", name=name, low=lo, high=hi, mid=mid, flag=fl))
    if len(rows) < 100:
        raise SourceError(f"only {len(rows)} Part 6 rows parsed; the PDF text layer is not readable enough (scan?)")
    for r in rows:
        r["ticker"], r["category"] = resolver.resolve(r["name"])
    log.ok("Trump holdings", "OGE 278e Part 6 parsed", used or path,
           f"report year {year}, {len(rows)} asset rows parsed, {skipped} numbered lines not parsed")
    return dict(asof=dt.date(year, 12, 31), year=year, rows=rows, url=used or path, skipped=skipped)


# ------------------------------------------------------------------ House Clerk (Pelosi)
def house_index(log, years, cache_dir, refresh):
    out = []
    for y in years:
        url = HOUSE_ZIP.format(year=y)
        try:
            b, hit = cached(cache_dir, f"house_{y}FD.zip", lambda url=url: http_get(url)[0], refresh)
            z = zipfile.ZipFile(io.BytesIO(b))
            xml = z.read(f"{y}FD.xml").decode("utf-8", "replace")
            n = 0
            for m in re.finditer(r"<Member>(.*?)</Member>", xml, re.S):
                f = dict(re.findall(r"<(\w+)>(.*?)</\1>", m.group(1)))
                f["index_year"] = y
                out.append(f)
                n += 1
            log.ok("House filings index", f"House Clerk {y}FD.zip", url, f"{n} filings{' (cache)' if hit else ''}")
        except Exception as e:  # noqa: BLE001
            log.fail("House filings index", f"House Clerk {y}FD.zip", url, str(e))
    return out


def _mdy(s):
    m, d, y = s.split("/")
    return dt.date(int(y), int(m), int(d))


def member_filings(index, last, first):
    out = []
    for f in index:
        if f.get("Last", "").lower() == last.lower() and f.get("First", "").lower().startswith(first.lower()):
            f = dict(f)
            f["date"] = _mdy(f["FilingDate"])
            out.append(f)
    return sorted(out, key=lambda f: f["date"])


def fetch_house_pdf(log, kind, f, cache_dir, refresh):
    """kind 'ptr' or 'fd'. The year in the URL is the XML <Year> field."""
    doc = f["DocID"]
    tpl = HOUSE_PTR_PDF if kind == "ptr" else HOUSE_FD_PDF
    tried = []
    for y in dict.fromkeys([f["Year"], f["date"].year, f["index_year"]]):
        url = tpl.format(year=y, doc=doc)
        try:
            b, hit = cached(cache_dir, f"house_{kind}_{doc}.pdf", lambda url=url: http_get(url)[0], refresh)
            if not b.startswith(b"%PDF"):
                raise SourceError("not a PDF")
            return os.path.join(cache_dir, f"house_{kind}_{doc}.pdf"), url
        except Exception as e:  # noqa: BLE001
            tried.append(str(e))
            p = os.path.join(cache_dir, f"house_{kind}_{doc}.pdf")
            if os.path.exists(p) and os.path.getsize(p) < 5000:
                os.remove(p)
    raise SourceError("; ".join(tried))


_PTR_START = re.compile(r"^\s*(?:(SP|JT|DC)\s+)?(\S.*?)\s+(P|S \(partial\)|S|E)\s+(\d\d/\d\d/\d{4})\s+(\d\d/\d\d/\d{4})\s+(\$[\d,]+(?:\.\d+)?)\s*-?\s*$")
_PTR_HDR = re.compile(r"^\s*(ID\s+Owner|Type\s+Date|Date\s+Gains|Gains >|\$200\?|\* For the complete|Filing ID|F\s+S\s+:)")
_GIFT = re.compile(r"donor|gift|contribut|donat|charit", re.I)


def parse_ptr_text(text, doc, signed):
    lines = text.split("\n")
    blocks, cur = [], None
    for ln in lines:
        m = _PTR_START.match(ln)
        if m:
            cur = dict(own=m.group(1) or "", asset=[m.group(2).strip()], typ=m.group(3), tdate=m.group(4), ndate=m.group(5),
                       lo=m.group(6), hi=None, desc=[], in_desc=False)
            blocks.append(cur)
            continue
        if cur is None or not ln.strip():
            continue
        if re.match(r"^\s*I\s+P\s+O|^\s*C\s+S\s*$|I CERTIFY|Digitally Signed", ln):
            cur = None
            continue
        if _PTR_HDR.match(ln) and not re.match(r"^\s*F\s+S\s+:", ln):
            continue
        if re.match(r"^\s*F\s+S\s*:", ln):
            cur["in_desc"] = False
            cur["seen_fs"] = True
            continue
        dm = re.match(r"^\s*D\s*:\s*(.*)$", ln)
        if dm:
            cur["desc"].append(dm.group(1).strip())
            cur["in_desc"] = True
            continue
        if cur["hi"] is None and not cur["in_desc"] and not cur.get("seen_fs"):
            hm = re.search(r"\$[\d,]+", ln)
            if hm:
                cur["hi"] = hm.group(0)
                ln = ln[:hm.start()].rstrip()
                if not ln.strip():
                    continue
        if cur["in_desc"]:
            cur["desc"].append(ln.strip())
        elif not cur.get("seen_fs") and "[" not in " ".join(cur["asset"]):
            cur["asset"].append(re.sub(r"\s{2,}.*$", "", ln.strip()))
    rows = []
    for b in blocks:
        asset = " ".join(b["asset"])
        asset = re.sub(r"\s+", " ", asset)
        desc = " ".join(b["desc"])
        tk = re.search(r"\(([A-Z][A-Z0-9.\-]*)\)\s*\[(\w\w)\]", asset)
        code = re.search(r"\[(\w\w)\]\s*$", asset)
        rows.append(dict(owner=b["own"], asset=asset, ticker=tk.group(1) if tk else "", code=(code.group(1) if code else ""),
                         typ=b["typ"], trade_date=_mdy(b["tdate"]).isoformat(), notif_date=_mdy(b["ndate"]).isoformat(),
                         lo=b["lo"], hi=b["hi"], desc=desc, doc=doc, signed=signed))
    return rows


def ptr_rows_to_trades(rows, person, url_by_doc):
    out = []
    for r in rows:
        if r["hi"] is None:
            amt_txt = r["lo"]
        else:
            amt_txt = f"{r['lo']} - {r['hi']}"
        lo, hi, mid, fl = parse_amount(amt_txt.replace("$1 -", "$1 -"))
        code, tk = r["code"], r["ticker"]
        if code == "ST":
            cat = "stock"
        elif code == "OP":
            cat = "option"
        elif code in ("MF", "ET", "EF"):
            cat = "fund"
        elif code in ("GS", "CS", "CB", "CT"):
            cat = "bond"
        elif tk:
            cat = "stock"          # public name filed under another code, e.g. AllianceBernstein units (AB)
        else:
            cat = "private/other"
        if r["typ"] == "P":
            action = "buy"
        elif r["typ"] in ("S", "S (partial)"):
            action = "sell_gift" if _GIFT.search(r["desc"]) else "sell"
        else:
            action = "exchange"
        note = r["desc"][:400]
        if cat == "stock" and re.search(r"Exercised", r["desc"], re.I):
            note = "option exercise: " + note
        if action == "exchange":
            note = "exchange/spinoff, not counted: " + note
        out.append(dict(person=person, ticker=tk, name=r["asset"], category=cat, action=action, trade_date=r["trade_date"],
                        range_low=lo, range_high=hi, midpoint=mid, filed=r["signed"], source=f"House PTR {r['doc']}",
                        note=note, owner=r["owner"], url=url_by_doc.get(r["doc"], "")))
    return out


def build_pelosi_trades(log, cache_dir, refresh, start, end, last="Pelosi", first="Nancy", bioguide="P000197", fetch_from=None):
    """PTR trades dated in [start, end]; fetch PTRs filed on or after fetch_from (default start)."""
    fetch_from = fetch_from or start
    years = sorted({int(start[:4]) - 0, int(start[:4]) - 1 if False else int(start[:4]), int(end[:4])})
    index = house_index(log, years, cache_dir, refresh)
    filings = member_filings(index, last, first) if index else []
    ptrs = [f for f in filings if f.get("FilingType") == "P" and f["date"].isoformat() >= fetch_from[:10]]
    if index and filings:
        seen, uniq = set(), []
        for f in ptrs:
            if f["DocID"] not in seen:
                seen.add(f["DocID"]); uniq.append(f)
        ptrs = uniq
        trades, urls, nrows = [], {}, 0
        failed = []
        for f in ptrs:
            try:
                path, url = fetch_house_pdf(log, "ptr", f, cache_dir, refresh)
                urls[f["DocID"]] = url
                rows = parse_ptr_text(pdf_text(path), f["DocID"], f["date"].isoformat())
                if not rows:
                    raise SourceError("no transaction rows found (scanned PDF or new layout)")
                nrows += len(rows)
                trades += ptr_rows_to_trades(rows, "Pelosi", urls)
                log.ok("Pelosi trades (primary)", f"House PTR {f['DocID']} (filed {f['date']})", url, f"{len(rows)} rows")
            except Exception as e:  # noqa: BLE001
                failed.append(f["DocID"])
                log.fail("Pelosi trades (primary)", f"House PTR {f['DocID']} (filed {f['date']})", HOUSE_PTR_PDF.format(year=f["Year"], doc=f["DocID"]), str(e))
        if not failed:
            return [t for t in trades if start <= t["trade_date"] <= end], filings, True, []
        log.note("Pelosi trades (primary)", "House PTR parse incomplete", HOUSE_ZIP, f"{len(failed)} PTR PDFs failed: {failed}; trying the fallback for the whole window")
    else:
        log.fail("Pelosi trades (primary)", "House Clerk index", HOUSE_ZIP.format(year=years[-1]), "no index or no filings for the member")
    # fallback: publicfilings.org (same House PTR data as ranges)
    try:
        trades = pelosi_publicfilings(log, bioguide, cache_dir, refresh)
        return [t for t in trades if start <= t["trade_date"] <= end], filings, False, []
    except Exception as e:  # noqa: BLE001
        log.fail("Pelosi trades (fallback)", "publicfilings.org member page", PUBLICFILINGS.format(bioguide=bioguide), str(e))
        return [], filings, False, []


def pelosi_publicfilings(log, bioguide, cache_dir, refresh):
    url = PUBLICFILINGS.format(bioguide=bioguide)
    b, hit = cached(cache_dir, f"publicfilings_{bioguide}.html", lambda: http_get(url)[0], refresh)
    html = b.decode("utf-8", "replace")
    trades = []
    for tr in re.findall(r"<tr.*?</tr>", html, re.S):
        txt = re.sub(r"<[^>]+>", "|", tr)
        txt = re.sub(r"\|+", "|", txt)
        side = re.search(r"\|(BUY|SELL)\|", txt)
        rng = re.search(r"\$([\d.]+[KM]?)\s*[–-]\s*\$([\d.]+[KM]?)", txt)
        dates = re.findall(r'datetime="(\d{4}-\d\d-\d\d)"', tr)
        if not (side and rng and len(dates) >= 2):
            continue
        def val(x):
            return float(x[:-1]) * (1e3 if x.endswith("K") else 1e6) if x[-1] in "KM" else float(x)
        lo, hi = val(rng.group(1)), val(rng.group(2))
        parts = [p for p in txt.split("|") if p.strip()]
        ticker = parts[1].strip() if len(parts) > 1 and parts[1].strip() != "—" else ""
        asset_m = re.search(r'class="filed-name">([^<]+)<', tr)
        asset = asset_m.group(1) if asset_m else " ".join(parts[2:4])
        code = re.search(r"\[(\w\w)\]\s*$", asset)
        if re.search(r"\[OP\]", asset) or "Options" in txt:
            cat = "option"
        elif ticker:
            cat = "stock"
        else:
            cat = "private/other"
        link = re.search(r'href="(https://disclosures-clerk[^"]+)"', tr)
        trades.append(dict(person="Pelosi", ticker=ticker, name=asset, category=cat, action="buy" if side.group(1) == "BUY" else "sell",
                           trade_date=dates[0], range_low=lo, range_high=hi, midpoint=(lo + hi) / 2, filed=dates[1],
                           source="publicfilings.org (House PTR)", note="fallback; rounded ranges ($K/$M)", owner="", url=link.group(1) if link else ""))
    if not trades:
        raise SourceError("no rows parsed from the page")
    log.ok("Pelosi trades (fallback)", "publicfilings.org member page", url, f"{len(trades)} rows (amounts rounded to $K/$M, gifts not flagged). PARTIAL: the page lists only the newest rows, so older trades in the window may be missing")
    return trades


# ------------------------------------------------------------------ Pelosi annual
_SA_START = re.compile(r"^(\S.*?)\s+(?:(SP|JT|DC)\s+)?(None\b|\$[\d,]+ - \$[\d,]+|\$[\d,]+ -(?!\s*\$)|Over \$[\d,]+)")
_SA_PAGEHDR = re.compile(r"^(Asset\s+Owner|\s+\$1,000\?\s*$|Filing ID|\s*Clerk of the House|\s*F\s+I\s*$)")


def parse_house_annual(text):
    """Schedule A rows: [{name, ticker, code, owner, low, high, mid}]. Values are the disclosed range at the end of the year."""
    lines = text.split("\n")
    start = next((i for i, l in enumerate(lines) if re.match(r"^S\s+A\s*:", l) or "Schedule A" in l), None)
    end = next((i for i, l in enumerate(lines) if re.match(r"^S\s+B\s*:", l) or "Schedule B" in l), None)
    if start is None or end is None:
        raise SourceError("Schedule A / B headings not found in the annual report text")
    def _hdr(l):
        l = l.replace("\f", "")
        return (_SA_PAGEHDR.match(l) or re.match(r"^\s{20,}(Asset|Owner|Value of Asset|Income|Tx\.)\s*(Owner|Value of Asset|Income|Tx\.)", l)
                or re.match(r"^\s{20,}(Owner Value of Asset|Income Type\(s\)|\$1,000\?)\s*$", l))
    block = [l.replace("\f", "") for l in lines[start + 1:end] if l.strip("\n\f \t") and not _hdr(l)]
    rows, cur = [], None
    for ln in block:
        if re.match(r"^\s*[DL]\s*:", ln):
            if cur is not None:
                cur["stop"] = True
                dm = re.match(r"^\s*D\s*:\s*(.*)$", ln)
                if dm:
                    cur.setdefault("desc", []).append(dm.group(1).strip())
                    cur["in_d"] = True
                else:
                    cur["in_d"] = False
            continue
        m = _SA_START.match(ln) if not ln.startswith(" ") else None
        if m and not (cur is not None and not cur.get("stop") and cur["val"] is None):
            cur = dict(name=[m.group(1).strip()], own=m.group(2) or "", val=m.group(3), hi=None)
            rows.append(cur)
            if m.group(1).count("[") == 0:
                pass
            continue
        if cur is None:
            continue
        if cur.get("stop"):
            # description wraps: keep the D: text (option terms), ignore location lines
            if cur.get("in_d") and not ln.startswith(" " * 30):
                cur.setdefault("desc", []).append(ln.strip())
            continue
        if cur["val"].endswith("-") and cur["hi"] is None:
            hm = re.search(r"\$[\d,]+", ln)
            if hm:
                cur["hi"] = hm.group(0)
        if "]" not in " ".join(cur["name"]) and not ln.startswith(" " * 30):
            cur["name"].append(re.sub(r"\s{2,}.*$", "", ln.strip()))
        elif "]" not in " ".join(cur["name"]):
            cur["name"].append(re.sub(r"\s{3,}.*$", "", ln.strip()))
    out = []
    for c in rows:
        name = re.sub(r"\s+", " ", " ".join(c["name"])).strip()
        code = re.search(r"\[(\w\w)\]", name)
        tk = re.search(r"\(([A-Z][A-Z0-9.\-]*)\)", name)
        val = c["val"] if not c["val"].endswith("-") else (f"{c['val']} {c['hi']}" if c["hi"] else c["val"])
        try:
            lo, hi, mid, fl = parse_amount(val)
        except ValueError:
            continue
        if c["val"].endswith("-") and not c["hi"]:
            fl = "upper bound missing, midpoint = lower bound"
        out.append(dict(name=name, ticker=tk.group(1) if tk else "", code=code.group(1) if code else "", owner=c["own"],
                        low=lo, high=hi, mid=mid, flag=fl, desc=re.sub(r"\s+", " ", " ".join(c.get("desc", [])))))
    return out


def read_pelosi_annual(log, filings, cache_dir, refresh):
    """Latest 'O' (annual) filing from the member's filing list -> dict(asof, year, rows, url, date)."""
    annual = [f for f in filings if f.get("FilingType") == "O"]
    if not annual:
        raise SourceError("no annual report (type O) in the House Clerk index")
    f = max(annual, key=lambda f: f["date"])
    later_amend = [a for a in filings if a.get("FilingType") == "A" and a["date"] > f["date"]]
    path, url = fetch_house_pdf(log, "fd", f, cache_dir, refresh)
    text = pdf_text(path)
    if "Annual Report" not in text[:2500]:
        raise SourceError("PDF header is not an Annual Report")
    rows = parse_house_annual(text)
    if len(rows) < 20:
        raise SourceError(f"only {len(rows)} Schedule A rows parsed (scan or layout change)")
    yr = int(re.search(r"Filing Year:\s*(\d{4})", text).group(1)) if re.search(r"Filing Year:\s*(\d{4})", text) else int(f["Year"])
    log.ok("Pelosi holdings", f"House annual report {f['DocID']} (filed {f['date']}) Schedule A", url,
           f"report year {yr}, {len(rows)} assets parsed" + (f"; NOTE {len(later_amend)} later amendment(s) not read" if later_amend else ""))
    return dict(asof=dt.date(yr, 12, 31), year=yr, rows=rows, url=url, date=f["date"], doc=f["DocID"])
