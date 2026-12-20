"""Scorecard post-processing shared by ai_code_review.yml and scorer_benchmark.yml.

Every function takes the scorer's raw Markdown and returns a corrected version or a
verdict. Nothing here calls a model; it is all deterministic text analysis, which is the
point -- these checks have to be trustworthy when the scorer is not.

Kept in one file because the same logic was previously copy-pasted into the benchmark
workflow and silently drifted 1,236 characters behind production.
"""
import pathlib
import re
import sys

_STATUS_CELL = re.compile(r"\|\s*(Found|Partial|Missed)\s*\|", re.IGNORECASE)
_ROW_ID = re.compile(r"^\|\s*\*{0,2}([A-Z]{1,3}\d*|UT)\*{0,2}\s*\|", re.IGNORECASE)

# Minimum fraction of a Note's content words that must appear in a single
# line of the review for that Note to count as evidence. Tuned against run
# #133, where the scorer invented three quotes by copying ISSUES.md wording
# verbatim (D6 scored 0.43, N4 0.33, D10 0.17) while every legitimate row
# scored >= 0.55.
_GROUNDING_MIN = 0.5
# Fallback for Notes that legitimately summarise several review lines at once
# (the aggregate UT row, or a Note citing two findings). A Note can clear the
# check on whole-review vocabulary alone, but only at a much higher bar.
_GROUNDING_VOCAB_MIN = 0.8
_QUOTED = re.compile(r'"([^"]{4,})"')
_STOPWORDS = frozenset(
    "the a an is are was were be been in on of to and or for with without not "
    "no this that it its as at by from than then so if but review mentions "
    "does doesn specifically name named issue context".split()
)

def _content_words(text: str) -> set:
    text = re.sub(r"[^a-z0-9_]+", " ", text.lower())
    return {w for w in text.split() if len(w) > 2 and w not in _STOPWORDS}

def _evidence_text(note: str) -> str:
    """Isolate the quoted evidence inside a Note.

    Scorers commonly write: "file" line N: "quoted finding" - explanation of
    what it does or does not cover. That trailing explanation is drawn from
    the reference issue, not the review, so matching the whole Note punishes
    correctly-evidenced rows. Match the quoted spans when there are any.
    """
    quoted = " ".join(_QUOTED.findall(note))
    return quoted if len(_content_words(quoted)) >= 3 else note

def drop_duplicate_ids(md: str) -> str:
    """Keep the first row per issue ID; models sometimes emit an ID twice
    with contradictory statuses, which inflates the denominator."""
    seen, out, dropped = {}, [], []
    for line in md.splitlines():
        m_id = _ROW_ID.match(line.strip())
        m = _STATUS_CELL.search(line)
        if m_id and m:
            rid = m_id.group(1).upper()
            status = m.group(1).capitalize()
            if rid in seen:
                dropped.append((rid, seen[rid], status))
                continue
            seen[rid] = status
        out.append(line)
    for rid, kept, dup in dropped:
        print(
            f"WARN: duplicate scorecard row for {rid} "
            f"(kept '{kept}', dropped '{dup}').",
            file=sys.stderr,
        )
    return "\n".join(out)

def reference_ids(issues_text: str) -> set:
    """The IDs ISSUES.md actually defines, plus the synthetic UT row.

    UT has no table row of its own -- Missing Unit Tests is a prose section with
    a bullet list -- so it is added explicitly rather than parsed.
    """
    ids = set()
    for line in issues_text.splitlines():
        m = _ROW_ID.match(line.strip())
        if m:
            ids.add(m.group(1).upper())
    ids.add("UT")
    return ids


def drop_unknown_ids(md: str, issues_text: str):
    """Drop rows whose ID is not defined in ISSUES.md.

    Distinct from drop_duplicate_ids, which keys on a REPEATED id. A scorer that
    invents a new id gets past that check, and every such row is scored twice
    over: once under its real id and once under the invention. It also corrupts
    the denominator, which is counted from the emitted rows.
    """
    known = reference_ids(issues_text)
    out, dropped = [], []
    for line in md.splitlines():
        m_id = _ROW_ID.match(line.strip())
        if m_id and _STATUS_CELL.search(line):
            rid = m_id.group(1).upper()
            if rid not in known:
                dropped.append(rid)
                continue
        out.append(line)
    for rid in dropped:
        print(
            f"WARN: dropped scorecard row '{rid}' -- no such issue in ISSUES.md.",
            file=sys.stderr,
        )
    return "\n".join(out), dropped


def enforce_note_grounding(md: str, review_text: str, mode: str):
    """Downgrade Found/Partial rows whose Notes are not supported by the review.

    The scorer is asked to quote the review, but it can instead paraphrase the
    reference issue back at us -- producing confident evidence for text the
    review never contained. Comparing each Note against the review the scorer
    actually received catches that mechanically.
    """
    if mode == "off":
        return md, []
    spans = [_content_words(l) for l in review_text.splitlines() if l.strip()]
    spans = [s for s in spans if s]
    if not spans:
        print("WARN: review has no comparable text; skipping grounding check.",
              file=sys.stderr)
        return md, []
    review_vocab = set().union(*spans)

    out, downgraded = [], []
    for line in md.splitlines():
        m_id = _ROW_ID.match(line.strip())
        m = _STATUS_CELL.search(line)
        if not m_id or not m:
            out.append(line)
            continue
        status = m.group(1).capitalize()
        if status == "Missed":
            out.append(line)
            continue
        note_words = _content_words(_evidence_text(line[m.end():].lstrip("|")))
        if len(note_words) < 3:
            out.append(line)
            continue
        best = max(len(note_words & s) / len(note_words) for s in spans)
        vocab = len(note_words & review_vocab) / len(note_words)
        if best >= _GROUNDING_MIN or vocab >= _GROUNDING_VOCAB_MIN:
            out.append(line)
            continue
        rid = m_id.group(1).upper()
        downgraded.append((rid, status, round(best, 2)))
        if mode == "enforce":
            line = (line[: m.start()]
                    + "| Missed | _(ungrounded: no matching sentence in review)_ |")
        out.append(line)

    if downgraded:
        verb = "Downgraded" if mode == "enforce" else "Would downgrade"
        print(
            f"WARN: {verb} {len(downgraded)} scorecard row(s) whose Notes are not "
            f"supported by review.md: "
            + ", ".join(f"{r}({s}, overlap {b})" for r, s, b in downgraded),
            file=sys.stderr,
        )
    return "\n".join(out), downgraded

# ------------------------------------------------------------------------
# Self-declared absence.
#
# A Note that says the review never mentions the issue, on a row that still
# awards credit. Distinct from the ordinary Partial hedge ("addresses X but not
# Y"), which is what Partial legitimately means -- these assert that NOTHING was
# found. Across the archive the pattern hits 46 Missed rows (correct usage), 6
# Partial rows and zero Found rows, so it discriminates rather than firing
# everywhere.
#
# Downgraded rather than merely flagged: unlike a missing watchlist target, this
# is the scorer's own statement that there is no evidence, which is the same
# standing as an ungrounded Note.
# ------------------------------------------------------------------------
_SELF_DECLARED_ABSENT = re.compile(
    r"no (?:specific|explicit)? ?mention"
    r"|no matching sentence"
    r"|not mentioned (?:at all )?in the review"
    r"|(?:the )?review does not (?:mention|address|discuss|cover)"
    r"|does not appear in the review",
    re.IGNORECASE,
)


_CODE_SPAN = re.compile(r"`([^`]+)`")
_ALIGN_MIN = 0.5
# Share of the SHORTER description's words that must appear in the longer one
# for the pair to count as an abridgement rather than a different issue.
_ALIGN_CONTAIN = 0.8


def _row_cells(line: str):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def _descriptions(text: str, idx: int):
    """Map ID -> Description cell. idx is -1 for ISSUES.md (4 columns: id, file,
    line, description) and 1 for a scorecard (id, description, status, notes)."""
    out = {}
    for line in text.splitlines():
        c = _row_cells(line)
        if len(c) > abs(idx) and re.fullmatch(r"\*{0,2}([A-Z]{1,3}\d*|UT)\*{0,2}", c[0]):
            out.setdefault(c[0].strip("*").upper(), c[idx])
    return out


# File extensions and type names carry no information about WHICH issue a row is
# about. Without this, reference CF8 (`Newtonsoft.Json`) and a misaligned row
# holding CF9 (`appsettings.Production.json`) share the token "json" and the
# misalignment is missed.
_IDENT_STOP = frozenset({
    "json", "xml", "config", "csproj", "cshtml", "http", "https", "true",
    "false", "null", "string", "value", "class", "method", "public", "private",
    "static", "void", "async", "task", "list", "type", "name", "file", "line",
})


# CamelCase / PascalCase, or a dotted name. Recognisable as an identifier
# wherever it appears, so a scorer that writes GetOpenConnection() without
# backticks is not treated as having named nothing.
_BARE_IDENT = re.compile(r"\b(?:[A-Za-z]+(?:[A-Z][a-z0-9]+)+|[a-z]+\.[a-z]{2,6})\b")


def _identifiers(text: str) -> set:
    """Identifiers naming the subject of the issue.

    Read from code spans AND from plain prose. Restricting to backticks made the
    guard a test of markdown style rather than of content: Qwen3.8-27B summarises
    descriptions and writes symbols bare, which flagged 20 correct rows as
    misaligned against a reference that backticks the same symbols.

    Generic tokens are still dropped -- they are shared by issues that have
    nothing to do with each other.
    """
    out = set()
    spans = " ".join(_CODE_SPAN.findall(text))
    for tok in re.findall(r"[A-Za-z_][A-Za-z0-9_]{3,}", spans):
        low = tok.lower()
        if low not in _IDENT_STOP:
            out.add(low)
    for tok in _BARE_IDENT.findall(text):
        low = tok.lower()
        if low not in _IDENT_STOP and len(low) >= 5:
            out.add(low)
    return out


# Citation forms seen across the fleet:
#   | SampleBankingApp/Services/UserService.cs | 32 | ...     (table, path-prefixed)
#   | Services/AuthService.cs | ~72 | ...                     (table, repo-relative)
#   AuthService.cs:81-92 -- "..."                             (inline, colon)
#   | StringHelper.cs | 13, 22, 45 | ...                      (comma list)
#   | SampleBankingApp.csproj | 7-10 | ...                    (range, hyphen or en dash)
_CITE_TABLE = re.compile(
    r"\|\s*`?([\w./\\-]+\.(?:cs|csproj|json))`?\s*\|\s*~?([\d][\d,\s~\u2013\u2014-]*)\|")
_CITE_COLON = re.compile(r"`?([\w./\\-]+\.(?:cs|csproj|json))`?:(\d+)")
_CITE_NUMS = re.compile(r"\d+")


def _source_line_counts(root: str) -> dict:
    """Map basename -> line count for every source file under root."""
    counts = {}
    for path in pathlib.Path(root).rglob("*"):
        if path.is_file() and path.suffix.lower() in (".cs", ".csproj", ".json"):
            try:
                with open(path, "r", encoding="utf-8", errors="replace") as fh:
                    counts[path.name.lower()] = sum(1 for _ in fh)
            except OSError:
                continue
    return counts


def check_line_citations(review_text: str, source_root: str = "SampleBankingApp"):
    """Count review citations pointing past the end of the file they name.

    Returns (total, beyond_eof, per_file) where per_file maps a basename to
    (cited, beyond_eof, file_length), worst first. Files the review names that do
    not exist in the tree are ignored rather than counted as errors -- a model
    may reasonably discuss a file it thinks SHOULD exist, and the missing
    appsettings.Production.json issue depends on exactly that.
    """
    counts = _source_line_counts(source_root)
    if not counts:
        return 0, 0, []

    seen = {}
    def record(name, nums):
        base = name.replace("\\", "/").rsplit("/", 1)[-1].lower()
        if base not in counts:
            return
        cited, bad = seen.get(base, (0, 0))
        for n in nums:
            cited += 1
            if n > counts[base]:
                bad += 1
        seen[base] = (cited, bad)

    for m in _CITE_TABLE.finditer(review_text):
        record(m.group(1), [int(x) for x in _CITE_NUMS.findall(m.group(2))])
    for m in _CITE_COLON.finditer(review_text):
        record(m.group(1), [int(m.group(2))])

    per_file = sorted(
        ((b, c, bad, counts[b]) for b, (c, bad) in seen.items()),
        key=lambda r: -r[2])
    total = sum(r[1] for r in per_file)
    beyond = sum(r[2] for r in per_file)
    if beyond:
        worst = ", ".join(f"{b} cites {bad} line(s) past EOF (file is {ln})"
                          for b, _c, bad, ln in per_file if bad)
        print(f"WARN: review cites {beyond} of {total} source locations that do not "
              f"exist: {worst}", file=sys.stderr)
    return total, beyond, per_file


def check_row_alignment(md: str, issues_text: str):
    """Find rows whose Description does not match the reference issue for that ID.

    A scorer that omits one row and renumbers the rest produces a sheet where
    every ID after the gap is scored against the wrong issue. That is corruption
    rather than a bad judgement: the ratings, the Notes and the spot-check
    verdicts for those IDs all describe something else.

    Two conditions, because scorers legitimately reword: the Description must
    both share little vocabulary with the reference AND name none of the same
    code identifiers.
    """
    ref = _descriptions(issues_text, -1)
    got = _descriptions(md.split("## Evidence Spot-Check")[0], 1)
    misaligned, missing = [], []
    for rid, ref_desc in ref.items():
        if rid not in got:
            missing.append(rid)
            continue
        a, b = _content_words(ref_desc), _content_words(got[rid])
        sim = len(a & b) / max(len(a | b), 1)
        if sim >= _ALIGN_MIN:
            continue
        if _identifiers(ref_desc) & _identifiers(got[rid]):
            continue  # reworded, same subject
        # Abridgement: the shorter description's words are nearly all present in
        # the longer one. Jaccard punishes the length difference and would call
        # "Broken password hashing - MD5 with no salt" a different issue from the
        # fuller reference sentence it was cut from. A row that is genuinely about
        # something else fails this too, in both directions.
        if a and b and len(a & b) / min(len(a), len(b)) >= _ALIGN_CONTAIN:
            continue
        misaligned.append((rid, round(sim, 2)))

    if misaligned or missing:
        print(
            "ERROR: scorecard rows do not line up with ISSUES.md. "
            + (f"Misaligned (scored against another issue): "
               f"{', '.join(f'{r}({s})' for r, s in misaligned)}. " if misaligned else "")
            + (f"Absent from the scorecard: {', '.join(missing)}. " if missing else "")
            + "Ratings for these IDs describe a different issue and cannot be trusted.",
            file=sys.stderr,
        )
    return misaligned, missing


def downgrade_self_declared_absent(md: str):
    """Rate as Missed any Found/Partial row whose Note declares no evidence."""
    out, downgraded = [], []
    for line in md.splitlines():
        m_id = _ROW_ID.match(line.strip())
        m = _STATUS_CELL.search(line)
        if not m_id or not m:
            out.append(line)
            continue
        status = m.group(1).capitalize()
        note = line[m.end():].lstrip("|").strip().rstrip("|").strip()
        # "ungrounded" rows are already Missed from the grounding pass, and their
        # standard wording contains "no matching sentence" -- skip, do not double-count.
        if status == "Missed" or "ungrounded" in note.lower():
            out.append(line)
            continue
        if not _SELF_DECLARED_ABSENT.search(note):
            out.append(line)
            continue
        downgraded.append((m_id.group(1).upper(), status))
        out.append(line[: m.start()] + "| Missed | " + note
                   + " _(downgraded: Note states the review does not cover this)_ |")

    if downgraded:
        print(
            f"WARN: downgraded {len(downgraded)} row(s) whose own Note says the review "
            "never mentions the issue: "
            + ", ".join(f"{r}({s})" for r, s in downgraded),
            file=sys.stderr,
        )
    return "\n".join(out), downgraded


def count_table_statuses(md: str) -> tuple[int, int, int]:
    """Count Found / Partial / Missed from scorecard tables.

    Rows must be | ID | Description | Status | Notes | but models sometimes insert an
    extra column (e.g. file path) or put pipes inside Notes. Naive split("|") then mis-
    classifies Status. We detect the Status column by the first | Found|Partial|Missed |
    marker, which precedes the Notes cell (even when Notes contains additional pipes).
    """
    found = partial = missed = 0
    for raw in md.splitlines():
        line = raw.strip()
        if not line.startswith("|"):
            continue
        parts = [p.strip() for p in line.split("|")]
        if len(parts) < 3:
            continue
        id_cell = parts[1] if len(parts) > 1 else ""
        if id_cell.lower() == "id" or not id_cell:
            continue
        # Markdown separator row (first cell is ---)
        if re.match(r"^-{3,}$", id_cell):
            continue
        m = _STATUS_CELL.search(line)
        if not m:
            continue
        s = m.group(1).lower()
        if s == "found":
            found += 1
        elif s == "partial":
            partial += 1
        elif s == "missed":
            missed += 1
    return found, partial, missed

def warn_repeated_notes(md: str) -> None:
    """Emit WARN when the scorer pasted identical Notes for many distinct issue IDs."""
    from collections import defaultdict

    note_to_ids = defaultdict(list)
    for raw in md.splitlines():
        line = raw.strip()
        if not line.startswith("|"):
            continue
        m_id = _ROW_ID.match(line)
        if not m_id:
            continue
        issue_id = m_id.group(1).upper()
        if issue_id == "ID":
            continue
        if re.match(r"^-{3,}$", issue_id):
            continue
        m = _STATUS_CELL.search(line)
        if not m:
            continue
        status = m.group(1).lower()
        if status not in ("found", "partial"):
            continue
        notes = line[m.end() :].lstrip("|").strip()
        if len(notes) < 20:
            continue
        norm = re.sub(r"\s+", " ", notes).strip().lower()
        note_to_ids[norm].append(issue_id)

    for norm, ids in note_to_ids.items():
        if len(ids) >= 3:
            uniq = sorted(set(ids), key=lambda x: (len(x), x))
            preview = norm[:140] + ("…" if len(norm) > 140 else "")
            print(
                "WARN: Scorecard reused the same Notes text for "
                f"{len(uniq)} issues ({', '.join(uniq)}). "
                "Scorer model ignored per-issue Notes rules; compare review.md. "
                f"Example: {preview!r}",
                file=sys.stderr,
            )

def reconcile_summary_line(md: str) -> str:
    fnd, prt, mis = count_table_statuses(md)
    total = fnd + prt + mis
    if total == 0:
        print("WARN: Could not parse any table Status cells; leaving model summary unchanged.")
        return md
    new_line = f"Total: {fnd} Found / {prt} Partial / {mis} Missed out of {total} issues."
    pattern = re.compile(
        r"^Total:\s*\d+\s*Found\s*/\s*\d+\s*Partial\s*/\s*\d+\s*Missed\s*out\s*of\s*\d+\s*issues\.?\s*$",
        re.MULTILINE | re.IGNORECASE,
    )
    # Every Total line, not just the first. Scorers sometimes append their own
    # "## Summary" section further down; on the Qwen3.5-9B run the header read
    # 18 Found while that trailing section still claimed 49, because the counts
    # there predate the grounding downgrades. Two totals in one artefact is
    # worse than none -- a reader may quote either.
    md2, n = pattern.subn(new_line, md)
    if n:
        note = f" ({n} occurrences)" if n > 1 else ""
        print(f"Scorecard summary reconciled from tables{note}: {new_line}")
        return md2
    # No matching summary line — insert machine-derived counts after the first line.
    insert = "\n" + new_line + "\n"
    first_nl = md.find("\n")
    if first_nl != -1:
        return md[: first_nl + 1] + insert + md[first_nl + 1 :]
    return insert + md


# ------------------------------------------------------------------------
# Evidence spot-check.
#
# Hand-picked rows whose target is an unambiguous string. If that string does
# not appear ANYWHERE in the review, the review cannot have found the issue --
# absence is decisive, and no threshold or similarity metric is involved. The
# converse does NOT hold: a review can name GenerateJwtToken while saying
# nothing about splitting it, so a present target is not proof of a correct
# Found. Only the Found-but-absent direction is treated as an error.
#
# Curated by hand precisely because the automatic versions of this check were
# tried and failed: identifier matching against Descriptions ran at ~31%
# precision, and restricting to source-defined method names caught nothing.
# ------------------------------------------------------------------------
WATCHLIST = {
    # --- original entries -------------------------------------------------
    "C5":  ["SearchUsers"],
    "C7":  ["RecordTransaction"],
    "R3":  ["GenerateJwtToken"],
    "E7":  ["rate limit", "rate-limit", "ratelimit", "lockout",
            "brute force", "brute-force", "throttl"],
    "N3":  ["SmtpPort"],
    "D1":  ["HashPasswordSha1"],
    "D3":  ["TableExists"],
    "D4":  ["ExecuteQueryWithParams"],
    "D5":  ["BuildHtmlTemplate"],
    "D6":  ["SendWelcomeEmailHtml"],
    "D7":  ["FormatCurrency"],
    "D8":  ["IsWithinDailyLimit"],
    "D9":  ["ObfuscateAccount"],
    "D10": ["ToTitleCase"],
    "D11": ["JoinWithSeparatorFixed"],
    "CF9": ["appsettings.Production", "Production.json"],
    # UT is the only reference issue whose evidence is prose rather than a
    # table row, and it sits in the last section of the review -- the two
    # things that make a scorer most likely to lose it. Both targets name a
    # file that does not exist, so a mention can only be the review noting
    # its absence.
    # Widened after a temperature-0 Muse-Glimmer run was flagged: its review
    # carries a full "Missing Unit Tests" section covering Login,
    # GenerateJwtToken, Transfer, Deposit and GetUsersPage -- the very areas
    # the reference issue lists -- while never using the words "Tests.csproj"
    # or "test project". Absence of those strings was not proof of anything.
    "UT":  ["Tests.csproj", "test project", "unit test", "lacks tests",
            "no test"],

    # --- added after the Muse-Glimmer-30B run -----------------------------
    # That sheet reported 70/70 with four mis-credits caught. Four more were
    # invisible because the rows had no entry here: R3, N4, N7 and M1 each
    # carried a Note quoting a real finding about a DIFFERENT issue. R3 was
    # already listed and still slipped, because its target genuinely appears
    # in the review -- attached to the token-lifetime finding. That is the
    # limit of a string test and the reason these are additions rather than
    # a redesign.
    #
    # Every target below is an exact source identifier or literal constant,
    # held to the same bar as the originals: a review that engages with the
    # issue at all essentially must name it. Loose paraphrase targets were
    # considered and rejected -- N7 ("request == null") has no such string,
    # since reviews phrase it a dozen ways, and a target a correct review
    # might not use manufactures false mis-credits. N7 is therefore still
    # absent by choice, not oversight.
    # Widened: most reviews name the CONSTANT or call it a backdoor and never
    # quote the literal password, so "SuperAdmin2024" alone flagged 7 of 19
    # archived runs that had all found it.
    "C2":  ["SuperAdmin2024", "AdminBypassPassword", "bypass password",
            "backdoor"],
    "C3":  ["MD5"],
    "C9":  ["ValidateLifetime"],
    "L3":  ["GetUsersPage"],
    "L4":  ["0.05", "5%"],
    "E1":  ["SearchUsers"],
    "E5":  ["ex.Message", "exception message"],
    "RL4": ["SmtpClient"],
    "RL5": ["MailMessage"],
    "N2":  ["Rows[0]", "Rows.Count"],
    "N4":  ["ToUpper"],
    # Shown in the table only; presence is decided by _m1_present below.
    "M1":  ["TransactionFeeRate", "MaxTransactionsPerDay", "0.015", "fee rate"],
    "M2":  ["1000000", "1_000_000"],
    "D2":  ["ValidateToken"],
    "A1":  ["_auditLog"],
    "A2":  ["Regex"],
    "A5":  ["IsBlank"],
    "CF3": ["ValidateLifetime"],
    # Widened: "HTTPS redirection is commented out" is the usual phrasing and
    # contains a space, so it never matched the method name.
    "CF4": ["UseHttpsRedirection", "HttpsRedirection", "https redirect"],
    "CF5": ["UseDeveloperExceptionPage", "DeveloperExceptionPage",
            "developer exception"],
    # Widened: "CORS policy allows any origin" is the usual phrasing.
    "CF6": ["AllowAnyOrigin", "any origin"],
    "CF7": ["DebugType", "DebugSymbols"],
    "CF8": ["Newtonsoft"],
}

# C# member definitions: modifiers, optional generics, return type, then name(.
_CS_DEF = re.compile(
    r"^\s*(?:public|private|protected|internal|static|virtual|override|async|sealed|"
    r"partial|\s)*[\w<>,\[\]\?]+\s+([A-Za-z_]\w*)\s*\(")


def _symbol_bodies(source_root: str) -> dict:
    """Map lowercase symbol name -> list of (basename, first_line, last_line).

    The body extent is approximated as running to the line before the next
    definition in the same file. That is crude for nested types but sufficient
    here: it lets a citation of an interior line (the unreachable statement
    inside ValidateToken) resolve to the symbol that encloses it.
    """
    out = {}
    for path in pathlib.Path(source_root).rglob("*.cs"):
        try:
            lines = open(path, "r", encoding="utf-8", errors="replace").read().splitlines()
        except OSError:
            continue
        defs = []
        for i, line in enumerate(lines, 1):
            m = _CS_DEF.match(line)
            if m and m.group(1).lower() not in ("if", "for", "foreach", "while",
                                                "switch", "catch", "using", "lock",
                                                "return", "new"):
                defs.append((m.group(1), i))
        for idx, (name, start) in enumerate(defs):
            end = defs[idx + 1][1] - 1 if idx + 1 < len(defs) else len(lines)
            # Attributes, doc comments and blank lines directly above the next
            # definition belong to it, not to this one. Without this, a citation
            # of ExecuteQueryWithParams' [Obsolete] line resolved to TableExists.
            while end > start and (not lines[end - 1].strip()
                                   or lines[end - 1].lstrip().startswith(("[", "//"))):
                end -= 1
            out.setdefault(name.lower(), []).append((path.name.lower(), start, end))
    return out


def _review_citations(review_text: str) -> set:
    """(basename, line) pairs the review points at."""
    cites = set()
    for m in _CITE_TABLE.finditer(review_text):
        base = m.group(1).replace("\\", "/").rsplit("/", 1)[-1].lower()
        for n in _CITE_NUMS.findall(m.group(2)):
            cites.add((base, int(n)))
    for m in _CITE_COLON.finditer(review_text):
        base = m.group(1).replace("\\", "/").rsplit("/", 1)[-1].lower()
        cites.add((base, int(m.group(2))))
    return cites


def _literal_lines(target: str, source_root: str) -> set:
    """(basename, line) pairs where this exact text occurs in the source."""
    hits, needle = set(), target.strip("`").lower()
    if len(needle) < 4:
        return hits
    for path in pathlib.Path(source_root).rglob("*"):
        if not path.is_file() or path.suffix.lower() not in (".cs", ".csproj", ".json"):
            continue
        try:
            with open(path, "r", encoding="utf-8", errors="replace") as fh:
                for i, line in enumerate(fh, 1):
                    if needle in line.lower():
                        hits.add((path.name.lower(), i))
        except OSError:
            continue
    return hits


def _located(target: str, cites: set, symbols: dict, source_root: str) -> bool:
    """True if the review points at where this target lives in the source.

    Two ways to resolve. A symbol resolves to its whole body, so a citation of an
    interior line counts -- that is what lets the unreachable statement at
    AuthService.cs:105 evidence ValidateToken, defined at 98. A literal resolves
    to the exact lines it appears on, with no span, since widening it would
    credit citations that merely land near the right place.
    """
    key = target.strip("`").lower()
    for base, start, end in symbols.get(key, ()):
        for cbase, cline in cites:
            if cbase == base and start <= cline <= end:
                return True
    return bool(_literal_lines(target, source_root) & cites)


# M1 is "the fee rate and the daily limit are source constants that belong in
# configuration". A name match is not enough for this one: both constants are
# routinely named for other reasons -- "IsWithinDailyLimit is never called, so
# MaxTransactionsPerDay is never enforced" is D8, and "fee rounding at 0.015m is
# untested" is a test suggestion. The plain target match passed a wrong Found on
# two sheets (Muse-Glimmer-1.5-30B, glm-5.4), and the location fallback would
# have passed them too, since both constants are also *used* on lines 39 and 84.
#
# So the subject and the complaint must sit on the same line of the review: one
# of the two constants (by name, by value, in words, or by citing the line that
# declares it) together with wording that it is hardcoded or belongs in config.
_M1_SUBJECT = re.compile(
    r"transactionfeerate|maxtransactionsperday|0\.015|fee[ -]rate|"
    r"transactions?[ -]per[ -]day|daily[ -]transactions?|"
    r"transactionservice\.cs`?\s*(?:\|\s*|:)(?:1[12]|11\s*[-–]\s*12)\b",
    re.IGNORECASE)
_M1_COMPLAINT = re.compile(
    r"hard-?cod|magic|configurable|appsettings|"
    r"\b(?:to|in|into|from|via|through)\s+(?:a\s+|the\s+)?(?:config|settings|options)",
    re.IGNORECASE)


def _m1_present(review_text: str) -> bool:
    return any(_M1_SUBJECT.search(line) and _M1_COMPLAINT.search(line)
               for line in review_text.splitlines())


# Rows whose presence needs more than "the target string appears somewhere".
_CUSTOM_PRESENT = {"M1": _m1_present}


# ------------------------------------------------------------------------
# Line-level rules.
#
# An audit of all 39 remaining rows against 26 archived reviews found the M1
# fault on nine more: the target is a method or expression that reviews name
# for OTHER reasons, so "appears somewhere" credited a different finding.
# GenerateJwtToken turns up in null-check, token-expiry and missing-test rows
# (R3, 8 sheets); IsWithinDailyLimit and SendWelcomeEmailHtml in test and
# disposal rows (D8, D6); Rows[0] in other files (N2).
#
# For these rows one line of the review must carry both the subject -- the
# target by name, or a citation of where it lives -- and wording for THIS
# defect. Test suggestions are skipped: "GetUsersPage lacks tests for the
# off-by-one" proposes a test, it does not report the bug.
# ------------------------------------------------------------------------
_DEAD_WORDING = (
    r"never (?:called|used|invoked|referenced|registered|integrated)|"
    r"not (?:called|used|invoked|referenced)|unused|\bdead\b|uncalled|unreferenced|"
    r"no (?:callers?|call sites?|references?|usages?|invocations?)|orphan|"
    r"zero (?:callers|references)|without (?:any )?callers?|"
    r"appears only at its own definition")
_LINE_RULES = {
    "R3": r"responsibilit|does too much|too many (?:things|concerns|jobs)|\bsplit|decompos|"
          r"break (?:it |this )?(?:up|into)|extract\w* [^|]*(?:method|helper|function)|"
          r"helper (?:method|function)|(?:method|function)[^|]*(?:too|overly) long|"
          r"long method|\bsrp\b|single[- ]responsib",
    "C7": r"sql|inject|interpolat|concaten|parameteri[sz]",
    "L3": r"off[- ]?by[- ]?one|\bskip|offset|page ?- ?1|first page|page 1\b|"
          r"page ?\* ?pagesize|zero-?based|1-?based|one-?based",
    "D2": r"unreachable|dead code|after (?:the |an )?(?:unconditional )?`?return|"
          r"never (?:execut|reach|run)|cannot be reached|not reachable|unconditional|"
          r"without (?:actually )?validating",
    "D3": _DEAD_WORDING,
    "D6": _DEAD_WORDING,
    "D8": _DEAD_WORDING + r"|(?:never|not) enforced|unenforced",
    "A5": r"isnullorwhitespace|reimplement|re-implement|duplicat|\bbcl\b|built-?in|reinvent|"
          r"redundant|framework|standard library|already (?:exists|provided)",
    # N2 is the unchecked Rows[0] in Transfer. Rows[0] is unchecked in four other
    # places, so the line must also place it in Transfer.
    "N2": r"transfer|fromuser|touser|sender|recipient|receiver|"
          r"transactionservice\.cs`?\s*(?:\|\s*|:)\s*3[4-9]\b",
}
_LINE_RULES = {k: re.compile(v, re.IGNORECASE) for k, v in _LINE_RULES.items()}
_TEST_SUGGESTION = re.compile(r"\b(?:unit )?tests?\b|untested|coverage", re.IGNORECASE)
# N2's target is punctuation a prose review may spell out.
_EXTRA_SUBJECT = {"N2": re.compile(r"rows index 0|rows count", re.IGNORECASE)}


def _line_rule_present(rid, review_text, symbols, source_root):
    """True if one non-test line carries both the row's subject and its defect."""
    rule, targets = _LINE_RULES[rid], WATCHLIST[rid]
    extra = _EXTRA_SUBJECT.get(rid)
    for line in review_text.splitlines():
        if not rule.search(line):
            continue
        # Judge "is this a test suggestion" on the finding, not on the fix: a
        # dead-code row may recommend "remove or add unit tests" and is still
        # a dead-code finding. In a table row the last cell is the fix.
        cells = [c for c in line.strip().strip("|").split("|")]
        finding = "|".join(cells[:-1]) if len(cells) >= 3 else line
        if _TEST_SUGGESTION.search(finding):
            continue
        low = line.lower()
        if any(t.lower() in low for t in targets) or (extra and extra.search(line)):
            return True
        cites = _review_citations(line) if symbols else set()
        if cites and any(_located(t, cites, symbols, source_root) for t in targets):
            return True
    return False


# Some models write identifiers as plain words: "appsettings Production json",
# "ex Message". The Muse-Glimmer-1.5-30B review contains no backtick and no
# dotted name at all, so `appsettings.Production` never matched a review that
# reports the missing file outright. Targets are therefore also compared with
# punctuation reduced to spaces. Short or purely numeric targets ("5%", "0.05",
# "MD5", "Rows[0]") are excluded: stripped of punctuation they match anything.
_LOOSE_MIN = 8


def _loose(text: str) -> str:
    return " " + re.sub(r"[^a-z0-9]+", " ", text.lower()).strip() + " "


def _loose_match(target: str, loose_review: str) -> bool:
    key = _loose(target)
    return (len(key.strip()) >= _LOOSE_MIN and re.search(r"[a-z]", key) is not None
            and key in loose_review)


def spot_check(md, review_text, source_root="SampleBankingApp"):
    status_by_id = {}
    for line in md.splitlines():
        m_id = _ROW_ID.match(line.strip())
        m = _STATUS_CELL.search(line)
        if m_id and m:
            status_by_id.setdefault(m_id.group(1).upper(), m.group(1).capitalize())
    low = review_text.lower()
    loose_review = _loose(review_text)
    # A review may name the symbol OR point at the line it lives on. Both are
    # evidence; testing only the first penalises location-anchored reviews.
    try:
        symbols = _symbol_bodies(source_root)
        cites = _review_citations(review_text) if symbols else set()
    except OSError:
        symbols, cites = {}, set()

    rows, miscredits, undercredits, unsupported = [], [], [], []
    for rid, targets in WATCHLIST.items():
        status = status_by_id.get(rid)
        if status is None:
            continue
        if rid in _CUSTOM_PRESENT:
            present = _CUSTOM_PRESENT[rid](review_text)
        elif rid in _LINE_RULES:
            present = _line_rule_present(rid, review_text, symbols, source_root)
        else:
            present = (any(t.lower() in low for t in targets)
                       or any(_loose_match(t, loose_review) for t in targets))
            if not present and cites:
                present = any(_located(t, cites, symbols, source_root) for t in targets)
        verdict = "-"
        if status == "Found" and not present:
            verdict = "**MIS-CREDIT**"
            miscredits.append(rid)
        elif status == "Partial" and not present:
            # A Partial on an issue the review never mentions is not partial
            # coverage -- it is a Missed with a consolation prize. Tracked
            # separately from mis-credits because Partial does not feed
            # Adjusted Found, so there is nothing to deduct; the harm is to any
            # Found + 0.5*Partial ranking, and to the Missed count, which reads
            # as zero when the real figure is not.
            verdict = "**UNSUPPORTED**"
            unsupported.append(rid)
        elif status in ("Partial", "Missed") and present:
            verdict = "under-credited?"
            undercredits.append(rid)
        # Missed-and-absent is the one combination that needs no flag: the
        # scorer and the evidence agree.
        rows.append((rid, status, targets[0], "yes" if present else "**no**", verdict))
    return rows, miscredits, undercredits, unsupported

# ------------------------------------------------------------------------
# Self-hedged ratings.
#
# The scorer sometimes writes the counter-argument into its own Note and then
# records Found anyway -- "implicitly covering the null request case", "does not
# specifically name the fee rate". That phrasing describes a Partial. It is a
# far better signal than the Partial count: on the Qwen3.8-27B run it caught 3
# of the 4 over-credits with zero false positives across 70 rows, whereas the
# zero-Partial heuristic fired on a review that was genuinely near-perfect.
#
# Reported, never auto-applied: a hedged Note can still sit on a correct Found
# when the conceded detail is incidental to the reference issue.
# ------------------------------------------------------------------------
_HEDGE = re.compile(
    r"implicitly"
    r"|does not (?:specifically|explicitly)?\s*(?:name|mention|cover|address)"
    r"|but does not|though it does not|without naming|only partially"
    r"|not specifically name"
    # N4 was rated Found with the Note "there's no specific mention of
    # username.ToUpper()". The clauses above only caught the verb form
    # ("does not specifically mention"), not the noun form.
    r"|no (?:specific|explicit) ?mention|no mention of",
    re.IGNORECASE,
)

def hedge_check(md):
    out = []
    for line in md.splitlines():
        m_id = _ROW_ID.match(line.strip())
        m = _STATUS_CELL.search(line)
        if not m_id or not m or m.group(1).lower() != "found":
            continue
        note = line[m.end():].lstrip("|").strip().rstrip("|").strip()
        if len(note) < 25:
            continue
        hit = _HEDGE.search(note)
        if hit:
            out.append((m_id.group(1).upper(), hit.group(0), note))
    return out
