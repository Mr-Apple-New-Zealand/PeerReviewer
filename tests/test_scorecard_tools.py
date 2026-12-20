"""Unit tests for scorecard_tools.py.

Run from the repository root:

    python -m pytest tests/test_scorecard_tools.py

The spot-check cases are taken from real reviews in ai_code_review_results/. Each
"False" case is a line that an earlier version of the check wrongly accepted as
evidence, so these double as regression tests for the 2026-12-20 corrections.
Tests that resolve a citation to a symbol use the real SampleBankingApp/ tree.
"""
import pathlib
import sys

import pytest

REPO = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

import scorecard_tools as st  # noqa: E402

SOURCE = str(REPO / "SampleBankingApp")


@pytest.fixture(scope="module")
def symbols():
    return st._symbol_bodies(SOURCE)


def row(rid, status, note="note", desc="description"):
    return f"| {rid} | {desc} | {status} | {note} |"


# --------------------------------------------------------------------------
# Row hygiene: duplicates, unknown IDs, counts, summary line
# --------------------------------------------------------------------------

def test_drop_duplicate_ids_keeps_first_row():
    md = "\n".join([row("C1", "Found"), row("C2", "Missed"), row("C1", "Missed"), "text"])
    out = st.drop_duplicate_ids(md)
    assert out.splitlines() == [row("C1", "Found"), row("C2", "Missed"), "text"]


def test_reference_ids_reads_table_ids_and_adds_ut():
    issues = "| # | File | Lines | Description |\n|---|---|---|---|\n| C1 | a | 1 | x |\n| RL2 | b | 2 | y |"
    assert st.reference_ids(issues) == {"C1", "RL2", "UT"}


def test_drop_unknown_ids_removes_invented_rows():
    issues = "| C1 | a | 1 | x |"
    md = "\n".join([row("C1", "Found"), row("Z9", "Found"), row("UT", "Partial")])
    out, dropped = st.drop_unknown_ids(md, issues)
    assert dropped == ["Z9"]
    assert out.splitlines() == [row("C1", "Found"), row("UT", "Partial")]


def test_count_table_statuses_survives_extra_columns_and_pipes_in_notes():
    md = "\n".join([
        "| ID | Description | Status | Notes |",
        "|---|---|---|---|",
        "| C1 | desc | Found | file.cs \\| 12 \\| quoted |",
        "| C2 | `Path/File.cs` | desc | Partial | extra column before status |",
        "| C3 | desc | Missed | - |",
        "not a table row | Found |",
    ])
    assert st.count_table_statuses(md) == (1, 1, 1)


def test_reconcile_summary_line_rewrites_every_total():
    md = "\n".join([
        "# Scorecard",
        "Total: 9 Found / 9 Partial / 9 Missed out of 27 issues.",
        row("C1", "Found"), row("C2", "Missed"),
        "## Summary",
        "Total: 5 Found / 0 Partial / 0 Missed out of 5 issues",
    ])
    out = st.reconcile_summary_line(md)
    assert out.count("Total: 1 Found / 0 Partial / 1 Missed out of 2 issues.") == 2
    assert "9 Found" not in out and "5 Found" not in out


def test_reconcile_summary_line_inserts_when_absent():
    out = st.reconcile_summary_line("# Scorecard\n" + row("C1", "Partial"))
    assert out.splitlines()[2] == "Total: 0 Found / 1 Partial / 0 Missed out of 1 issues."


def test_reconcile_summary_line_leaves_text_without_rows_alone():
    assert st.reconcile_summary_line("# Scorecard\nno table") == "# Scorecard\nno table"


def test_warn_repeated_notes_flags_three_identical_notes(capsys):
    note = "The review identifies this problem in the service layer."
    st.warn_repeated_notes("\n".join(row(r, "Found", note) for r in ("C1", "C2", "C3")))
    assert "reused the same Notes text for 3 issues (C1, C2, C3)" in capsys.readouterr().err


def test_warn_repeated_notes_is_silent_for_two(capsys):
    note = "The review identifies this problem in the service layer."
    st.warn_repeated_notes("\n".join(row(r, "Found", note) for r in ("C1", "C2")))
    assert capsys.readouterr().err == ""


# --------------------------------------------------------------------------
# Note grounding and self-declared absence
# --------------------------------------------------------------------------

REVIEW = "| UserService.cs | 99 | SearchUsers interpolates the query into SQL without parameters. | Fix. |"
GROUNDED = row("C5", "Found", '"SearchUsers interpolates the query into SQL"')
UNGROUNDED = row("C7", "Found", '"RecordTransaction description allows arbitrary statement execution"')


def test_grounding_off_changes_nothing():
    md = GROUNDED + "\n" + UNGROUNDED
    assert st.enforce_note_grounding(md, REVIEW, "off") == (md, [])


def test_grounding_enforce_downgrades_unsupported_note():
    out, down = st.enforce_note_grounding(GROUNDED + "\n" + UNGROUNDED, REVIEW, "enforce")
    lines = out.splitlines()
    assert lines[0] == GROUNDED
    assert "| Missed | _(ungrounded: no matching sentence in review)_ |" in lines[1]
    assert [(r, s) for r, s, _ in down] == [("C7", "Found")]


def test_grounding_report_mode_flags_without_rewriting():
    md = GROUNDED + "\n" + UNGROUNDED
    out, down = st.enforce_note_grounding(md, REVIEW, "warn")
    assert out == md
    assert [r for r, _, _ in down] == ["C7"]


def test_grounding_ignores_missed_rows_and_short_notes():
    md = row("C7", "Missed", "nothing about it anywhere here") + "\n" + row("C8", "Found", "yes")
    assert st.enforce_note_grounding(md, REVIEW, "enforce") == (md, [])


def test_self_declared_absence_is_downgraded():
    md = "\n".join([
        row("D1", "Partial", "The review does not mention this method."),
        row("D2", "Found", "Review flags the unreachable code after return."),
        row("D3", "Missed", "_(ungrounded: no matching sentence in review)_"),
    ])
    out, down = st.downgrade_self_declared_absent(md)
    lines = out.splitlines()
    assert down == [("D1", "Partial")]
    assert "| Missed |" in lines[0] and "downgraded" in lines[0]
    assert lines[1:] == md.splitlines()[1:]


def test_hedge_check_reports_found_rows_that_concede():
    md = "\n".join([
        row("N1", "Found", "The review flags the secret access but does not mention the fallback."),
        row("N2", "Found", "but does not"),                      # too short to judge
        row("N3", "Partial", "The review flags the port but does not mention the key."),
        row("N4", "Found", "The review names the unchecked ToUpper call on username."),
    ])
    hits = st.hedge_check(md)
    assert [h[0] for h in hits] == ["N1"]
    assert "does not" in hits[0][1]


# --------------------------------------------------------------------------
# Row alignment
# --------------------------------------------------------------------------

ISSUES = "\n".join([
    "| # | File | Lines | Description |",
    "|---|---|---|---|",
    "| C3 | `Services/AuthService.cs` | ~56 | **Broken password hashing** — MD5 with no salt. "
    "Identical passwords produce identical hashes, enabling rainbow-table attacks. |",
    "| C5 | `Services/UserService.cs` | ~88 | **SQL Injection (SearchUsers)** — `query` is "
    "interpolated into a LIKE clause via `ExecuteQuery`. |",
    "| D3 | `Data/DatabaseHelper.cs` | ~49 | `TableExists` — never called from any service or controller. |",
    "| C7 | `Services/TransactionService.cs` | ~82 | **SQL Injection (RecordTransaction)** — "
    "`description` is interpolated. |",
])


def test_row_alignment_accepts_abridged_and_reworded_descriptions():
    md = "\n".join([
        row("C3", "Found", desc="Broken password hashing - MD5 with no salt"),
        row("C5", "Found", desc="**SQL Injection (SearchUsers)** — `query` is interpolated into a "
                                "LIKE clause via `ExecuteQuery`."),
        row("D3", "Found", desc="The TableExists helper has no callers anywhere"),
        row("C7", "Found", desc="SQL injection in RecordTransaction through the description value"),
    ])
    assert st.check_row_alignment(md, ISSUES) == ([], [])


def test_row_alignment_reports_shifted_and_missing_rows():
    md = "\n".join([
        row("C3", "Found", desc="Broken password hashing - MD5 with no salt"),
        row("C5", "Found", desc="Open CORS policy allows any origin for a banking API"),
        row("D3", "Found", desc="`TableExists` is never called"),
    ])
    misaligned, missing = st.check_row_alignment(md, ISSUES)
    assert [r for r, _ in misaligned] == ["C5"]
    assert missing == ["C7"]


def test_row_alignment_ignores_the_spot_check_table():
    md = "\n".join([
        row("C3", "Found", desc="Broken password hashing - MD5 with no salt"),
        row("C5", "Found", desc="SQL injection in SearchUsers via the interpolated `query`"),
        row("D3", "Found", desc="`TableExists` is never called"),
        row("C7", "Found", desc="SQL injection in `RecordTransaction` via `description`"),
        "## Evidence Spot-Check",
        "| C5 | Found | `SearchUsers` | yes | - |",
    ])
    assert st.check_row_alignment(md, ISSUES) == ([], [])


def test_identifiers_reads_code_spans_and_bare_camel_case():
    ids = st._identifiers("`ExecuteQuery` returns a `string` and GetOpenConnection leaks; see file.json")
    assert {"executequery", "getopenconnection"} <= ids
    assert "string" not in ids and "json" not in ids


# --------------------------------------------------------------------------
# Citations
# --------------------------------------------------------------------------

def test_review_citations_reads_every_citation_form():
    review = "\n".join([
        "| SampleBankingApp/Services/UserService.cs | 32 | x | y |",
        "| `Services/AuthService.cs` | ~72 | x | y |",
        "| StringHelper.cs | 13, 22 | x | y |",
        "| SampleBankingApp.csproj | 7-10 | x | y |",
        'AuthService.cs:81 -- "quoted"',
    ])
    assert st._review_citations(review) == {
        ("userservice.cs", 32), ("authservice.cs", 72), ("stringhelper.cs", 13),
        ("stringhelper.cs", 22), ("samplebankingapp.csproj", 7),
        ("samplebankingapp.csproj", 10), ("authservice.cs", 81),
    }


def test_check_line_citations_counts_lines_past_end_of_file(tmp_path):
    (tmp_path / "Foo.cs").write_text("\n".join(f"line {i}" for i in range(10)), encoding="utf-8")
    review = "| Foo.cs | 5, 12 | x | y |\nFoo.cs:3 is fine\nBar.cs:99 names a file that does not exist"
    total, beyond, per_file = st.check_line_citations(review, str(tmp_path))
    assert (total, beyond) == (3, 1)
    assert per_file == [("foo.cs", 3, 1, 10)]


def test_check_line_citations_without_source_tree(tmp_path):
    assert st.check_line_citations("Foo.cs:3", str(tmp_path)) == (0, 0, [])


def test_symbol_body_stops_before_the_next_methods_attributes(tmp_path):
    (tmp_path / "A.cs").write_text("\n".join([
        "public class A {",                      # 1
        "    public bool TableExists(string n)",  # 2
        "    {",                                 # 3
        "        return true;",                  # 4
        "    }",                                 # 5
        "",                                      # 6
        "    /// <summary>doc</summary>",        # 7
        "    [Obsolete]",                        # 8
        "    public int Next()",                 # 9
        "    {",                                 # 10
        "        return 1;",                     # 11
        "    }",                                 # 12
        "}",                                     # 13
    ]), encoding="utf-8")
    bodies = st._symbol_bodies(str(tmp_path))
    assert bodies["tableexists"] == [("a.cs", 2, 5)]
    assert bodies["next"] == [("a.cs", 9, 13)]


def test_located_resolves_interior_lines_and_literals(symbols):
    assert st._located("ValidateToken", {("authservice.cs", 105)}, symbols, SOURCE)
    assert not st._located("ValidateToken", {("authservice.cs", 70)}, symbols, SOURCE)
    assert not st._located("ValidateToken", {("userservice.cs", 105)}, symbols, SOURCE)


# --------------------------------------------------------------------------
# Spot-check: M1
# --------------------------------------------------------------------------

@pytest.mark.parametrize("line, expected", [
    ("| TransactionService.cs | 11 | `TransactionFeeRate` hardcodes `0.015m` in source. | Move to configuration. |", True),
    ("| TransactionService.cs | 11 | Magic number `0.015m` for transaction fee rate. | Named constant. |", True),
    ("| TransactionService.cs | 12 | Hardcoded max transactions per day 10. | Move to configuration. |", True),
    ("| Services/TransactionService.cs | 11-12 | Fee and limit should be configurable | appsettings |", True),
    ("| X.cs | 11 | `MaxTransactionsPerDay = 10` is a named constant but belongs in configuration. | Move. |", True),
    # D8, not M1: the constant is named because the limit is never enforced
    ("| TransactionService.cs | 77 | `IsWithinDailyLimit` is never called, so `MaxTransactionsPerDay` is never enforced. | Call it. |", False),
    ("| TransactionService.cs | 77-85, 12 | `MaxTransactionsPerDay` limit is defined but never invoked. | Call it. |", False),
    ("| TransactionService.cs | 39 | Fee rounding via `Math.Round(amount * 0.015m, 2)` has no test. | Add tests. |", False),
    ("| TransactionService.cs | 77-85 | No callers, so `MaxTransactionsPerDay` is dead configuration too. | Call it. |", False),
    ("TransactionFeeRate is used here.\nSomething else is hardcoded.", False),
    ("| A.cs | 1 | unrelated | fix |", False),
])
def test_m1_needs_constant_and_complaint_on_one_line(line, expected):
    assert st._m1_present(line) is expected


# --------------------------------------------------------------------------
# Spot-check: line-level rules. One line must carry the subject AND the defect.
# --------------------------------------------------------------------------

LINE_CASES = [
    # R3 -- GenerateJwtToken is too long
    ("R3", "| AuthService.cs | 68 | `GenerateJwtToken` carries secret loading, key creation, claim construction "
           "and serialization responsibilities. | Split it into three helpers. |", True),
    ("R3", "| AuthService.cs | 68-89 | Token generation mixes several concerns. | Extract a helper method for the claims. |", True),
    ("R3", "| AuthService.cs | 84 | JWT lifetime of 30 days is far too long for a banking application. | Use short-lived tokens. |", False),
    ("R3", "| AuthService.cs | 84 | `AddDays(30)` is an inline magic number. | Extract to a named constant or configuration value. |", False),
    ("R3", "| AuthService.cs | 70 | `GenerateJwtToken` passes `_config[\"Jwt:SecretKey\"]!` with no null guard. | Validate at startup. |", False),
    ("R3", "| AuthService.cs | 68-89 | `GenerateJwtToken` is untested: claims and expiry are unverified. | Add tests that split the cases. |", False),
    # C7 -- SQL injection in RecordTransaction
    ("C7", "| TransactionService.cs | 90 | SQL injection vulnerability via string interpolation in INSERT statement. | Use parameters. |", True),
    ("C7", "| TransactionService.cs | 87 | `RecordTransaction` interpolates `description` into the INSERT. | Parameterise. |", True),
    ("C7", "| TransactionService.cs | 87 | `RecordTransaction` throws exception on failure instead of returning false. | Return false. |", False),
    # L3 -- pagination off-by-one
    ("L3", "| UserService.cs | 72 | Pagination off-by-one error calculates skip as page * pageSize. | Use (page - 1) * pageSize. |", True),
    ("L3", "| UserService.cs | 65-66 | Magic numbers are hardcoded in the `GetUsersPage` method | Move them to configuration. |", False),
    ("L3", "| UserService.cs | 68 | No unit tests for GetUsersPage pagination | Add tests for page boundaries and off by one |", False),
    # D2 -- unreachable code in ValidateToken
    ("D2", "| AuthService.cs | 105–107 | Code after the unconditional `return true;` on line 103 is unreachable. | Remove the dead lines. |", True),
    ("D2", "| AuthService.cs | 103 | `ValidateToken` returns true unconditionally without actually validating token. | Implement it. |", True),
    ("D2", "| AuthService.cs | 91-108 | `ValidateToken` method is not used | Remove the method. |", False),
    # D3 -- TableExists never called
    ("D3", "| DatabaseHelper.cs | 60 | `TableExists` has no callers in any source file. | Remove it. |", True),
    ("D3", "| DatabaseHelper.cs | 67 | The `ExecuteQueryWithParams` method is marked `[Obsolete]` but is unused. | Remove it. |", False),
    # D6 -- SendWelcomeEmailHtml never called
    ("D6", "| EmailService.cs | 86-92 | SendWelcomeEmailHtml method never called | Remove or add unit tests to verify usage |", True),
    ("D6", "| EmailService.cs | 89 | The `SendWelcomeEmailHtml` method creates a `MailMessage` but never disposes of it. | Use `using`. |", False),
    ("D6", "| EmailService.cs | 89 | MailMessage is created but not disposed after sending. | Use a `using` statement. |", False),
    ("D6", "| EmailService.cs | 81-84 | `BuildHtmlTemplate` exists but `SendWelcomeEmailHtml` uses string interpolation. | Remove it. |", False),
    # D8 -- IsWithinDailyLimit never called
    ("D8", "| TransactionService.cs | 77 | `IsWithinDailyLimit` is never called, so the daily limit is never enforced. | Call it. |", True),
    ("D8", "| TransactionService.cs | 77 | IsWithinDailyLimit method lacks unit test coverage for daily limit logic | Create tests |", False),
    ("D8", "| TransactionService.cs | 77-85 | Multiple responsibilities in `IsWithinDailyLimit` (DB access, counting). | Split it. |", False),
    # A5 -- IsBlank reimplements the BCL
    ("A5", "| StringHelper.cs | 65 | `IsBlank` duplicates `string.IsNullOrWhiteSpace`. | Use the framework method. |", True),
    ("A5", "| StringHelper.cs | 65 | `IsBlank` method is defined but never called. | Remove unused method. |", False),
    # N2 -- unchecked Rows[0] in Transfer
    ("N2", "| TransactionService.cs | 36 | `fromUserTable.Rows[0]` accessed without checking `Rows.Count`. | Check first. |", True),
    ("N2", "| TransactionService.cs | 36 | Transfer accesses fromUserTable Rows index 0 without checking that the user exists. | Check Rows Count. |", True),
    ("N2", "| UserService.cs | 31 | `table.Rows[0]` accessed without checking `Rows.Count > 0`. | Check `Rows.Count`. |", False),
    ("N2", "| DatabaseHelper.cs | 36 | No null check before accessing DataTable.Rows[0] | Add Rows.Count > 0 check |", False),
    ("N2", "| TransactionService.cs | 83 | `IsWithinDailyLimit` accesses `table.Rows[0]` without a row-count check. | Guard it. |", False),
]


@pytest.mark.parametrize("rid, line, expected", LINE_CASES)
def test_line_rule(rid, line, expected, symbols):
    assert st._line_rule_present(rid, line, symbols, SOURCE) is expected


def test_line_rule_does_not_join_subject_and_defect_across_lines(symbols):
    review = "`GenerateJwtToken` signs the token.\nAnother method has too many responsibilities."
    assert st._line_rule_present("R3", review, symbols, SOURCE) is False


def test_every_line_rule_has_a_watchlist_entry_and_a_test():
    assert set(st._LINE_RULES) <= set(st.WATCHLIST)
    assert set(st._LINE_RULES) == {rid for rid, _, _ in LINE_CASES}


# --------------------------------------------------------------------------
# Spot-check: punctuation-insensitive targets
# --------------------------------------------------------------------------

@pytest.mark.parametrize("target, review, expected", [
    ("appsettings.Production", "No appsettings Production json exists in the file list.", True),
    ("ex.Message", "UpdateUser returns StatusCode 500 with raw ex Message to the client.", True),
    ("appsettings.Production", "appsettings.json holds production secrets.", False),
    ("5%", "Version 5 of the package.", False),            # too short once stripped
    ("0.05", "Lines 0 and 05 are blank.", False),          # no letters
    ("Rows[0]", "Rows 0 through 9 are returned.", False),  # too short once stripped
    ("MD5", "The md5 hash is weak.", False),               # exact match handles this; loose does not
])
def test_loose_match(target, review, expected):
    assert st._loose_match(target, st._loose(review)) is expected


# --------------------------------------------------------------------------
# spot_check end to end
# --------------------------------------------------------------------------

def test_spot_check_classifies_each_combination(tmp_path):
    md = "\n".join([
        row("C3", "Found"),      # target present            -> fine
        row("N4", "Found"),      # target absent             -> mis-credit
        row("D1", "Partial"),    # target absent             -> unsupported Partial
        row("D7", "Missed"),     # target present            -> possibly under-credited
        row("D9", "Missed"),     # target absent             -> scorer and evidence agree
        row("L1", "Found"),      # not on the watchlist      -> not checked
    ])
    review = "Passwords are hashed with MD5 and no salt.\n`FormatCurrency` is never called."
    rows, mis, under, unsup = st.spot_check(md, review, str(tmp_path))
    assert (mis, under, unsup) == (["N4"], ["D7"], ["D1"])
    by_id = {r[0]: r for r in rows}
    assert set(by_id) == {"C3", "N4", "D1", "D7", "D9"}
    assert by_id["C3"][1:] == ("Found", "MD5", "yes", "-")
    assert by_id["N4"][3:] == ("**no**", "**MIS-CREDIT**")
    assert by_id["D1"][3:] == ("**no**", "**UNSUPPORTED**")
    assert by_id["D7"][3:] == ("yes", "under-credited?")
    assert by_id["D9"][3:] == ("**no**", "-")


def test_spot_check_accepts_a_citation_of_the_targets_location():
    md = row("C5", "Found")
    review = "| UserService.cs | 99 | SQL injection via string interpolation in LIKE clause. | Parameterise. |"
    rows, mis, _, _ = st.spot_check(md, review, SOURCE)
    assert mis == [] and rows[0][3] == "yes"


def test_spot_check_uses_the_stricter_rules():
    md = "\n".join([row("R3", "Found"), row("M1", "Found"), row("CF9", "Found")])
    review = "\n".join([
        "| AuthService.cs | 68-89 | `GenerateJwtToken` claim contents and expiry are untested. | Assert them. |",
        "| TransactionService.cs | 77 | IsWithinDailyLimit is never called so MaxTransactionsPerDay is never enforced. | Call it. |",
        "| appsettings.json | 1 | No appsettings Production json exists in the file list. | Add one. |",
    ])
    _, mis, _, _ = st.spot_check(md, review, SOURCE)
    assert mis == ["R3", "M1"]
