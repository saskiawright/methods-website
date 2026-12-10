# Deterministic source fetcher for /lit-scan
# Project: AI Qualitatively (aiqualitatively.com), weekly scans
# Author: Saskia Wright (built with Claude)
# Created: Jul 21, 2026
# Last updated: Dec 10, 2026, Saskia Wright (generalized for sharing)
# ------------------------------------------------------------------------------
# WHY THIS EXISTS
#   Describing fetch routes in prose does not work: search engines and most
#   journal sites block automated fetches, and OSF preprint pages are JavaScript
#   shells. This script uses tested public APIs and runs as ONE command, so an
#   unattended run never stops for a shell-pipeline approval.
#
# SECTIONS
#   INIT              - imports, constants, arg parsing
#   HTTP              - one retrying fetcher used by every pass
#   CONFIG            - load sources.yaml / topics.yaml
#   PASS: ARXIV       - export.arxiv.org Atom API
#   PASS: OSF         - api.osf.io preprints (SocArXiv)
#   PASS: JOURNALS    - api.crossref.org by ISSN
#   PASS: BLUESKY     - public per-handle feed + authenticated topic search
#   PASS: TRENDING    - Semantic Scholar paper search
#   CLOSE             - write per-pass JSON + fetch_report.json
#
# INPUTS
#   sources.yaml, topics.yaml   (config/lit-scan/, or the folder in LIT_SCAN_DIR)
#   ~/.config/bsky/env          (BSKY_HANDLE, BSKY_APP_PASSWORD; optional)
#   LIT_SCAN_CONTACT            (optional env var: your email, for Crossref's polite pool)
#
# OUTPUTS  (all into --out)
#   arxiv.json, osf.json, journals.json, bsky_handles.json, bsky_discovery.json,
#   trending.json
#   fetch_report.json  - per-pass ok/fail, counts, and the exact error text
#
# USAGE
#   python3 lit_scan_fetch.py all --out /path/to/scratch
#   python3 lit_scan_fetch.py journals --out /path/to/scratch --since-days 60
# ------------------------------------------------------------------------------

import argparse
import json
import os
import re
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from xml.etree import ElementTree

import yaml


###############################################################################
### INIT
###############################################################################

# ---- DNS fallback ----
# Some campus DNS resolvers reliably resolve big consumer
# domains but routinely fail to resolve a long tail of external hosts this
# script and run-grok.sh both depend on (crossref, arxiv.org, osf.io,
# bsky.social, api.x.ai, and others) — confirmed Oct 12, 2026 by comparing
# the system resolver against a direct `dig @8.8.8.8` query for the same
# host. This isn't an outage to retry through; it's a persistent gap in that
# resolver for anything outside its common set. Patch socket.getaddrinfo so
# every urllib call in this script transparently falls back to a public
# resolver when the system one can't find a host, while leaving the hostname
# itself untouched everywhere else (SNI, the Host header) — only the raw IP
# lookup is replaced, so TLS and HTTP behave exactly as if the system
# resolver had found the address itself.
_real_getaddrinfo = socket.getaddrinfo
_dns_fallback_cache = {}


def _resolve_via_public_dns(host):
    if host in _dns_fallback_cache:
        return _dns_fallback_cache[host]
    for resolver in ("8.8.8.8", "1.1.1.1"):
        try:
            result = subprocess.run(
                ["dig", f"@{resolver}", "+short", "+time=3", "+tries=1", "-t", "A", host],
                capture_output=True, text=True, timeout=6,
            )
            ips = [ln.strip() for ln in result.stdout.splitlines() if re.match(r"^\d+\.\d+\.\d+\.\d+$", ln.strip())]
            if ips:
                _dns_fallback_cache[host] = ips[0]
                return ips[0]
        except Exception:
            continue
    raise socket.gaierror(f"public DNS fallback also failed for {host}")


def _getaddrinfo_with_fallback(host, port, family=0, type=0, proto=0, flags=0):
    try:
        return _real_getaddrinfo(host, port, family, type, proto, flags)
    except socket.gaierror:
        ip = _resolve_via_public_dns(host)
        return _real_getaddrinfo(ip, port, family, type, proto, flags)


socket.getaddrinfo = _getaddrinfo_with_fallback

SKILL_DIR = os.environ.get("LIT_SCAN_DIR") or os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "config", "lit-scan"
)
CONTACT = os.environ.get("LIT_SCAN_CONTACT", "")       # Crossref polite pool
USER_AGENT = f"lit-scan/1.0 (mailto:{CONTACT})" if CONTACT else "lit-scan/1.0"
TIMEOUT = 45
PASSES = ["arxiv", "osf", "journals", "bsky-handles", "bsky-discovery", "trending"]

def _now():
    return datetime.now(timezone.utc)


def _iso(d):
    return d.strftime("%Y-%m-%d")


###############################################################################
### HTTP
###############################################################################

def fetch(url, headers=None, data=None, retries=2):
    """GET/POST with one retry on 429/5xx. Returns decoded text, raises on failure."""
    hdrs = {"User-Agent": USER_AGENT, "Accept": "application/json"}
    if headers:
        hdrs.update(headers)
    body = None
    if data is not None:
        body = json.dumps(data).encode()
        hdrs["Content-Type"] = "application/json"

    last = None
    for attempt in range(retries + 1):
        try:
            req = urllib.request.Request(url, data=body, headers=hdrs)
            with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
                return resp.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            last = f"HTTP {e.code}"
            if e.code in (429, 500, 502, 503, 504) and attempt < retries:
                time.sleep(3 * (attempt + 1))
                continue
            raise RuntimeError(last)
        except Exception as e:                                  # noqa: BLE001
            last = f"{type(e).__name__}: {e}"
            if attempt < retries:
                time.sleep(2)
                continue
            raise RuntimeError(last)
    raise RuntimeError(last or "unknown fetch failure")


def fetch_json(url, **kw):
    return json.loads(fetch(url, **kw))


###############################################################################
### CONFIG
###############################################################################

def load_config():
    with open(os.path.join(SKILL_DIR, "sources.yaml")) as f:
        sources = yaml.safe_load(f)
    with open(os.path.join(SKILL_DIR, "topics.yaml")) as f:
        topics = yaml.safe_load(f)
    return sources, topics


def search_terms(topics, limit=12):
    """Flat, deduped list of every search term across topics.yaml."""
    terms = []
    for t in topics.get("topics", []):
        for s in t.get("search_terms", []) or []:
            if s not in terms:
                terms.append(s)
    return terms[:limit]


###############################################################################
### PASS: ARXIV
###############################################################################

ARXIV_API = "http://export.arxiv.org/api/query"

def pass_arxiv(sources, topics, since):
    """Atom API. The old `site:arxiv.org` Google route never worked."""
    terms = search_terms(topics)
    # The topic terms, plus any extra query strings listed in sources.yaml.
    queries = [" OR ".join(f'abs:"{t}"' for t in terms[:6])]
    queries += sources.get("arxiv_extra_queries", []) or []
    items, errors = [], []
    seen_ids = set()

    for q in queries:
        url = (
            f"{ARXIV_API}?search_query={urllib.parse.quote(q)}"
            f"&sortBy=submittedDate&sortOrder=descending&max_results=60"
        )
        try:
            xml = fetch(url, headers={"Accept": "application/atom+xml"})
        except RuntimeError as e:
            errors.append(f"query failed ({q[:40]}...): {e}")
            continue

        ns = {"a": "http://www.w3.org/2005/Atom"}
        for entry in ElementTree.fromstring(xml).findall("a:entry", ns):
            aid = (entry.findtext("a:id", "", ns) or "").strip()
            pub = (entry.findtext("a:published", "", ns) or "")[:10]
            if not aid or aid in seen_ids:
                continue
            if pub and pub < since:
                continue
            seen_ids.add(aid)
            authors = [
                a.findtext("a:name", "", ns) for a in entry.findall("a:author", ns)
            ]
            items.append({
                "source": "arxiv.org",
                "source_tier": "A",
                "title": " ".join((entry.findtext("a:title", "", ns) or "").split()),
                "author": authors[0] if authors else "",
                "all_authors": authors,
                "published_date": pub,
                "updated_date": (entry.findtext("a:updated", "", ns) or "")[:10],
                "url": aid.replace("http://", "https://"),
                "raw_summary": " ".join(
                    (entry.findtext("a:summary", "", ns) or "").split()
                )[:1200],
            })
    return items, errors


###############################################################################
### PASS: OSF  (SocArXiv)
###############################################################################

OSF_API = "https://api.osf.io/v2/preprints/"

def pass_osf(sources, topics, since):
    """OSF JSON API. osf.io preprint PAGES are JS shells — never WebFetch them."""
    keywords = sources.get("osf_keywords", []) or search_terms(topics, limit=8)
    items, errors = [], []
    seen_ids = set()

    for kw in keywords:
        for field in ("title", "description"):
            url = (
                f"{OSF_API}?filter[provider]=socarxiv"
                f"&filter[{field}]={urllib.parse.quote(kw)}"
                f"&sort=-date_published&page[size]=40"
            )
            try:
                data = fetch_json(url)
            except RuntimeError as e:
                errors.append(f"{field}~{kw}: {e}")
                continue

            for rec in data.get("data", []):
                pid = rec.get("id")
                attrs = rec.get("attributes", {}) or {}
                pub = (attrs.get("date_published") or "")[:10]
                if not pid or pid in seen_ids:
                    continue
                if pub and pub < since:
                    continue
                seen_ids.add(pid)
                items.append({
                    "source": "osf.io/preprints/socarxiv",
                    "source_tier": "A",
                    "title": " ".join((attrs.get("title") or "").split()),
                    "author": "",                      # OSF needs a second call; skip
                    "published_date": pub,
                    # Verification URL = the API record. The human-readable page is
                    # given separately; only the API record is machine-verifiable.
                    "url": f"https://api.osf.io/v2/preprints/{pid.split('_')[0]}/",
                    "landing_page": f"https://osf.io/preprints/socarxiv/{pid}",
                    "raw_summary": " ".join(
                        (attrs.get("description") or "").split()
                    )[:1200],
                })
    return items, errors


###############################################################################
### PASS: JOURNALS  (Crossref by ISSN — replaces the dead Sage search)
###############################################################################

CROSSREF = "https://api.crossref.org/journals"

def pass_journals(sources, topics, since):
    """
    journals.sagepub.com returns 403 to WebFetch, which is why all six Tier C
    journals produced nothing for months. Crossref indexes the same articles and
    is open. Each journal must carry an `issn:` in sources.yaml.
    """
    journals = sources.get("tier_c_journals", []) or []
    # None = no keyword: every recent article in the journal. Extra keywords
    # come from journal_keywords in sources.yaml.
    queries = [None] + (sources.get("journal_keywords", []) or [])
    items, errors = [], []
    seen_doi = set()

    for j in journals:
        issn = j.get("issn")
        name = j.get("name", "?")
        if not issn:
            errors.append(f"{name}: no issn in sources.yaml — skipped")
            continue

        for q in queries:
            url = (
                f"{CROSSREF}/{issn}/works"
                + (f"?query.bibliographic={urllib.parse.quote(q)}&" if q else "?")
                + f"filter=from-created-date:{since}"
                f"&rows=40&sort=created&order=desc"
                f"&select=title,created,URL,author,abstract,container-title"
                f"&mailto={urllib.parse.quote(CONTACT)}"
            )
            try:
                data = fetch_json(url)
            except RuntimeError as e:
                errors.append(f"{name} ({issn}) q={q}: {e}")
                continue

            for w in data.get("message", {}).get("items", []):
                doi_url = w.get("URL")
                if not doi_url or doi_url in seen_doi:
                    continue
                seen_doi.add(doi_url)
                created = (w.get("created", {}) or {}).get("date-time", "")[:10]
                authors = [
                    " ".join(filter(None, [a.get("given"), a.get("family")]))
                    for a in (w.get("author") or [])
                ]
                abstract = re.sub(r"<[^>]+>", " ", w.get("abstract") or "")
                items.append({
                    "source": name,
                    "source_tier": "C",
                    "title": " ".join((w.get("title") or [""])[0].split()),
                    "author": authors[0] if authors else "",
                    "all_authors": authors,
                    "published_date": created,
                    "url": doi_url,
                    "raw_summary": " ".join(abstract.split())[:1200],
                })
    return items, errors


###############################################################################
### PASS: BLUESKY
###############################################################################

BSKY_PUBLIC = "https://public.api.bsky.app/xrpc"
BSKY_AUTH = "https://bsky.social/xrpc"

def bsky_login():
    """Returns (jwt, error). Search needs auth; the per-handle feed does not."""
    env = os.path.expanduser("~/.config/bsky/env")
    if not os.path.exists(env):
        return None, "no ~/.config/bsky/env"
    creds = {}
    with open(env) as f:
        for line in f:
            m = re.match(r'\s*(?:export\s+)?(\w+)\s*=\s*"?([^"\n]+)"?', line)
            if m:
                creds[m.group(1)] = m.group(2).strip()
    handle, pw = creds.get("BSKY_HANDLE"), creds.get("BSKY_APP_PASSWORD")
    if not handle or not pw:
        return None, "BSKY_HANDLE or BSKY_APP_PASSWORD empty"
    try:
        out = fetch_json(
            f"{BSKY_AUTH}/com.atproto.server.createSession",
            data={"identifier": handle, "password": pw},
        )
    except RuntimeError as e:
        return None, f"login failed: {e}"
    jwt = out.get("accessJwt")
    return (jwt, None) if jwt else (None, "login returned no accessJwt")


def _post_items(posts, since, tier):
    out = []
    for p in posts:
        rec = p.get("record", {}) or {}
        created = (rec.get("createdAt") or "")[:10]
        if created and created < since:
            continue
        handle = (p.get("author", {}) or {}).get("handle", "")
        rkey = (p.get("uri") or "").split("/")[-1]
        if not handle or not rkey:
            continue
        out.append({
            "source": "bsky.app",
            "source_tier": tier,
            "title": " ".join((rec.get("text") or "").split())[:160],
            "author": handle,
            "published_date": created,
            "url": f"https://bsky.app/profile/{handle}/post/{rkey}",
            "raw_summary": " ".join((rec.get("text") or "").split())[:1200],
        })
    return out


def pass_bsky_handles(sources, topics, since):
    handles = (sources.get("bluesky_handles", {}) or {}).get("track_b", []) or []
    items, errors = [], []
    for h in handles:
        url = (
            f"{BSKY_PUBLIC}/app.bsky.feed.getAuthorFeed"
            f"?actor={urllib.parse.quote(h)}&limit=50&filter=posts_no_replies"
        )
        try:
            data = fetch_json(url)
        except RuntimeError as e:
            errors.append(f"{h}: {e}")
            continue
        posts = [f.get("post", {}) for f in data.get("feed", [])]
        got = _post_items(posts, since, "BSKY")
        for it in got:
            it["followed_handle"] = h
        items.extend(got)
        if not got:
            errors.append(f"{h}: 0 posts in window (check the handle is right)")
    return items, errors


def pass_bsky_discovery(sources, topics, since):
    jwt, err = bsky_login()
    if not jwt:
        return [], [f"discovery skipped — {err}"]
    queries = (
        (sources.get("discovery", {}) or {})
        .get("bluesky_queries", {})
        .get("track_b", [])
    ) or []
    items, errors = [], []
    seen_uri = set()
    for q in queries:
        url = (
            f"{BSKY_AUTH}/app.bsky.feed.searchPosts"
            f"?q={urllib.parse.quote(q)}&limit=25&sort=latest"
        )
        try:
            data = fetch_json(url, headers={"Authorization": f"Bearer {jwt}"})
        except RuntimeError as e:
            errors.append(f"q={q}: {e}")
            continue
        fresh = [p for p in data.get("posts", []) if p.get("uri") not in seen_uri]
        for p in fresh:
            seen_uri.add(p.get("uri"))
        for it in _post_items(fresh, since, "BSKY"):
            it["discovery_query"] = q
            items.append(it)
    return items, errors


###############################################################################
### PASS: TRENDING  (Semantic Scholar — replaces OOIR)
###############################################################################

# OOIR (ooir.org) returned HTTP 403 on both sociology and political-science feeds
# starting Sep 22, 2026. The 403 is Cloudflare Bot Management (requires JS
# execution); it cannot be bypassed with header spoofing. This pass queries the
# Semantic Scholar free API for recently published papers in the same subject
# areas. It surfaces recently published papers rather than "most shared on social
# media" — that distinction should be noted in the scan log.
SEMANTIC_SCHOLAR_API = "https://api.semanticscholar.org/graph/v1"
_SS_FIELDS = "paperId,title,authors,year,publicationDate,citationCount,externalIds,abstract,venue"



def pass_trending(sources, topics, since):
    """
    Semantic Scholar replacement for OOIR (blocked by Cloudflare Bot Management
    since 2026-09-22). Surfaces recently published papers in the scan's subject
    areas. Not social-media trending — note the distinction in scan logs.
    """
    items = []
    errors = []
    seen_ids = set()

    trending_queries = sources.get("trending_queries", []) or [
        tp.get("name", "") for tp in topics.get("topics", [])[:4] if tp.get("name")
    ]
    for i, query_text in enumerate(trending_queries):
        if i > 0:
            time.sleep(4)       # Semantic Scholar free tier: ~100 req/5 min
        url = (
            f"{SEMANTIC_SCHOLAR_API}/paper/search"
            f"?query={urllib.parse.quote(query_text)}"
            f"&fields={urllib.parse.quote(_SS_FIELDS)}"
            f"&limit=25"
        )
        try:
            data = fetch_json(url)
        except RuntimeError as e:
            errors.append(f"trending ({query_text[:40]}...): {e}")
            continue

        for paper in data.get("data", []):
            pid = paper.get("paperId")
            if not pid or pid in seen_ids:
                continue
            pub_date = paper.get("publicationDate") or ""
            if not pub_date:
                year = paper.get("year")
                pub_date = f"{year}-01-01" if year else ""
            if pub_date and pub_date < since:
                continue
            seen_ids.add(pid)

            doi = (paper.get("externalIds") or {}).get("DOI")
            url_out = (
                f"https://doi.org/{doi}"
                if doi
                else f"https://www.semanticscholar.org/paper/{pid}"
            )
            authors = [
                (a.get("name") or "") for a in (paper.get("authors") or [])
            ]
            abstract = (paper.get("abstract") or "")
            items.append({
                "source": "semanticscholar.org",
                "source_tier": "A",
                "title": " ".join((paper.get("title") or "").split()),
                "author": authors[0] if authors else "",
                "all_authors": authors,
                "published_date": pub_date[:10] if pub_date else "",
                "venue": (paper.get("venue") or ""),
                "citation_count": paper.get("citationCount", 0),
                "url": url_out,
                "raw_summary": " ".join(abstract.split())[:1200],
            })

    return items, errors


###############################################################################
### CLOSE
###############################################################################

RUNNERS = {
    "arxiv": pass_arxiv,
    "osf": pass_osf,
    "journals": pass_journals,
    "bsky-handles": pass_bsky_handles,
    "bsky-discovery": pass_bsky_discovery,
    "trending": pass_trending,
}


def main():
    ap = argparse.ArgumentParser(description="Deterministic fetcher for /lit-scan")
    ap.add_argument("command", choices=["all"] + PASSES)
    ap.add_argument("--out", required=True, help="directory for JSON output")
    ap.add_argument("--since-days", type=int, default=45)
    args = ap.parse_args()

    os.makedirs(args.out, exist_ok=True)
    since = _iso(_now() - timedelta(days=args.since_days))
    sources, topics = load_config()

    todo = PASSES if args.command == "all" else [args.command]
    fetch_report = {
        "run_date": _iso(_now()),
        "since": since,
        "passes": {},
    }

    for name in todo:
        try:
            items, errors = RUNNERS[name](sources, topics, since)
            status = "ok" if items else ("empty" if not errors else "degraded")
        except Exception as e:                                  # noqa: BLE001
            items, errors, status = [], [f"{type(e).__name__}: {e}"], "failed"

        path = os.path.join(args.out, f"{name.replace('-', '_')}.json")
        with open(path, "w") as f:
            json.dump(items, f, indent=1)

        fetch_report["passes"][name] = {
            "status": status,
            "count": len(items),
            "errors": errors,
            "file": path,
        }
        print(f"{name:16s} {status:9s} {len(items):4d} items"
              f"{'  ' + errors[0][:70] if errors else ''}")

    rpath = os.path.join(args.out, "fetch_report.json")
    with open(rpath, "w") as f:
        json.dump(fetch_report, f, indent=1)
    print(f"\nreport: {rpath}")


if __name__ == "__main__":
    main()
