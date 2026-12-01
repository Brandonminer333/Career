#!/usr/bin/env python3
"""Generate resume/brandon-miner-resume.tex from config.json."""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = ROOT / "config.json"
OUT_TEX = ROOT / "resume" / "brandon-miner-resume.tex"

MONTH_ABBREV = {
    "january": "Jan",
    "february": "Feb",
    "march": "Mar",
    "april": "Apr",
    "may": "May",
    "june": "Jun",
    "july": "Jul",
    "august": "Aug",
    "september": "Sep",
    "october": "Oct",
    "november": "Nov",
    "december": "Dec",
}

SKILL_LABELS = {
    "programming": "Programming \\& Frameworks",
    "infrastructure": "Delivery \\& Infrastructure",
    "machine_learning": "ML \\& Data Systems",
}


def load_config() -> dict:
    return json.loads(CONFIG_PATH.read_text())


def escape_latex(text: str) -> str:
    """Escape LaTeX special characters in plain text from config."""
    replacements = {
        "\\": r"\textbackslash{}",
        "&": r"\&",
        "%": r"\%",
        "$": r"\$",
        "#": r"\#",
        "_": r"\_",
        "{": r"\{",
        "}": r"\}",
        "~": r"\textasciitilde{}",
        "^": r"\textasciicircum{}",
    }
    return "".join(replacements.get(ch, ch) for ch in text)


def abbreviate_date(value: str) -> str:
    value = value.strip()
    if not value:
        return ""
    if value.lower() == "present":
        return "present"
    parts = value.split()
    if len(parts) >= 2 and parts[0].lower() in MONTH_ABBREV:
        return f"{MONTH_ABBREV[parts[0].lower()]} {parts[1]}"
    return value


def format_date_range(start: str, end: str) -> str:
    start_s = abbreviate_date(start)
    end_s = abbreviate_date(end)
    if start_s and end_s:
        return f"{start_s} -- {end_s}"
    return start_s or end_s


def normalize_url(url: str) -> str:
    if url.startswith(("http://", "https://")):
        return url
    return f"https://{url}"


def display_url(url: str) -> str:
    return re.sub(r"^https?://", "", normalize_url(url)).rstrip("/")


def preamble() -> str:
    return r"""\documentclass[letterpaper,11pt]{article}
\usepackage{latexsym}
\usepackage[empty]{fullpage}
\usepackage{titlesec}
\usepackage{marvosym}
\usepackage[usenames,dvipsnames]{color}
\usepackage{verbatim}
\usepackage{enumitem}
\usepackage[hidelinks]{hyperref}
\usepackage{fancyhdr}
\usepackage[english]{babel}
\usepackage{tabularx}
\usepackage{fontawesome5}
\usepackage{multicol}
\setlength{\multicolsep}{-3.0pt}
\setlength{\columnsep}{-1pt}
\input{glyphtounicode}
\pagestyle{fancy}
\fancyhf{} % clear all header \& footer fields
\fancyfoot{}
\renewcommand{\headrulewidth}{0pt}
\renewcommand{\footrulewidth}{0pt}
% Adjust margins
\addtolength{\oddsidemargin}{-0.6in}
\addtolength{\evensidemargin}{-0.5in}
\addtolength{\textwidth}{1.19in}
\addtolength{\topmargin}{-.7in}
\addtolength{\textheight}{1.4in}
\urlstyle{same}
\raggedbottom
\raggedright
\setlength{\tabcolsep}{0in}
% Sections formatting
\titleformat{\section}{
  \vspace{-7pt}\scshape\raggedright\large\bfseries
}{}{0em}{}[\color{black}\titlerule \vspace{0pt}]
% Ensure that generated pdf is machine readable/ATS parsable
\pdfgentounicode=1

\newcommand{\resumeItem}[1]{
  \item\small{
    {#1 \vspace{-3pt}}
  }
}
\newcommand{\resumeSubheading}[4]{
  \vspace{-3pt}\item
    \begin{tabular*}{1.0\textwidth}[t]{l@{\extracolsep{\fill}}r}
      \textbf{#1} & \textbf{\small #2} \\
      \textit{\small#3} & \textit{\small #4} \\
    \end{tabular*}\vspace{-7pt}
}
\newcommand{\resumeSubheadingContinue}[2]{
  \vspace{-3pt}
    \begin{tabular*}{1.0\textwidth}[t]{l@{\extracolsep{\fill}}r}
      \textit{\small#1} & \textit{\small #2} \\
    \end{tabular*}\vspace{-7pt}
}
\newcommand{\resumeProjectHeading}[2]{
  \vspace{-3pt}\item
    \begin{tabular*}{1.0\textwidth}[t]{l@{\extracolsep{\fill}}r}
      \textbf{#1} & \textbf{\small #2} \\
    \end{tabular*}\vspace{-7pt}
}
\newcommand{\resumeSubItem}[1]{\resumeItem{#1}\vspace{0pt}}
\renewcommand\labelitemi{$\vcenter{\hbox{\tiny$\bullet$}}$}
\renewcommand\labelitemii{$\vcenter{\hbox{\tiny$\bullet$}}$}
\newcommand{\resumeSubHeadingListStart}{\begin{itemize}[leftmargin=0.0in, label={}]}
\newcommand{\resumeSubHeadingListEnd}{\end{itemize}}
\newcommand{\resumeItemListStart}{\begin{itemize}}
\newcommand{\resumeItemListEnd}{\end{itemize}\vspace{0pt}}
"""


def render_header(cfg: dict) -> str:
    p = cfg["profile"]
    links = p["links"]
    email = p["email"]
    linkedin = normalize_url(links["linkedin"])
    github = normalize_url(links["github"])
    summary = escape_latex(p.get("summary") or p.get("tagline", ""))

    return f"""\\begin{{document}}
    \\begin{{center}}
        {{\\Huge\\scshape {escape_latex(p['name'])}}}
        \\\\ {escape_latex(p['location'])}\\\\
        \\small
        \\href{{mailto:{email}}}{{{escape_latex(email)}}} ~
        \\href{{{linkedin}}}{{{escape_latex(display_url(linkedin))}}} ~
        \\href{{{github}}}{{{escape_latex(display_url(github))}}}
    \\end{{center}}

    \\begin{{center}}
    \\small
        {summary}
    \\end{{center}}
"""


def render_experience(cfg: dict) -> str:
    lines = [
        "\\section{Experience}",
        "    \\resumeSubHeadingListStart",
    ]
    for job in cfg["experience"]:
        role = escape_latex(job["role"])
        location = escape_latex(job.get("location", ""))
        org = escape_latex(job["org"])
        dates = escape_latex(format_date_range(job.get("start", ""), job.get("end", "")))
        lines.append("        \\resumeSubheading")
        lines.append(f"        {{{role}}}{{{location}}}")
        lines.append(f"            {{{org}}}{{{dates}}}")
        lines.append("            \\resumeItemListStart")
        for bullet in job.get("bullets", []):
            lines.append(f"                \\resumeItem{{{escape_latex(bullet)}}}")
        lines.append("            \\resumeItemListEnd")
        lines.append("")
    lines.append("    \\resumeSubHeadingListEnd")
    lines.append("")
    return "\n".join(lines)


def render_education(cfg: dict) -> str:
    lines = [
        "\\section{Education}",
        "  \\resumeSubHeadingListStart",
        "",
    ]
    for edu in cfg["education"]:
        school = escape_latex(edu["school"])
        location = escape_latex(edu.get("location", ""))
        degree = escape_latex(edu["degree"])
        dates = escape_latex(format_date_range(edu.get("start", ""), edu.get("end", "")))
        lines.append("    \\resumeSubheading")
        lines.append(f"    {{{school}}}{{{location}}}")
        lines.append(f"    {{{degree}}}{{{dates}}}")
        lines.append("")
    lines.append("  \\resumeSubHeadingListEnd")
    lines.append("")
    return "\n".join(lines)


def render_skills(cfg: dict) -> str:
    skills = cfg.get("skills", {})
    skill_lines: list[str] = []
    for key, label in SKILL_LABELS.items():
        items = skills.get(key)
        if not items:
            continue
        joined = ", ".join(escape_latex(item) for item in items)
        skill_lines.append(f"            \\textbf{{{label}}}{{: {joined}}} \\\\")
        skill_lines.append("")

    if not skill_lines:
        return ""

    # Drop trailing blank + \\ on last skill row
    while skill_lines and skill_lines[-1] == "":
        skill_lines.pop()
    if skill_lines and skill_lines[-1].rstrip().endswith("\\\\"):
        skill_lines[-1] = skill_lines[-1].rstrip()[:-2].rstrip()

    body = "\n".join(skill_lines)
    return f"""\\section{{Technical Skills}}
\\vspace{{-7pt}}
    \\begin{{itemize}}[leftmargin=0in, label={{}}]
        \\item {{\\small
{body}
        }}
    \\end{{itemize}}
"""


def render_tex(cfg: dict) -> str:
    parts = [
        preamble(),
        "",
        render_header(cfg),
        "",
        render_experience(cfg),
        render_education(cfg),
        render_skills(cfg),
        "",
        "\\end{document}",
        "",
    ]
    return "\n".join(parts)


def main() -> None:
    cfg = load_config()
    OUT_TEX.parent.mkdir(parents=True, exist_ok=True)
    OUT_TEX.write_text(render_tex(cfg))
    print(f"Wrote {OUT_TEX.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
