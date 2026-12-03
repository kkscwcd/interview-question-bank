#!/usr/bin/env python3
"""One-off importer for the three "Senior ... Interview" .docx playbooks.

    python3 tools/import_playbooks.py "/Volumes/WorkData/Interview Prepration" OUT_DIR

Converts each document with pandoc, splits it into questions, cleans the
Word-specific formatting (code tables, callout tables, "Answer." labels),
re-indents code whose indentation was lost in the .docx, and writes one JSON
file per question bucket to OUT_DIR/import.json:

    [{"cat": "spring-boot", "topic": "security", "source": "EDP Q81",
      "q": "question text", "a": "markdown answer"}, ...]

tools/merge_playbooks.py then merges that JSON into content/.
"""
import html
import json
import re
import subprocess
import sys
from pathlib import Path

DOCS = {
    "EDP": "Senior_Backend_Java_Event_Driven_Interview_Playbook.docx",
    "JAM": "Senior_Backend_Java_Job_Aligned_Interview_Masterbook.docx",
    "CJS": "Senior_Core_Java_SQL_Interview_Masterbook.docx",
}

# (doc, first Q, last Q) -> (category, topic)
def ranges(spec):
    out = {}
    for doc, rows in spec.items():
        for qs, target in rows:
            for part in qs.split(","):
                a, _, b = part.partition("-")
                for n in range(int(a), int(b or a) + 1):
                    out[(doc, n)] = target
    return out

SB, ED, CJ, HB, SQ, SR = "spring-boot", "event-driven", "core-java", "hibernate", "sql", "senior-backend"
MAP = ranges({
    "EDP": [
        ("1-2,8", (SB, "auto-configuration")), ("3-5,9-11", (SB, "bean-loading")),
        ("6-7", (SB, "configuration-profiles")), ("12", (SB, "aop")),
        ("13-16,18-20", (SB, "rest-controllers")), ("17", (SB, "exception-handling")),
        ("21,93", (SB, "rest-clients")), ("22-25", (SB, "data-repositories")),
        ("26-29", (SB, "transactions")), ("30-34,37-38", (ED, "fundamentals")),
        ("35-36", (ED, "idempotency-reliability")), ("39-64", (ED, "kafka")),
        ("65-72", (ED, "solace")), ("73-80", (ED, "aws-sqs")), ("81-88", (SB, "security")),
        ("89-92,98", (SB, "actuator-production")), ("94-97", (SB, "spring-batch")),
        ("99", (SB, "testing")), ("100", (SR, "whiteboard-scenarios")),
    ],
    "JAM": [
        ("1-5", (SR, "ownership-behavioural")), ("6-7", (CJ, "modern-java")),
        ("8,10", (CJ, "java-basics")), ("9", (CJ, "strings-immutability")),
        ("11", (CJ, "exception-handling")), ("12-15", (CJ, "multithreading")),
        ("16-17", (SB, "auto-configuration")), ("18", (SB, "whats-new")),
        ("19-20", (SB, "bean-loading")), ("21", (SB, "configuration-profiles")),
        ("22", (SB, "aop")), ("23", (SB, "exception-handling")),
        ("24-26", (SB, "actuator-production")), ("27-28,31", (SB, "rest-controllers")),
        ("29-30", (SB, "rest-clients")), ("32-36", (SB, "graphql-grpc")),
        ("37-45", (SB, "security")), ("46,49-51,54", (HB, "session-states")),
        ("47", (HB, "configuration-mapping")), ("48,55", (HB, "caching-performance")),
        ("53", (SB, "transactions")), ("52,56-58,61-62", (SQ, "transactions-indexing")),
        ("59-60", (SQ, "querying-analytics")), ("63-64,70,76-77", (ED, "fundamentals")),
        ("65-69", (ED, "idempotency-reliability")), ("71-72", (ED, "kafka")),
        ("73", (ED, "aws-sqs")), ("74", (ED, "rabbitmq")), ("75", (ED, "solace")),
        ("78-85", (SR, "billing-consistency")), ("86-92", (SB, "testing")),
        ("93-100", (SR, "delivery-operations")),
    ],
    "CJS": [
        ("1-6,8", (CJ, "oop-concepts")), ("7,9,11,13-14,17,21-22,79", (CJ, "java-basics")),
        ("10,24,37-46", (CJ, "modern-java")), ("12,15-16", (CJ, "strings-immutability")),
        ("18-20", (CJ, "exception-handling")), ("23,25-36", (CJ, "collections")),
        ("47-62", (CJ, "multithreading")), ("63-76,80", (CJ, "jvm-memory")),
        ("77", (CJ, "io")), ("78", (CJ, "serialization")),
        ("81-95", (SQ, "querying-analytics")), ("96-110", (SQ, "transactions-indexing")),
    ],
})

ANSWER_LABEL = re.compile(r"^\*\*(Answer|Strong answer|Interview answer)\.\*\*\s*")
CALLOUT2 = re.compile(r"^\| \*\*([A-Z][A-Za-z -]+?):?\*\* \| (.*) \|$")   # | **KEY CONCEPTS** | text |
CALLOUT1 = re.compile(r"^\| \*\*([A-Z][A-Za-z -]+?):\*\* (.*) \|$")       # | **Common trap:** text |
SEP = re.compile(r"^\|(-+\|)+$")
CALLOUT_NAMES = {
    "key concepts": "Key concepts", "interview trap": "Interview trap", "common trap": "Common trap",
    "senior signal": "Senior signal", "senior-level signal": "Senior signal",
    "version note": "Version note", "interview rule": "Interview rule",
}


def pandoc(path):
    return subprocess.run(["pandoc", str(path), "-t", "gfm", "--wrap=none"],
                          check=True, capture_output=True, text=True).stdout


# ---------------------------------------------------------------- code blocks
SQL_START = re.compile(r"^(SELECT|WITH|CREATE|INSERT|UPDATE|DELETE|ALTER|DROP|EXPLAIN|BEGIN|COMMIT|"
                       r"ROLLBACK|SET|FROM|WHERE|GRANT|UNION|LOCK|SHOW)\b|^--", re.I)


def lang_of(lines):
    first = next((l for l in lines if l.strip()), "")
    body = "\n".join(lines)
    if SQL_START.match(first) and not re.search(r"\b(public|private|class|void|return)\b", body):
        return "sql"
    if re.match(r"^(stages:|apiVersion:|spring:|[a-z_-]+:\s*$|[a-z_.-]+:\s+\S)", first) and "{" not in body:
        return "yaml"
    if re.match(r"^(\$ |#!|jcmd|jstack|jmap|java |curl |gradle|\./gradlew|kubectl|docker|git )", first):
        return "bash"
    if re.match(r"^(type |query |schema |extend type )", first):
        return "graphql"
    if re.match(r"^(syntax =|service |message |rpc )", first):
        return "protobuf"
    if re.match(r"^(plugins|dependencies|subprojects|allprojects|tasks\.)", first):
        return "kotlin"
    if re.match(r"^(@|public |private |protected |class |record |interface |enum |final |import |package |//)", first):
        return "java"
    return None                      # unknown: same language as the previous chunk


def reindent_braces(lines):
    out, level = [], 0
    for raw in lines:
        s = raw.strip()
        if not s:
            out.append("")
            continue
        code = re.sub(r'"(\\.|[^"\\])*"', '""', s)          # ignore braces inside strings
        code = re.sub(r"//.*$", "", code)
        lead_close = len(re.match(r"^[)}\]]*", code).group(0))
        indent = max(level - lead_close, 0)
        cont = 1 if s.startswith((".", "&&", "||", "?", ":")) and not s.startswith("::") else 0
        out.append("    " * (indent + cont) + s)
        level = max(level + code.count("{") + code.count("(") + code.count("[")
                    - code.count("}") - code.count(")") - code.count("]"), 0)
    return out


def reindent_sql(lines):
    out, depth = [], 0
    clause = re.compile(r"^(SELECT|FROM|WHERE|GROUP BY|ORDER BY|HAVING|LIMIT|OFFSET|FETCH|UNION|"
                        r"WITH|INSERT|UPDATE|DELETE|SET|VALUES|RETURNING|ON CONFLICT|CREATE|ALTER|"
                        r"WINDOW|QUALIFY|EXPLAIN|BEGIN|COMMIT|ROLLBACK|\)|--|"
                        r"((LEFT|RIGHT|FULL|INNER|CROSS)( OUTER)? )?JOIN\b)", re.I)
    for raw in lines:
        s = raw.strip()
        if not s:
            out.append("")
            continue
        lead_close = len(re.match(r"^\)*", s).group(0))
        d = max(depth - lead_close, 0)
        pad = "    " * d if d else ("" if clause.match(s) else "  ")
        out.append(pad + s)
        depth = max(depth + s.count("(") - s.count(")"), 0)
    return out


def code_block(cell_html):
    text = re.sub(r"<br\s*/?>\n?", "\n", cell_html)
    text = re.sub(r"</p>\s*<p>", "\n", text)
    text = re.sub(r"<[^>]+>", "", text)
    text = html.unescape(text).replace(" ", " ")
    lines = text.split("\n")
    while lines and not lines[0].strip():
        lines.pop(0)
    label = lines[0].strip() if lines else ""
    if re.fullmatch(r"(// ?)?[A-Za-z ]{2,30}", label) and (label.isupper() or label.startswith("//")):
        lines = lines[1:]
    while lines and not lines[0].strip():
        lines.pop(0)
    while lines and not lines[-1].strip():
        lines.pop()
    # split into chunks at blank lines, classify, then merge neighbours of one language
    chunks, cur = [], []
    for l in lines + [""]:
        if l.strip():
            cur.append(l)
        elif cur:
            chunks.append(cur); cur = []
    groups = []
    for ch in chunks:
        lg = lang_of(ch) or (groups[-1][0] if groups else "java")
        if groups and groups[-1][0] == lg:
            groups[-1][1].extend([""] + ch)
        else:
            groups.append([lg, list(ch)])
    out = []
    for lg, ls in groups:
        if lg in ("java", "kotlin", "graphql", "protobuf"):
            ls = reindent_braces(ls)
        elif lg == "sql":
            ls = reindent_sql(ls)
        out.append(f"```{lg}\n" + "\n".join(ls) + "\n```")
    return "\n\n".join(out)


def convert_tables(md):
    def repl(m):
        t = m.group(0)
        cells = re.findall(r"<t[hd][^>]*>(.*?)</t[hd]>", t, re.S)
        cells = [c for c in cells if re.sub(r"<[^>]+>|\s", "", c)]
        if not cells:
            return ""
        first = re.sub(r"<[^>]+>", "", cells[0]).strip()
        if len(cells) == 2 and re.fullmatch(r"[A-Z]{2,10}", first):           # header row + code body
            return "\n" + code_block(cells[1]) + "\n"
        if len(cells) == 1:
            if re.fullmatch(r"[A-Z][A-Z ]{3,60}", first.split("\n")[0]) and "<br" not in cells[0][:200] \
                    and not re.match(r"(JAVA|SQL)\b", first):
                # a one-cell note table ("THE INTERVIEW CORRECTION THAT MATTERS"): keep as a quote
                body = re.sub(r"<[^>]+>", " ", cells[0])
                body = html.unescape(re.sub(r"\s+", " ", body)).strip()
                return f"\n> {body}\n"
            return "\n" + code_block(cells[0]) + "\n"
        # a real data table: render as Markdown
        rows = re.findall(r"<tr[^>]*>(.*?)</tr>", t, re.S)
        mrows = []
        for r in rows:
            cs = re.findall(r"<t[hd][^>]*>(.*?)</t[hd]>", r, re.S)
            cs = [html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", c))).strip().replace("|", "\\|") for c in cs]
            mrows.append("| " + " | ".join(cs) + " |")
        if mrows:
            n = mrows[0].count(" | ") + 1
            mrows.insert(1, "|" + "---|" * n)
        return "\n" + "\n".join(mrows) + "\n"
    return re.sub(r"<table.*?</table>", repl, md, flags=re.S)


def clean_answer(text):
    text = convert_tables(text)
    out, lines, i = [], text.split("\n"), 0
    while i < len(lines):
        l = lines[i]
        m = CALLOUT2.match(l) or CALLOUT1.match(l)
        if m and m.group(1).lower() in CALLOUT_NAMES:
            name = CALLOUT_NAMES[m.group(1).lower()]
            body = m.group(2).strip().rstrip("|").strip()
            if name == "Key concepts":
                out.append(f"**{name}:** {body}")
            else:
                out.append(f"> **{name}:** {body}")
            if i + 1 < len(lines) and SEP.match(lines[i + 1]):
                i += 1
            i += 1
            continue
        if m and m.group(1).upper() == "PRIMARY OFFICIAL REFERENCES":
            i += 2
            continue
        if l.strip() == "LIKELY COUNTER-QUESTIONS":
            out.append("**Likely follow-up questions:**")
            i += 1
            continue
        if re.match(r"^\*\*SECTION \d+", l) or re.fullmatch(r"APPENDIX [A-Z]", l.strip()):
            i += 1
            continue
        out.append(ANSWER_LABEL.sub("", l))
        i += 1
    text = "\n".join(out)
    text = re.sub(r"\n{3,}", "\n\n", text).strip()
    # list items separated by blank lines -> tight lists
    text = re.sub(r"(?m)^(- .+)\n\n(?=- )", r"\1\n", text)
    text = re.sub(r"(?m)^(- .+)\n\n(?=- )", r"\1\n", text)
    return text


def split_doc(md, doc):
    items = []
    # '#' lines inside code tables are shell comments, not headings
    md = re.sub(r"<table.*?</table>", lambda m: re.sub(r"(?m)^#", "&#35;", m.group(0)), md, flags=re.S)
    parts = re.split(r"(?m)^(#{1,2} .*)$", md)
    h1 = ""
    for k in range(1, len(parts), 2):
        head, body = parts[k], parts[k + 1]
        if head.startswith("# "):
            h1 = re.sub(r"\*", "", head[2:]).strip()
            continue
        title = re.sub(r"\*\*", "", head[3:]).strip()
        m = re.match(r"Q(\d+)\.\s*(.*)", title)
        if m:
            n, q = int(m.group(1)), m.group(2).strip()
            target = MAP.get((doc, n))
            if not target:
                print(f"  unmapped {doc} Q{n}: {q[:60]}", file=sys.stderr)
                continue
        elif h1 == "Ten Whiteboard Scenarios":
            q = "Scenario: " + re.sub(r"^\d+\.\s*", "", title)
            target, n = (SR, "whiteboard-scenarios"), 0
            body = "Answer using: contract → state and transaction → failure behaviour → observability → testing → rollout.\n\n" + body
        else:
            continue
        # drop a trailing section-heading paragraph that belongs to the next section
        body = re.split(r"(?m)^\*\*SECTION \d+", body)[0]
        items.append({"cat": target[0], "topic": target[1], "source": f"{doc} Q{n}" if n else f"{doc} {title}",
                      "q": q, "a": clean_answer(body)})
    return items


def main():
    src, out = Path(sys.argv[1]), Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    allitems = []
    for key, name in DOCS.items():
        md = pandoc(src / name)
        items = split_doc(md, key)
        print(f"{key}: {len(items)} questions", file=sys.stderr)
        allitems += items
    (out / "import.json").write_text(json.dumps(allitems, indent=1, ensure_ascii=False))
    print(f"total {len(allitems)}", file=sys.stderr)


if __name__ == "__main__":
    main()
