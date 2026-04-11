import io
import os
import re
import time
import zipfile
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup
from lxml import etree, html

SEC_HEADERS = {
    # Put real contact info here; SEC wants this to identify you.
    "User-Agent": "MyEdgarTool ([email protected])",
    "Accept-Encoding": "gzip, deflate",
    "Accept": "text/html,application/xml;q=0.9,*/*;q=0.8",
}

IXBRL_NS = "http://www.xbrl.org/2013/inlineXBRL"
XBRLI_NS = "http://www.xbrl.org/2003/instance"

def _looks_like_placeholder(user_agent: str) -> bool:
    lowered = user_agent.lower()
    return (
        "[email protected]" in lowered
        or "your.email" in lowered
        or "yourappname" in lowered
    )

def _sec_headers() -> Dict[str, str]:
    headers = dict(SEC_HEADERS)
    env_ua = os.environ.get("SEC_USER_AGENT") or os.environ.get("EDGAR_USER_AGENT")
    if env_ua:
        headers["User-Agent"] = env_ua
    if _looks_like_placeholder(headers.get("User-Agent", "")):
        raise ValueError(
            "SEC requires a real User-Agent with contact info; "
            "set SEC_USER_AGENT or update SEC_HEADERS['User-Agent']."
        )
    return headers

def _parse_document(document_bytes: bytes) -> etree._Element:
    # Try XML first to preserve namespaces; fall back to HTML for non-XML filings.
    try:
        return etree.fromstring(document_bytes)
    except etree.XMLSyntaxError:
        return html.fromstring(document_bytes)

def _local_tag(tag: Optional[str]) -> str:
    if not isinstance(tag, str) or not tag:
        return ""
    if tag.startswith("{"):
        tag = tag.split("}", 1)[1]
    if ":" in tag:
        tag = tag.split(":", 1)[1]
    return tag.lower()

def _get(url: str, sleep_s: float = 0.2) -> requests.Response:
    # Be polite: <10 req/sec and retry-friendly pacing.
    time.sleep(sleep_s)
    r = requests.get(url, headers=_sec_headers(), timeout=30)
    r.raise_for_status()
    return r

def filing_folder(filing_html_url: str) -> str:
    # "…/aapl-20250628.htm" -> "…/000032019325000073/"
    return filing_html_url.rsplit("/", 1)[0] + "/"

def list_dir_links(folder_url: str) -> List[str]:
    # SEC directory listing is HTML; parse <a href="..."> targets.
    r = _get(folder_url)
    soup = BeautifulSoup(r.text, "html.parser")
    links = []
    for a in soup.select("a[href]"):
        href = a.get("href")
        if not href:
            continue
        # Directory listings usually give relative filenames.
        if href.startswith("http"):
            links.append(href)
        else:
            links.append(urljoin(folder_url, href))
    return links

def choose_best_ixbrl_source(folder_url: str, links: List[str]) -> Tuple[str, str]:
    """
    Prefer *_htm.xml (easy XML parse). If missing, fall back to *-xbrl.zip.
    Returns (kind, url) where kind in {"htm.xml", "xbrl.zip"}.
    """
    # 1) direct iXBRL instance
    htm_xml = [u for u in links if u.lower().endswith("_htm.xml")]
    if htm_xml:
        return ("htm.xml", htm_xml[0])

    # 2) XBRL package zip
    xbrl_zip = [u for u in links if u.lower().endswith("-xbrl.zip")]
    if xbrl_zip:
        return ("xbrl.zip", xbrl_zip[0])

    # 3) last resort: parse the main filing HTML itself
    return ("html", folder_url)  # caller should use original filing URL in this case

def parse_ixbrl_facts(document_bytes: bytes) -> Tuple[List[dict], Dict[str, dict], Dict[str, dict]]:
    """
    Parse iXBRL facts + contexts + units out of an HTML/XML-ish document.
    Works with *_htm.xml and with the main .htm (iXBRL embedded).
    """
    doc = _parse_document(document_bytes)

    # ---- contexts ----
    contexts: Dict[str, dict] = {}
    for c in doc.iter():
        if _local_tag(c.tag) != "context":
            continue
        cid = c.get("id")
        if not cid:
            continue
        # Period
        start = None
        end = None
        instant = None
        for node in c.iter():
            tag = _local_tag(node.tag)
            if tag == "startdate" and node.text:
                start = node.text.strip()
            elif tag == "enddate" and node.text:
                end = node.text.strip()
            elif tag == "instant" and node.text:
                instant = node.text.strip()
        period = {}
        if instant:
            period = {"type": "instant", "instant": instant}
        elif start and end:
            period = {"type": "duration", "start": start, "end": end}

        contexts[cid] = period

    # ---- units ----
    units: Dict[str, dict] = {}
    for u in doc.iter():
        if _local_tag(u.tag) != "unit":
            continue
        uid = u.get("id")
        if not uid:
            continue
        # Most common: <measure>iso4217:USD</measure>
        measures = []
        for node in u.iter():
            if _local_tag(node.tag) == "measure" and node.text:
                measures.append(node.text.strip())
        units[uid] = {"measures": measures}

    # ---- facts ----
    facts = []

    # ix:nonFraction = numeric, ix:nonNumeric = text
    for el in doc.iter():
        if _local_tag(el.tag) not in {"nonfraction", "nonnumeric"}:
            continue
        concept = el.get("name")  # e.g., us-gaap:Assets
        ctx = el.get("contextRef")
        unit = el.get("unitRef")
        decimals = el.get("decimals")
        scale = el.get("scale")
        sign = el.get("sign")
        fmt = el.get("format")

        raw_text = "".join(el.itertext()).strip()

        facts.append(
            {
                "concept": concept,
                "contextRef": ctx,
                "unitRef": unit,
                "decimals": decimals,
                "scale": scale,
                "sign": sign,
                "format": fmt,
                "raw": raw_text,
            }
        )

    return facts, contexts, units

_num_re = re.compile(r"[,\s]")

def normalize_numeric(raw: str, sign: Optional[str], scale: Optional[str]) -> Optional[float]:
    """
    Convert common iXBRL-rendered numbers like '(1,234)' or '12,345' into float.
    Applies sign and scale (10^scale) if present.
    """
    if raw is None:
        return None

    s = raw.strip()
    if not s:
        return None

    negative = False
    # Parentheses are often used for negatives in financial statements.
    if s.startswith("(") and s.endswith(")"):
        negative = True
        s = s[1:-1].strip()

    s = _num_re.sub("", s)
    # Some facts might be '—' or '-' etc.
    if s in {"—", "-", ""}:
        return None

    try:
        val = float(s)
    except ValueError:
        return None

    if sign == "-":
        negative = True
    if negative:
        val = -val

    if scale:
        try:
            val *= 10 ** int(scale)
        except ValueError:
            pass

    return val

def extract_filing_facts(filing_html_url: str) -> List[dict]:
    folder = filing_folder(filing_html_url)
    links = list_dir_links(folder)

    kind, src_url = choose_best_ixbrl_source(folder, links)

    if kind == "htm.xml":
        content = _get(src_url).content
        facts, contexts, units = parse_ixbrl_facts(content)

    elif kind == "xbrl.zip":
        zbytes = _get(src_url).content
        with zipfile.ZipFile(io.BytesIO(zbytes)) as zf:
            # Prefer *_htm.xml inside the zip if present
            names = zf.namelist()
            htm_candidates = [n for n in names if n.lower().endswith("_htm.xml")]
            target = htm_candidates[0] if htm_candidates else names[0]
            content = zf.read(target)
        facts, contexts, units = parse_ixbrl_facts(content)

    else:
        # Last resort: parse the iXBRL embedded in the main HTML itself
        content = _get(filing_html_url).content
        facts, contexts, units = parse_ixbrl_facts(content)

    # Enrich facts with period/unit + normalized numeric
    out = []
    for f in facts:
        ctx = contexts.get(f["contextRef"], {})
        unit = units.get(f["unitRef"], {})
        num = normalize_numeric(f["raw"], f["sign"], f["scale"])
        out.append(
            {
                **f,
                "period": ctx,
                "unit": unit,
                "value": num if num is not None else f["raw"],
            }
        )
    return out

if __name__ == "__main__":
    url = "https://www.sec.gov/Archives/edgar/data/320193/000032019325000073/aapl-20250628.htm"
    facts = extract_filing_facts(url)

    # Example: pull a few common revenue-ish concepts
    revenue_like = [f for f in facts if f["concept"] and "Revenue" in f["concept"]]
    print("Total facts:", len(facts))
    print("Revenue-like facts:", len(revenue_like))

    # Show a handful
    for f in revenue_like[:10]:
        print(f["concept"], f["value"], f["period"])
