#!/usr/bin/env python3
"""Import interview Q&A from Word documents into content/ Markdown files.

Usage:
    python3 tools/import_word.py "/path/to/Interview question"

Requires pandoc. .doc files are converted with macOS `textutil` first.
Each document is split into individual questions, code samples are put in
fenced blocks, duplicate questions are dropped, and every question is filed
under a category/subcategory (see SOURCES and RULES below).
"""
import html
import re
import textwrap
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONTENT = ROOT / "content"

# ---------------------------------------------------------------- catalogue
CATEGORIES = {
    "core-java": ("Core Java", 1, "Language fundamentals, OOP, collections, multithreading, exceptions, JVM and more."),
    "spring": ("Spring", 2, "Spring Framework: IoC container, beans, AOP, data access and web."),
    "hibernate": ("Hibernate", 5, "ORM with Hibernate: mapping, sessions, HQL and caching."),
}

SUBCATEGORIES = {
    "core-java": [
        ("java-basics", "Java Basics"),
        ("oop-concepts", "OOP Concepts"),
        ("strings-immutability", "Strings & Immutability"),
        ("collections", "Collections"),
        ("multithreading", "Multithreading"),
        ("exception-handling", "Exception Handling"),
        ("serialization", "Serialization"),
        ("inner-classes", "Inner Classes"),
        ("jvm-memory", "JVM, Class Loading & Memory"),
        ("io", "Java I/O"),
        ("jdbc", "JDBC"),
        ("gui-applets", "AWT, Swing & Applets"),
    ],
    "spring": [
        ("spring-basics", "Spring Basics & Modules"),
        ("ioc-beans", "IoC Container & Beans"),
        ("aop", "Aspect-Oriented Programming (AOP)"),
        ("data-access", "Data Access & JDBC Template"),
    ],
    "hibernate": [
        ("hibernate-basics", "Hibernate Basics"),
        ("configuration-mapping", "Configuration & Mapping"),
        ("session-states", "Session, Transactions & Object States"),
        ("hql-criteria", "HQL & Criteria Queries"),
        ("caching-performance", "Caching & Performance"),
    ],
}

# Keyword rules, checked in order against the question text. First match wins;
# no match falls back to the first subcategory of the category.
RULES = {
    "core-java": [
        ("java-basics", r"\bmain\s*\(|\bpackage statement|source code file"),
        ("serialization", r"serializ|transient|externaliz"),
        ("exception-handling", r"exception|throw|\btry\b|\bcatch\b|finally"),
        ("multithreading", r"thread|synchroni|\bwait\b|wait\(|notify|deadlock|runnable|\block|volatile|concurren|daemon"),
        ("collections", r"collection|queue|\blist\b|\bmap\b|\bset\b|vector|hashtable|hashmap|arraylist|linkedlist|treemap|iterator|enumeration|comparator|comparable|hashcode|hashset"),
        ("inner-classes", r"inner class|nested class|anonymous"),
        ("strings-immutability", r"\bstring|immutable|stringbuffer|stringbuilder"),
        ("jvm-memory", r"garbage|\bjvm\b|class ?loader|\bheap\b|\bstack\b|memory|finalize|\bgc\b|classpath"),
        ("gui-applets", r"applet|\bawt\b|swing|layout|\bevent|\bframe\b|\bpanel\b|component|jframe|listener|adapter class|canvas|\bmenu|dialog|checkbox|gui|paint|repaint"),
        ("io", r"\bstream|\bfile|reader|writer|\bi/o\b|console|readline|read\(\)"),
        ("jdbc", r"jdbc|resultset|rowset|preparedstatement|callablestatement|\bdriver\b|database"),
        ("oop-concepts", r"polymorph|inherit|encapsul|abstract|interface|overload|overrid|constructor|\bsuper\b|this\(\)|\bobject\b|\bclass\b"),
    ],
    "spring": [
        ("aop", r"\baop\b|aspect|advice|pointcut|joint?point|weaving|proxy|introduction|autoproxy"),
        ("data-access", r"jdbc|\bdao\b|datasource|template|transaction|hibernate|\borm\b|preparedstatement|rowcallback|batch|data ?access|persistence|object/relational|exception"),
        ("ioc-beans", r"\bbean|\bioc\b|dependency injection|inject|wiring|autowir|factory|application ?context|container|lifecycle|singleton|prototype|\bevent|listener|configuration file|spring application contain"),
    ],
    "hibernate": [
        ("caching-performance", r"cache|lazy|fetch|performance|dirty|n\+1|optimi"),
        ("hql-criteria", r"\bhql\b|query|criteria|\bjoin|named|\bsql\b|projection|restriction"),
        ("session-states", r"session|state|transient|persistent|detached|\bload\b|\bget\b|save|update|merge|flush|transaction|evict|refresh"),
        ("configuration-mapping", r"mapping|\bcfg\b|configur|\bmap\b|component|inheritance|association|generator|primary key|one-to|many-to|cascade|inverse|\btag|properties|dialect|xml"),
    ],
}

# Source document -> (category, fixed subcategory or None to classify by RULES)
SOURCES = {
    "Collections/Collections .docx": ("core-java", "collections"),
    "Collections/Collections 2.docx": ("core-java", "collections"),
    "Collections/Thread.docx": ("core-java", "multithreading"),
    "Collections/Exception.docx": ("core-java", "exception-handling"),
    "Collections/Serialization.docx": ("core-java", "serialization"),
    "Collections/Immutable.docx": ("core-java", "strings-immutability"),
    "Collections/Inner Class.docx": ("core-java", "inner-classes"),
    "Collections/OOPS Concept.docx": ("core-java", "oop-concepts"),
    "Collections/core java interview que...docx": ("core-java", None),
    "Collections/Miscellaneous  Java Questions.doc": ("core-java", None),
    "Collections/Spring Framework Interview Questions.doc": ("spring", None),
    "Collections/Hibernate.docx": ("hibernate", None),
    "My solution/javagiant/MyCoreJavaQuestion.doc": ("core-java", None),
}

# Small fixes for question titles that were damaged in the original documents.
TITLE_FIXES = {
    r"java\.lang\s*\.\s*": "java.lang.",
    r"^hat does ORM": "What does ORM",
    r"^what is the advantage of Hibernate over jdbc": "What is the advantage of Hibernate over JDBC",
}

MOJIBAKE = {
    "â€œ": "“", "â€\x9d": "”", "â€™": "’", "â€˜": "‘", "â€“": "–",
    "â€”": "—", "â€¦": "…", "â€": "”", "Â ": " ", "Â": "",
}

# ---------------------------------------------------------------- conversion

def to_markdown(path: Path) -> str:
    if path.suffix.lower() == ".doc":
        html_src = subprocess.run(["textutil", "-convert", "html", "-stdout", str(path)],
                                  check=True, capture_output=True).stdout
        md = subprocess.run(["pandoc", "-f", "html", "-t", "gfm", "--wrap=none"],
                            input=html_src, check=True, capture_output=True).stdout
    else:
        md = subprocess.run(["pandoc", str(path), "-t", "gfm", "--wrap=none"],
                            check=True, capture_output=True).stdout
    return md.decode("utf-8")


def clean(md: str) -> str:
    for bad, good in MOJIBAKE.items():
        md = md.replace(bad, good)
    md = md.replace(" ", " ").replace("�", "")
    md = re.sub(r'<span class="Apple-converted-space">(.*?)</span>', lambda m: m.group(1), md)
    md = re.sub(r"</?span[^>]*>", "", md)
    md = re.sub(r"</?(div|font|o:p|u)\b[^>]*>", "", md)
    md = re.sub(r'HYPERLINK\s+\\?"[^"]*"(\s*\\+o\s*"[^"]*")?', "", md)
    md = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", md)              # images (none survive)
    md = re.sub(r"\[([^\]]*)\]\((?:[^()]|\([^)]*\))*\)", r"\1", md)  # links -> text
    lines = md.split("\n")
    lines = [re.sub(r"^(> ?)+", "", l) for l in lines]      # Word quote styling, not real quotes
    return "\n".join(lines)


def blocks_of(md: str):
    out, cur = [], []
    for line in md.split("\n"):
        if line.strip() == "":
            if cur:
                out.append("\n".join(cur)); cur = []
        else:
            cur.append(line.rstrip("\n"))
    if cur:
        out.append("\n".join(cur))
    return out

# ---------------------------------------------------------------- questions

Q_PREFIX = re.compile(r"^\s*(?:Q\s*\.?\s*\d+\s*[\)\.:\-]*|Q\s+(?=[A-Za-z])|Question\s*:|\.?\s*\d+\s*[\.\)]+)\s*", re.I)
ANS_PREFIX = re.compile(r"^\s*(?:\*\*)?\s*(?:Ans(?:wer)?\s*[:\)]*\s*[:\)]?|A\s*[:.](?=\s)|A\s*-)\s*(?:\*\*)?\s*", re.I)


def plain(s: str) -> str:
    s = s.replace("**", "")
    s = re.sub(r"\\(.)", r"\1", s)
    return re.sub(r"\s+", " ", s).strip()


def split_question(block: str):
    """Return (question, answer_rest) if the block starts a question, else None."""
    first, _, tail = block.partition("\n")
    m = re.match(r"^\s*\*\*\s*Question\s*:\s*\*\*\s*(.+)$", first, re.I)
    if m:                                   # only the label is bold
        q = plain(m.group(1)).strip(" :-")
        if len(q) >= 5:
            return q[0].upper() + q[1:], tail.strip()
    if "**" not in first:
        return None
    probe = first.replace("**", "").strip()
    if not Q_PREFIX.match(probe):
        return None
    if block.lstrip().startswith("**"):
        body = block.lstrip()[2:]
    else:
        body = block
    end = body.find("**")
    line_end = body.find("\n") if "\n" in body else len(body)
    last = body.rfind("**", 0, line_end)
    if end == -1:
        q, rest = body, ""
    elif last > end and len(body[last + 2:line_end].strip()) <= 3:
        # question split into several bold pieces (old hyperlinks): take the whole line
        q, rest = body[:line_end], body[line_end:]
    else:
        q, rest = body[:end], body[end + 2:]
        head, nl, tail = rest.partition("\n")
        if head.strip() and len(head.replace("**", "").strip()) <= 3:   # stray "?" after the bold text
            q, rest = q + head.replace("**", ""), tail
    q = Q_PREFIX.sub("", plain(q)).strip(" :-")
    if len(q) < 5:
        return None
    for pat, fix in TITLE_FIXES.items():
        q = re.sub(pat, fix, q, flags=re.I)
    q = q[0].upper() + q[1:]
    q = re.sub(r"\s+\?", "?", q)
    return q, rest.strip()


CODE_START = re.compile(
    r"^\s*(public|private|protected|class|import|package|interface|static|final|abstract|void|int|long|"
    r"String|Object|boolean|double|float|char|try\s*\{|catch\s*\(|finally|for\s*\(|while\s*\(|if\s*\(|"
    r"else|return\b|new\s|@\w+|<\?xml|<\w+[^>]*>|</\w+>|\}|\{|//|/\*|System\.|synchronized|throw\s|"
    r"[A-Z]\w*(<[^>]*>)?\s+\w+\s*=|\w+\.\w+\(.*\)\s*;)")


def code_text(block: str) -> str:
    s = block
    s = re.sub(r"(?<!\\)\*\*?", "", s)          # emphasis markers (literal * are escaped)
    s = re.sub(r"(?<!\\)(?<![\w])_(?=\w)|(?<=\w)(?<!\\)_(?![\w])", "", s)
    s = re.sub(r"\\(.)", r"\1", s)
    s = html.unescape(s)
    s = re.sub(r" {2,}\n", "\n", s)
    return s.rstrip()


def is_code_line(line: str) -> bool:
    t = code_text(line).strip()
    if not t:
        return False
    if t in ("{", "}", "};", "});", "})"):
        return True
    if re.match(r"^([-*] |\d+\.\s|#|\|)", line.strip()):
        return False
    sym = sum(t.count(c) for c in ";{}=()<>")
    words = len(t.split())
    ends_code = t.endswith((";", "{", "}"))
    prose = re.search(r"[a-z]{2,}[,.:] [A-Za-z]", t) or (t[-1] in ".?:" and words > 4)
    if prose and not ends_code:
        return False
    if ends_code and sym >= 1:
        return True
    if re.match(r"^<[\w:]+(\s+[\w:.-]+=\"[^\"]*\")*\s*/?$", t) or re.match(r"^[\w:.-]+=\"[^\"]*\"\s*/?>?$", t):
        return True                                           # tag split over lines
    if re.match(r"^</?[\w:.-]+(\s[^>]*)?/?>", t) and t.endswith(">"):
        return True                                           # XML config
    if re.match(r"^[\w.<>\[\], ]+\([^()]*\)$", t) and words <= 6:
        return True                                           # a bare method call
    if CODE_START.match(t) and sym >= 1 and words <= 14 and not prose:
        return True
    return False


def answer_markdown(blocks):
    out, code, text = [], [], []

    def flush_text():
        if text:
            out.append("  \n".join(text))
            text.clear()

    def flush_code():
        if code:
            body = textwrap.dedent("\n".join(code)).strip("\n")
            lang = "xml" if body.lstrip().startswith("<") else "java"
            out.append(f"```{lang}\n{body}\n```")
            code.clear()

    for b in blocks:
        if re.match(r"^\s*([-*] |\d+\.\s|\|)", b):        # lists / tables stay as they are
            flush_code()
            out.append(b)
            continue
        for line in re.split(r" {2,}\n|\\\n|\n", b):
            line = re.sub(r"^\s*(\*\*)?\s*Ans(wer)?\s*[:)]+\s*[:)]?\s*(\*\*)?\s*", "", line)
            if is_code_line(line):
                flush_text()
                code.append(code_text(line))
            elif line.strip():
                line = re.sub(r"^\s*(\*\*)?\s*Ans(wer)?\s*[:)]+\s*[:)]?\s*(\*\*)?\s*", "", line)
                if not line.strip() or line.strip() == "**":
                    continue
                if code and not text and len(line.strip()) < 3:
                    continue
                flush_code()
                text.append(line.strip())
        flush_text()
    flush_code()
    md = "\n\n".join(out).strip()
    if out:
        md = ANS_PREFIX.sub("", md, count=1)
    return md.strip()


def split_embedded(blocks):
    """Break a block wherever a later line starts a new question."""
    out = []
    for b in blocks:
        cur = []
        for line in b.split("\n"):
            if cur and "**" in line and Q_PREFIX.match(line.replace("**", "").strip()) \
                    and re.match(r"^\s*\**\s*(Q\s*\.?\s*\d|Q\s+[A-Za-z]|Question\s*:|\d+\s*[.)])", line, re.I):
                out.append("\n".join(cur)); cur = []
            cur.append(line)
        out.append("\n".join(cur))
    return out


def parse(md: str):
    qas, cur_q, cur_blocks = [], None, []
    for b in split_embedded(blocks_of(md)):
        hit = split_question(b)
        if hit:
            if cur_q:
                qas.append((cur_q, cur_blocks))
            cur_q, rest = hit
            cur_blocks = [rest] if rest else []
        elif cur_q:
            cur_blocks.append(b)
    if cur_q:
        qas.append((cur_q, cur_blocks))
    return [(q, answer_markdown(bl)) for q, bl in qas]


def parse_misc(md: str):
    """The miscellaneous doc keeps its titles in hyperlink tooltips; split it by hand."""
    blocks = blocks_of(md)
    loader, rowset, target = [], [], None
    for b in blocks:
        p = plain(b)
        if p.startswith("Miscellaneous") or not p:
            continue
        if "three types of class loaders" in p:
            target = loader
        elif p.startswith("See the following video"):
            target = None
            continue
        elif p.startswith("Below are the major points of difference"):
            target = rowset
        elif p.startswith("Below diagram shows") or p.startswith("Figure:"):
            continue
        if target is not None:
            target.append(b)
    return [
        ("What are the Bootstrap, Extension and System class loaders?", answer_markdown(loader)),
        ("What is the difference between ResultSet and RowSet?", answer_markdown(rowset)),
    ]


def classify(cat: str, question: str) -> str:
    q = question.lower()
    for sub, pat in RULES[cat]:
        if re.search(pat, q):
            return sub
    return SUBCATEGORIES[cat][0][0]


def norm(q: str) -> str:
    return re.sub(r"[^a-z0-9]", "", q.lower())

# ---------------------------------------------------------------- duplicates

STOP = set("""a an the is are was were be what whats which who how why when where do does did can could
you your we i in on of to for and or with by from as at it its this that these those there their
explain define describe tell me about between difference differences give example examples
mean meant use used using usage java some any all""".split())

SYNONYMS = {"hashtable": "hashtable", "hash": "hash", "arraylist": "arraylist", "vector": "vector",
            "framework": "", "spring": "spring", "ioc": "ioc", "di": "ioc", "injection": "ioc",
            "dependency": "ioc", "inversion": "ioc", "control": "ioc"}


def term_seq(q: str) -> list:
    seq = []
    for w in re.findall(r"[a-z0-9]+|[%<>=!&|^~+*/-]+", q.lower()):
        w = SYNONYMS.get(w, w)
        if w and w not in STOP and w not in seq:
            seq.append(w)
    return seq


def key_terms(q: str) -> frozenset:
    words = re.findall(r"[a-z0-9]+|[%<>=!&|^~+*/-]+", q.lower())
    out = set()
    for w in words:
        w = SYNONYMS.get(w, w)
        if not w or w in STOP:
            continue
        if len(w) > 4 and w.endswith("s") and not w.endswith("ss") and w not in KEEP_PLURAL:
            w = w[:-1]
        out.add(w)
    return frozenset(out)


KEEP_PLURAL = {"throws", "equals", "status"}
GENERIC = {"keyword", "concept", "basic", "main", "important", "briefly", "overview"}


def answer_terms(a: str) -> set:
    return set(re.findall(r"[a-z]{4,}", a.lower()))


def same_question(a: str, b: str) -> bool:
    if norm(a) == norm(b):
        return True
    ta, tb = key_terms(a), key_terms(b)
    if not ta or not tb:
        return False
    if ta == tb:
        # Same words in a different order can mean the opposite
        # ("final class with abstract method" vs "abstract class with final method"),
        # except for "difference between X and Y" style questions.
        if re.search(r"differ|between|\bvs\b|versus", a + b, re.I):
            return True
        return term_seq(a) == term_seq(b) or len(ta) == 1
    small, big = (ta, tb) if len(ta) <= len(tb) else (tb, ta)
    # Same question with only filler words added ("What is the use of X keyword?")
    return small < big and (big - small) <= GENERIC


def merge_answers(a: str, b: str) -> str:
    if not b.strip() or b.strip() == a.strip():
        return a
    if not a.strip():
        return b
    wa, wb = answer_terms(a), answer_terms(b)
    if wb and len(wb & wa) / len(wb) >= 0.75:       # b says nothing new
        return a
    if wa and len(wa & wb) / len(wa) >= 0.75:       # a is covered by b
        return b
    return f"{a}\n\n**Another way to put it:**\n\n{b}"


def merge_duplicates(entries):
    """entries: list of dicts {q, a, src, cat, sub}. Returns merged list + merge log."""
    merged, log = [], []
    for e in entries:
        for m in merged:
            if m["cat"] == e["cat"] and same_question(m["q"], e["q"]):
                before = m["a"]
                m["a"] = merge_answers(m["a"], e["a"])
                if len(e["q"]) > len(m["q"]) and norm(e["q"]) != norm(m["q"]) and len(e["q"]) < 140:
                    pass  # keep the first, usually cleaner, title
                if e["src"] not in m["src"]:
                    m["src"].append(e["src"])
                how = "combined" if m["a"] != before and "Another way" in m["a"] else "kept fuller answer"
                log.append(f'  "{e["q"]}"  ->  "{m["q"]}"  ({how})')
                break
        else:
            e["src"] = [e["src"]]
            merged.append(e)
    return merged, log

# ---------------------------------------------------------------- output

def write_content(buckets):
    for cat, (title, order, desc) in CATEGORIES.items():
        d = CONTENT / cat
        d.mkdir(parents=True, exist_ok=True)
        (d / "_index.md").write_text(
            f"---\ntitle: {title}\norder: {order}\ndescription: {desc}\n---\n", encoding="utf-8")
        for i, (sub, sub_title) in enumerate(SUBCATEGORIES.get(cat, []), 1):
            items = buckets.get((cat, sub), [])
            if not items:
                continue
            parts = [f"---\ntitle: {sub_title}\norder: {i}\n---\n"]
            for e in items:
                src = "; ".join(e["src"])
                parts.append(f"## {e['q']}\n\n<!-- source: {src} -->\n\n{e['a'] or '_No answer recorded yet._'}\n")
            (d / f"{sub}.md").write_text("\n".join(parts), encoding="utf-8")


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    src_dir = Path(sys.argv[1])
    entries, report = [], []
    for name, (cat, fixed) in SOURCES.items():
        path = src_dir / name
        if not path.exists():
            report.append(f"MISSING  {name}")
            continue
        md = clean(to_markdown(path))
        qas = parse_misc(md) if "Miscellaneous" in name else parse(md)
        for q, a in qas:
            if not a.strip():
                report.append(f"     skipped (no answer): {q}")
                continue
            entries.append({"q": q, "a": a, "src": Path(name).name, "cat": cat, "sub": fixed or classify(cat, q)})
        report.append(f"{len(qas):4d} parsed  {name}")
    merged, log = merge_duplicates(entries)
    buckets = {}
    for e in merged:
        buckets.setdefault((e["cat"], e["sub"]), []).append(e)
    write_content(buckets)
    print("\n".join(report))
    print(f"\n{len(entries)} parsed, {len(entries) - len(merged)} duplicates merged, {len(merged)} unique\n")
    for (cat, sub), items in sorted(buckets.items()):
        print(f"{len(items):4d}  {cat}/{sub}")
    (ROOT / "tools" / "merge-log.txt").write_text("Merged duplicate questions:\n" + "\n".join(log) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
