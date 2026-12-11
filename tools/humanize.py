"""One-off clean-up of AI tells in the English pages of balioffscript.com (Kai, 29 Nov 2026).

1. Long dashes (1,298 of them) become commas, colons, brackets or full stops, by context.
2. Contractions: 400k words had zero "don't", "isn't", "it's". No person writes like that.
3. AI-favourite filler: "genuinely" (282x) goes, "substantially more/less" becomes "much more/less",
   "rather than doing" becomes "instead of doing".
Headings and front matter keep their words (anchors and tuned titles stay stable); only their dashes change.

Usage: python3 humanize.py <file.md> ... [--write]   (without --write it prints a sample of the changes)
"""
import re
import sys

CONNECTORS = set("""which who whom whose where when while whereas and but or nor so yet not including especially
particularly plus although though because since unless if as even until before after rather instead like such with
without via mostly mainly typically usually often sometimes generally ideally preferably roughly broadly around almost
except besides then than to for from by at in on of per against beyond under over within between whether""".split())
PRONOUNS = set("this that these those it they there here you we i he she nobody none nothing everything everyone "
               "anything someone something".split())
VERBS = set("""is are was were will would can could should must may might has have had does do did means makes costs
matters happens works depends sits needs takes gets goes comes adds leaves gives keeps changes applies counts decides
explains helps hurts says shows tells protects ends starts puts runs pays saves fails breaks holds isn't aren't wasn't
won't can't doesn't don't didn't""".split())
NOT_LY = {"only", "early", "family", "daily", "monthly", "yearly", "weekly", "italy", "july", "supply", "apply", "reply",
          "fly", "ugly", "holy", "rely", "imply", "lily", "belly", "jelly", "rally", "tally", "ally", "assembly", "anomaly"}
TERM = re.compile(r"^\s*(?:[-*+]\s+|\d+[.)]\s+)?(?:\*\*[^*]+\*\*|\*[^*]+\*|_[^_]+_)$")


def cap(s):
    for i, ch in enumerate(s):
        if ch.isalpha():
            return s[:i] + ch.upper() + s[i + 1:]
    return s


def words(s, n=2):
    w = re.findall(r"[A-Za-z']+", s)
    return [x.lower() for x in w[:n]] + [""] * (n - len(w[:n]))


def single(a, b):
    a, b = a.rstrip(), b.lstrip()
    if not b:
        return a
    if not a:
        return b
    w1, w2 = words(b)
    if TERM.match(a):
        return a + ": " + b
    if w1 in CONNECTORS or (w1.endswith("ly") and w1 not in NOT_LY):
        return a + ", " + b
    if (w1 in PRONOUNS and (w2 in VERBS or "'" in w1)) or (w1.split("'")[0] in PRONOUNS and "'" in w1):
        if a[-1:] in ".!?:;,":
            return a + " " + cap(b)
        return a + ". " + cap(b)
    head = re.sub(r"\[[^\]]*\]\([^)]*\)", "", a)
    if ":" in head and "," in b:
        m = re.match(r"(.*?)([.!?]*)$", b, re.S)
        return a + " (" + m.group(1).rstrip() + ")" + m.group(2)
    return a + ": " + b


def pair(a, x, rest):
    a, x, rest = a.rstrip(), x.strip(), rest.lstrip()
    if not x:
        return single(a, rest)
    if "," in x or x[:1] in "*_" or len(x.split()) > 12:
        mid = " (" + x + ")"
        if words(rest, 1)[0] == "which":
            mid += ","
    else:
        mid = ", " + x + ","
    if not rest:
        return a + mid.rstrip(",")
    if rest[:1] in ".,;:!?)":
        return a + mid.rstrip(",") + rest
    return a + mid + " " + rest


def fix_sentence(s):
    segs = re.split(r"[ \t]*—[ \t]*", s)
    n = len(segs) - 1
    if n == 0:
        return s
    out, i = segs[0], 0
    while i < n:
        if n - i >= 2:
            out = pair(out, segs[i + 1], segs[i + 2])
            i += 2
        else:
            out = single(out, segs[i + 1])
            i += 1
    return out


def fix_dashes(line):
    if "—" not in line:
        return line
    lead = re.match(r"\s*", line).group(0)
    parts = re.split(r"((?<=[.!?])\s+)", line[len(lead):])
    return lead + "".join(fix_sentence(p) if "—" in p else p for p in parts)


NEG = [("do not", "don't"), ("does not", "doesn't"), ("did not", "didn't"), ("is not", "isn't"), ("are not", "aren't"),
       ("was not", "wasn't"), ("were not", "weren't"), ("cannot", "can't"), ("will not", "won't"),
       ("would not", "wouldn't"), ("should not", "shouldn't"), ("could not", "couldn't"), ("has not", "hasn't"),
       ("have not", "haven't"), ("had not", "hadn't")]
PRO = [("it is", "it's"), ("that is", "that's"), ("there is", "there's"), ("here is", "here's"), ("what is", "what's"),
       ("who is", "who's"), ("you are", "you're"), ("we are", "we're"), ("they are", "they're"), ("you will", "you'll"),
       ("i am", "I'm")]


def keep_case(src, rep):
    return rep[0].upper() + rep[1:] if src[0].isupper() else rep


def contract(t):
    for full, short in NEG:
        t = re.sub(r"\b" + full.replace(" ", r"\s") + r"\b", lambda m, s=short: keep_case(m.group(0), s), t, flags=re.I)
    for full, short in PRO:
        # Only where the pronoun starts a clause ("against it is limited" must stay), and only mid-clause: the next
        # thing must be a lowercase word or a digit, never punctuation ("whatever it is.").
        pat = (r"(^|[.!?:;,(]\s+|\*\*|\b(?:and|but|so|because|if|when|since|although|though|while|unless|until|that|"
               r"whether|why|how|where|what|once|then|or)\s+)(" + full.replace(" ", r"\s") + r")\b(?=\s+[a-z0-9*\"'(])")
        t = re.sub(pat, lambda m, s=short: m.group(1) + keep_case(m.group(2), s), t, flags=re.I)
    return t


COMPAR = r"(less|more|lower|higher|cheaper|better|worse|smaller|larger|bigger|faster|slower|longer|shorter|greater|stronger|weaker|safer|easier|harder)"


DET = (r"(?:a|an|the|what|one|any|some|by|for|in|on|at|to|from|with|as|through|under|over|after|before|its|their|"
       r"your|his|her|our|this|that|these|those|someone|something|anyone|anything|people|\d)")


def filler(t):
    t = re.sub(r"\bgenuinely\b", "really", t)
    t = re.sub(r"\bGenuinely\b", "Really", t)
    t = re.sub(r"\bsubstantially\s+" + COMPAR + r"\b", r"much \1", t)
    t = re.sub(r"\bSubstantially\s+" + COMPAR + r"\b", r"Much \1", t)
    t = re.sub(r"\brather than\s+(\w+ing)\b", r"instead of \1", t)
    # "X rather than the Y" -> "X, not the Y" (never at the start of a sentence: "Rather than..." stays)
    t = re.sub(r"(?<=[a-z0-9*)\]])(,)?\s+rather than\s+(?=" + DET + r"\b)", ", not ", t)
    return t


def protect(line, fn):
    """Apply fn outside `code` spans and link targets."""
    pieces = re.split(r"(`[^`]*`|\]\([^)]*\)|https?://\S+)", line)
    return "".join(p if i % 2 else fn(p) for i, p in enumerate(pieces))


def humanize(raw):
    _, fm, body = raw.split("---", 2)
    fm = "\n".join(fix_dashes(l) if re.match(r"(question|title|summary|applies|regulation):", l) else l
                   for l in fm.split("\n"))
    out = []
    for line in body.split("\n"):
        line = fix_dashes(line)
        if not line.lstrip().startswith("#"):
            line = protect(line, lambda p: filler(contract(p)))
        out.append(line)
    return "---" + fm + "---" + "\n".join(out)


if __name__ == "__main__":
    write = "--write" in sys.argv
    files = [a for a in sys.argv[1:] if not a.startswith("--")]
    changed = 0
    import difflib
    shown = 0
    for f in files:
        raw = open(f, encoding="utf-8").read()
        new = humanize(raw)
        if new != raw:
            changed += 1
            if write:
                open(f, "w", encoding="utf-8").write(new)
            elif shown < 400:
                for a, b in zip(raw.split("\n"), new.split("\n")):
                    if a != b and "—" in a and shown < 400:
                        print("-", a[:300]); print("+", b[:300]); print(); shown += 1
    print(f"{changed} of {len(files)} files {'changed' if write else 'would change'}")
