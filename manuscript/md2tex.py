"""Convert PAPER_draft_JA.md (a restricted Markdown subset) to LuaLaTeX source."""
import re
import sys
from pathlib import Path

SRC = Path(sys.argv[1])
DST = Path(sys.argv[2])

PREAMBLE = r"""\documentclass[a4paper,11pt]{ltjsarticle}
\usepackage[margin=25mm]{geometry}
\usepackage{amsmath,amssymb}
\usepackage{booktabs,array,longtable}
\usepackage[hidelinks]{hyperref}
\usepackage{seqsplit}
\setlength{\parskip}{0.4\baselineskip}
\setlength{\parindent}{0pt}
\setlength{\emergencystretch}{3em}
\renewcommand{\arraystretch}{1.25}
\raggedbottom
\setlength{\LTpre}{0.6\baselineskip}
\setlength{\LTpost}{0.4\baselineskip}
\hypersetup{pdftitle={@@TITLE@@},pdfauthor={@@AUTHOR@@}}
\begin{document}
"""

PREAMBLE_EN = PREAMBLE.replace(r"\documentclass[a4paper,11pt]{ltjsarticle}", r"\documentclass[a4paper,11pt]{article}").replace(r"\setlength{\emergencystretch}{3em}", r"\setlength{\emergencystretch}{8em}\tolerance=2000")
EN = SRC.stem.endswith("_EN")
if EN:
    PREAMBLE = PREAMBLE_EN
CONTINUED = "(continued)" if EN else "（続き）"
SHORT_TABLE = 6  # tables with at most this many rows are kept on one page

MATH = re.compile(r"(\$\$.*?\$\$|\$[^$]+?\$)", re.S)


def esc_text(s: str) -> str:
    out = []
    for part in re.split(r"(`[^`]+`)", s):
        if part.startswith("`") and part.endswith("`") and len(part) > 1:
            code = part[1:-1]
            for a, b in [("\\", r"\textbackslash{}"), ("_", r"\_"), ("#", r"\#"),
                         ("%", r"\%"), ("&", r"\&"), ("{", r"\{"), ("}", r"\}"),
                         ("<", r"\textless{}"), (">", r"\textgreater{}")]:
                code = code.replace(a, b)
            if re.fullmatch(r"[0-9a-f]{41,}", code):
                out.append(r"{\small\texttt{\seqsplit{" + code + "}}}")
            else:
                # allow line breaks after separators inside long identifiers and paths
                code = re.sub(r"(\\_|[./])(?=.)", lambda mm: mm.group(1) + r"\allowbreak{}", code)
                out.append(r"\texttt{" + code + "}")
            continue
        for a, b in [("\\", r"\textbackslash{}"), ("#", r"\#"), ("%", r"\%"),
                     ("&", r"\&"), ("_", r"\_"), ("~", r"\textasciitilde{}"),
                     ("^", r"\textasciicircum{}")]:
            part = part.replace(a, b)
        part = re.sub(r"\*\*(.+?)\*\*", r"\\textbf{\1}", part)
        part = re.sub(r"\*(.+?)\*", r"\\textit{\1}", part)
        out.append(part)
    return "".join(out)


def inline(s: str) -> str:
    s = re.sub(r"\*\*(.+?)\*\*", "\x01\\1\x02", s, flags=re.S)
    pieces = MATH.split(s)
    res = []
    for p in pieces:
        if p.startswith("$$"):
            res.append(r"\[" + p[2:-2] + r"\]")
        elif p.startswith("$"):
            res.append(p)
        else:
            res.append(esc_text(p))
    return "".join(res).replace("\x01", r"\textbf{").replace("\x02", "}")


def _visible(c: str) -> int:
    t = re.sub(r"\$([^$]*)\$", lambda m: re.sub(r"\\[A-Za-z]+|[{}^_]", "", m.group(1)), c)
    t = t.replace("**", "").replace("`", "")
    return sum(2 if ord(ch) > 0x2E7F else 1 for ch in t)


def table(rows):
    cells = [[c.strip() for c in r.strip().strip("|").split("|")] for r in rows]
    head, body = cells[0], cells[2:]
    n = len(head)
    body = [(r + [""] * n)[:n] for r in body]
    weights = [min(max(_visible(r[j]) for r in [head] + body), 36) + 6 for j in range(n)]
    total = sum(weights)
    spec = "".join(
        ">{\\raggedright\\arraybackslash}p{\\dimexpr(\\linewidth-%d\\tabcolsep)*%d/%d\\relax}" % (2 * n - 2, w, total)
        for w in weights)
    hdr = " & ".join(r"\textbf{" + inline(h) + "}" for h in head) + r" \\"
    rows_tex = [" & ".join(inline(c) for c in r) + r" \\" for r in body]
    if len(body) <= SHORT_TABLE:
        lines = [r"\par\medskip\noindent\begin{tabular}{@{}" + spec + "@{}}", r"\toprule", hdr, r"\midrule"]
        lines += rows_tex + [r"\bottomrule", r"\end{tabular}\par\medskip"]
        return "\n".join(lines)
    cont = r"\multicolumn{%d}{@{}l}{\small %s}\\" % (n, CONTINUED)
    lines = [r"\begin{longtable}{@{}" + spec + "@{}}",
             r"\toprule", hdr, r"\midrule", r"\endfirsthead",
             cont, r"\toprule", hdr, r"\midrule", r"\endhead",
             r"\bottomrule", r"\endlastfoot"]
    lines += rows_tex + [r"\end{longtable}"]
    return "\n".join(lines)


def main():
    text = SRC.read_text(encoding="utf-8")
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    lines = text.split("\n")
    tm = re.search(r"^#\s+(.*)$", text, flags=re.M)
    title = tm.group(1).strip() if tm else ""
    am = re.search(r"^\*\*([^*]+)\*\*\s*$", text, flags=re.M)
    plain = lambda t: re.sub(r"[\\{}$%#&_^~]", "", t)
    out = [PREAMBLE.replace("@@TITLE@@", plain(title)).replace("@@AUTHOR@@", plain(am.group(1)) if am else "")]
    i = 0
    title_done = False
    rules = 0
    para = []

    def flush():
        if para:
            out.append(inline("\n".join(para)) + "\n")
            para.clear()

    while i < len(lines):
        ln = lines[i]
        s = ln.strip()
        if s.startswith("$$") and not (s.endswith("$$") and len(s) > 2):
            # display math block spanning lines
            block = [ln]
            i += 1
            while i < len(lines) and not lines[i].strip().endswith("$$"):
                block.append(lines[i])
                i += 1
            block.append(lines[i])
            para.append("\n".join(block))
            i += 1
            continue
        if not s:
            flush()
            i += 1
            continue
        if s == "---":
            flush()
            rules += 1
            if rules == 1:  # only the rule under the title block is printed
                out.append(r"\medskip\hrule\medskip" + "\n")
            i += 1
            continue
        m = re.match(r"^(#{1,3})\s+(.*)$", s)
        if m:
            flush()
            level, t = len(m.group(1)), m.group(2)
            if level == 1 and not title_done:
                parts = re.split(r"\s+—\s+|:\s+", t, maxsplit=1)
                big, small = (r"\Large", r"\large") if EN else (r"\LARGE", r"\Large")
                block = "{" + big + r"\bfseries " + inline(parts[0]) + r"\par}"
                if len(parts) == 2:
                    sub = parts[1][0].upper() + parts[1][1:] if EN else parts[1]
                    block += r"\vspace{0.6ex}{" + small + r"\bfseries " + inline(sub) + r"\par}"
                out.append(r"\begin{center}" + block + r"\end{center}" + "\n")
                title_done = True
            else:
                t = re.sub(r"^[0-9.]+\s+|^付録\s*[A-Z]\s+", lambda mm: "", t) if False else t
                cmd = {1: "section*", 2: "section*", 3: "subsection*"}[level]
                if level == 2 and re.match(r"付録|Appendix", t):
                    out.append(r"\clearpage" + "\n")
                out.append("\\%s{%s}\n" % (cmd, inline(t)))
            i += 1
            continue
        if s.startswith("|"):
            flush()
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append(lines[i])
                i += 1
            out.append(table(rows) + "\n")
            continue
        if s.startswith(">"):
            flush()
            q = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                q.append(lines[i].strip()[1:].strip())
                i += 1
            out.append(r"\begin{quote}" + inline("\n".join(q)) + r"\end{quote}" + "\n")
            continue
        lm = re.match(r"^(\s*)([-*]|\d+\.)\s+(.*)$", ln)
        if lm:
            flush()
            env = "enumerate" if lm.group(2)[0].isdigit() else "itemize"
            items = []
            while i < len(lines):
                mm = re.match(r"^(\s*)([-*]|\d+\.)\s+(.*)$", lines[i])
                if mm:
                    items.append(mm.group(3))
                elif lines[i].startswith("  ") and lines[i].strip() and items:
                    items[-1] += "\n" + lines[i].strip()
                else:
                    break
                i += 1
            out.append("\\begin{%s}\n" % env + "\n".join(r"\item " + inline(t) for t in items) + "\n\\end{%s}\n" % env)
            continue
        para.append(ln)
        i += 1
    flush()
    out.append(r"\end{document}" + "\n")
    DST.write_text("\n".join(out), encoding="utf-8")


main()
