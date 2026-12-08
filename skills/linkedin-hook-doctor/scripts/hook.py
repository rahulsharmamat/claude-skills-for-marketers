#!/usr/bin/env python3
"""Score the hook of a LinkedIn post: the part readers see before "...see more".

Usage:
  hook.py "Your post text"          score text given as an argument
  hook.py --file post.txt           score a post saved in a file
  cat post.txt | hook.py            score text from stdin
  add --json for machine-readable output

The score is a checklist of craft rules, not a prediction of reach. LinkedIn
does not publish how its feed ranks posts, so no tool can promise engagement.
What a hook *can* be checked for is whether it is short enough to survive the
fold, specific, aimed at the reader, and free of the openers people scroll past.

No dependencies beyond the Python standard library.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict, dataclass, field

# LinkedIn truncates the feed preview after roughly this many characters or
# three lines, whichever comes first. Mobile shows less than desktop, so the
# stricter mobile figure is the one we score against.
FOLD_CHARS_MOBILE = 140
FOLD_CHARS_DESKTOP = 210
FOLD_LINES = 3
IDEAL_FIRST_LINE_WORDS = 12

WEAK_OPENERS = [
    r"i('m| am) (so )?(excited|thrilled|delighted|happy|proud|humbled|honou?red)",
    r"(excited|thrilled|delighted|happy|proud|humbled) to (share|announce)",
    r"i('m| am) pleased to",
    r"hey (everyone|all|folks|linkedin)",
    r"hello (everyone|all|linkedin|connections)",
    r"in today'?s (fast[- ]paced|ever[- ]changing|digital|competitive)",
    r"did you know",
    r"as (we all know|you all know|many of you know)",
    r"it'?s been a while",
    r"quick (update|announcement)",
    r"agree\??$",
]
BUZZWORDS = [
    "game-changer", "game changer", "synergy", "synergies", "leverage", "revolutionize",
    "revolutionise", "unlock", "delve", "paradigm", "disrupt", "disruptive", "cutting-edge",
    "next-level", "seamless", "holistic", "thought leader", "rockstar", "ninja",
    "groundbreaking", "transformative", "elevate", "supercharge",
]
TENSION_WORDS = [
    "but", "instead", "stop", "stopped", "wrong", "mistake", "nobody", "no one", "never",
    "why", "failed", "fired", "quit", "lost", "unpopular", "truth", "myth", "secret",
    "almost", "regret", "nobody tells", "worst",
]
CTA_BAIT = [r"comment (yes|below|\w+) (if|and|to)", r"like (this|if)", r"repost (this|if)", r"tag (someone|a friend)"]

WORD_RE = re.compile(r"[A-Za-z0-9'’-]+")
NUMBER_RE = re.compile(r"(?<![A-Za-z])(\d[\d,.]*\s*(%|x|k|m|cr|lakh|hrs?|hours?|days?|weeks?|months?|years?|yrs?)?|₹\s?\d|\$\s?\d)", re.I)
HASHTAG_RE = re.compile(r"(?<!\w)#\w+")
LINK_RE = re.compile(r"https?://\S+|www\.\S+", re.I)
EMOJI_RE = re.compile("[\U0001F300-\U0001FAFF☀-➿]")


@dataclass
class Check:
    name: str
    points: int
    max_points: int
    note: str


@dataclass
class Report:
    hook: str
    score: int
    grade: str
    checks: list[Check] = field(default_factory=list)
    fixes: list[str] = field(default_factory=list)


def extract_hook(post: str) -> str:
    """Return what shows above the fold: the first FOLD_LINES lines, cut at FOLD_CHARS_DESKTOP.

    Blank lines count as lines, because LinkedIn renders them as empty rows in the preview.
    Leading blank lines are ignored.
    """
    return _opening(post)[:FOLD_CHARS_DESKTOP].rstrip()


def _opening(post: str) -> str:
    """The first FOLD_LINES lines, uncut, so we can tell how far past the fold they run."""
    return "\n".join(ln.strip() for ln in post.strip().splitlines()[:FOLD_LINES])


def _has_phrase(text: str, phrases: list[str]) -> list[str]:
    low = text.lower()
    return [p for p in phrases if re.search(r"(?<![a-z])" + re.escape(p) + r"(?![a-z])", low)]


def score_hook(post: str) -> Report:
    """Score the opening of a post out of 100, with a reason and a fix for every lost point."""
    if not post or not post.strip():
        raise ValueError("post is empty")
    hook = extract_hook(post)
    first_line = hook.splitlines()[0]
    first_words = WORD_RE.findall(first_line)
    low_hook = hook.lower()
    checks: list[Check] = []
    fixes: list[str] = []

    # 1. Fits above the fold on mobile (20). Measure the uncut opening, not the truncated hook.
    n = len(_opening(post))
    if n <= FOLD_CHARS_MOBILE:
        checks.append(Check("fits the fold", 20, 20, f"{n} characters, fully visible on mobile"))
    elif n <= FOLD_CHARS_DESKTOP:
        checks.append(Check("fits the fold", 10, 20, f"{n} characters: visible on desktop, cut on mobile"))
        fixes.append(f"Trim the opening to under {FOLD_CHARS_MOBILE} characters so mobile readers see all of it.")
    else:
        checks.append(Check("fits the fold", 0, 20, f"{n} characters: the hook is cut off on every screen"))
        fixes.append("Put the point in the first line. Right now LinkedIn hides it behind 'see more'.")

    # 2. Short first line (15)
    wc = len(first_words)
    if wc == 0:
        checks.append(Check("short first line", 0, 15, "first line has no words"))
    elif wc <= IDEAL_FIRST_LINE_WORDS:
        checks.append(Check("short first line", 15, 15, f"{wc} words"))
    elif wc <= 20:
        checks.append(Check("short first line", 8, 15, f"{wc} words"))
        fixes.append(f"Cut the first line to {IDEAL_FIRST_LINE_WORDS} words or fewer, then break the line.")
    else:
        checks.append(Check("short first line", 0, 15, f"{wc} words in one line"))
        fixes.append("Split the first sentence. One short line, then a line break, reads faster in the feed.")

    # 3. Specific: a number, amount or timeframe (15)
    if NUMBER_RE.search(hook):
        checks.append(Check("specific", 15, 15, "has a number, amount or timeframe"))
    else:
        checks.append(Check("specific", 0, 15, "no number, amount or timeframe"))
        fixes.append("Add one concrete detail: a number, a time span or an amount (only if it's true).")

    # 4. Tension or curiosity (15)
    tension = _has_phrase(hook, TENSION_WORDS)
    if tension or "?" in hook:
        why = ", ".join(tension[:3]) if tension else "a question"
        checks.append(Check("tension", 15, 15, f"creates a gap: {why}"))
    else:
        checks.append(Check("tension", 0, 15, "states a fact with nothing at stake"))
        fixes.append("Open a gap the reader wants closed: a contrast ('but'), a mistake, or a question.")

    # 5. About the reader, not only the author (10)
    you = re.search(r"(?<![a-z])(you|your|you're|you’re)(?![a-z])", low_hook)
    i_count = len(re.findall(r"(?<![a-z])(i|i'm|i’m|my|me)(?![a-z])", low_hook))
    if you:
        checks.append(Check("reader focus", 10, 10, "speaks to the reader"))
    elif i_count <= 1:
        checks.append(Check("reader focus", 6, 10, "neutral voice"))
    else:
        checks.append(Check("reader focus", 3, 10, f"'I/my/me' {i_count} times, no 'you'"))
        fixes.append("Make the reader the subject: what does this story mean for them?")

    # 6. No weak or announcement opener (15)
    weak = [p for p in WEAK_OPENERS if re.search(p, low_hook)]
    if weak:
        checks.append(Check("no weak opener", 0, 15, "opens with a phrase people scroll past"))
        fixes.append("Drop the announcement opener. Lead with the result or the surprise, then say what happened.")
    else:
        checks.append(Check("no weak opener", 15, 15, "no stock opener"))

    # 7. Clean: no buzzwords, hashtags, links, engagement bait (10)
    problems = []
    buzz = _has_phrase(hook, BUZZWORDS)
    if buzz:
        problems.append("buzzwords: " + ", ".join(buzz[:3]))
        fixes.append("Swap buzzwords for plain words: say what actually changed.")
    if HASHTAG_RE.search(hook):
        problems.append("hashtags")
        fixes.append("Move hashtags to the end of the post.")
    if LINK_RE.search(hook):
        problems.append("a link")
        fixes.append("Move the link out of the hook (or into the first comment).")
    if any(re.search(p, low_hook) for p in CTA_BAIT):
        problems.append("engagement bait")
        fixes.append("Remove 'comment YES / like if' asks. LinkedIn has said it limits the reach of engagement bait.")
    if len(EMOJI_RE.findall(hook)) > 2:
        problems.append("more than two emoji")
        fixes.append("Keep the hook to two emoji or fewer.")
    pts = max(0, 10 - 4 * len(problems))
    checks.append(Check("clean", pts, 10, "; ".join(problems) if problems else "no clutter"))

    total = sum(c.points for c in checks)
    grade = "strong" if total >= 80 else "ok" if total >= 60 else "weak"
    # A hook with no number and no tension can still dodge every penalty and land
    # in the 60s. Avoiding mistakes isn't enough: without a hook, it's weak.
    hooked = any(c.points for c in checks if c.name in ("specific", "tension"))
    if not hooked:
        grade = "weak"
    # "I'm thrilled to announce" is the line readers skip, so it can't be strong.
    elif grade == "strong" and weak:
        grade = "ok"
    return Report(hook=hook, score=total, grade=grade, checks=checks, fixes=fixes)


def format_report(r: Report) -> str:
    out = [f"Hook score: {r.score}/100 ({r.grade})", "", "Hook as seen in the feed:", "  " + r.hook.replace("\n", "\n  "), ""]
    for c in r.checks:
        out.append(f"  {c.points:>2}/{c.max_points:<2} {c.name:<16} {c.note}")
    if r.fixes:
        out += ["", "Fixes:"] + [f"  - {f}" for f in r.fixes]
    return "\n".join(out)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("text", nargs="?", help="post text (omit to read --file or stdin)")
    ap.add_argument("--file", help="read the post from a file")
    ap.add_argument("--json", action="store_true", help="print JSON instead of text")
    args = ap.parse_args(argv)
    if args.text:
        post = args.text
    elif args.file:
        with open(args.file, encoding="utf-8") as fh:
            post = fh.read()
    else:
        post = sys.stdin.read()
    try:
        report = score_hook(post)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(asdict(report), ensure_ascii=False, indent=2) if args.json else format_report(report))
    return 0


if __name__ == "__main__":
    sys.exit(main())
