#!/usr/bin/env python3
"""Build and audit UTM-tagged links against a simple, GA4-friendly convention.

Usage:
  utm.py build URL --source S --medium M --campaign C [--content X] [--term T] [--id I]
  utm.py audit FILE [--site example.com]

No dependencies beyond the Python standard library.
"""
from __future__ import annotations

import argparse
import re
import sys
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

# Medium patterns that GA4's default channel grouping maps to a named channel
# (paid search/social, display, email, affiliate, referral, organic social/video,
# audio, SMS and push). Anything else tends to land in "Unassigned".
KNOWN_MEDIUM_RE = re.compile(
    r"^(.*cp.*|ppc|retargeting|paid.*|display|banner|expandable|interstitial|"
    r"e[-_]?mail|affiliate|referral|app|link|social|social[-_]network|social[-_]media|sm|"
    r".*video.*|organic|audio|sms|.*push|.*mobile.*|.*notification.*)$"
)
UTM_KEYS = ["utm_source", "utm_medium", "utm_campaign", "utm_content", "utm_term", "utm_id"]
REQUIRED = ["utm_source", "utm_medium", "utm_campaign"]
SOURCE_ALIASES = {"fb": "facebook", "ig": "instagram", "li": "linkedin", "tw": "x", "twitter": "x", "yt": "youtube"}
EMAIL_RE = re.compile(r"[^@\s]+@[^@\s]+\.[a-z]{2,}", re.I)
PHONE_RE = re.compile(r"\+?\d[\d\-\s]{8,}\d")


def normalise(value: str) -> str:
    """Lowercase, trim and turn spaces or underscores into single hyphens."""
    value = value.strip().lower()
    value = re.sub(r"[\s_]+", "-", value)
    value = re.sub(r"-{2,}", "-", value)
    return value.strip("-")


def build(url: str, **params: str | None) -> str:
    """Append normalised UTM params, keeping existing query params and the #fragment."""
    missing = [k for k in ("source", "medium", "campaign") if not params.get(k)]
    if missing:
        raise ValueError("missing required: " + ", ".join(missing))
    parts = urlsplit(url)
    if parts.scheme not in ("http", "https") or not parts.netloc:
        raise ValueError(f"not an absolute http(s) URL: {url}")
    query = [(k, v) for k, v in parse_qsl(parts.query, keep_blank_values=True) if not k.startswith("utm_")]
    for key in ("source", "medium", "campaign", "content", "term", "id"):
        val = params.get(key)
        if val:
            val = normalise(val)
            if key == "source":
                val = SOURCE_ALIASES.get(val, val)
            query.append((f"utm_{key}", val))
    return urlunsplit((parts.scheme, parts.netloc, parts.path, urlencode(query), parts.fragment))


def audit(url: str, site: str | None = None) -> list[str]:
    """Return a list of human-readable problems with one tracked link (empty means clean)."""
    problems: list[str] = []
    url = url.strip()
    if url.count("?") > 1:
        problems.append("more than one '?' in the URL")
    parts = urlsplit(url)
    if "utm_" in parts.fragment:
        problems.append("UTMs sit after '#', so analytics never sees them")
    params = dict(parse_qsl(parts.query, keep_blank_values=True))
    utms = {k: v for k, v in params.items() if k.startswith("utm_")}
    if not utms:
        return problems + ["no UTM parameters"]
    if site and parts.netloc.lower().removeprefix("www.") == site.lower().removeprefix("www."):
        problems.append("UTMs on an internal link overwrite the visitor's real source")
    for key in REQUIRED:
        if not utms.get(key):
            problems.append(f"missing {key}")
    for key, val in utms.items():
        if val != normalise(val):
            problems.append(f"{key}='{val}' should be '{normalise(val)}'")
        if EMAIL_RE.search(val) or PHONE_RE.search(val):
            problems.append(f"{key} looks like it contains personal data")
    src = normalise(utms.get("utm_source", ""))
    if src in SOURCE_ALIASES:
        problems.append(f"utm_source '{src}' should be '{SOURCE_ALIASES[src]}'")
    medium = normalise(utms.get("utm_medium", ""))
    if medium and not KNOWN_MEDIUM_RE.match(medium):
        problems.append(f"utm_medium '{medium}' isn't recognised by GA4's default channels, so traffic lands in 'Unassigned'")
    return problems


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build")
    b.add_argument("url")
    for f in ("source", "medium", "campaign", "content", "term", "id"):
        b.add_argument(f"--{f}", required=f in ("source", "medium", "campaign"))
    a = sub.add_parser("audit")
    a.add_argument("file", help="text file with one URL per line, or - for stdin")
    a.add_argument("--site", help="your own domain, to flag UTMs on internal links")
    args = p.parse_args(argv)

    if args.cmd == "build":
        try:
            print(build(args.url, source=args.source, medium=args.medium, campaign=args.campaign,
                        content=args.content, term=args.term, id=args.id))
        except ValueError as e:
            print(f"error: {e}", file=sys.stderr)
            return 2
        return 0

    lines = (sys.stdin if args.file == "-" else open(args.file, encoding="utf-8")).read().splitlines()
    urls = [u.strip() for u in lines if u.strip() and not u.startswith("#")]
    bad = 0
    for u in urls:
        issues = audit(u, args.site)
        if issues:
            bad += 1
            print(u)
            for i in issues:
                print(f"  - {i}")
    print(f"\n{len(urls)} links checked, {len(urls) - bad} clean, {bad} with problems")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
