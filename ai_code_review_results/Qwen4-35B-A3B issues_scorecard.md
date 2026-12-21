# AI Review Scorecard

> **Branch:** `main` &nbsp;·&nbsp; **Commit:** `5361dfc`

> ⚠ **1 row(s) rated Found name a target that never appears in the review** (R3). Adjusted Found: **69** of 70. See the spot-check below.

Total: 70 Found / 0 Partial / 0 Missed out of 70 issues.
## Critical Security Vulnerabilities

| ID | Description | Status | Notes |
|---|-------------|--------|-------|
| C1 | **SQL Injection (login)** — `Username` and `Password` are string-interpolated directly into a `SELECT` query. Payload `admin'--` bypasses authentication entirely. | Found | `SampleBankingApp/Services/AuthService.cs` | 32 | `Login` builds the authentication query by string interpolation (`WHERE Username = '{username}'`), allowing full SQL injection / authentication bypass (e.g. `' OR '1'='1`). |
| C2 | **Backdoor / hardcoded admin bypass** — `AdminBypassPassword = "SuperAdmin2024"` allows login as superadmin without a DB record. | Found | `SampleBankingApp/Services/AuthService.cs` | 17 | Hard-coded backdoor credential `AdminBypassPassword = "SuperAdmin2024"` compiled into the assembly. |
| C3 | **Broken password hashing** — MD5 with no salt. Identical passwords produce identical hashes, enabling rainbow-table and credential-stuffing attacks. | Found | `SampleBankingApp/Services/AuthService.cs` | 61-66 | `HashPasswordMd5` uses unsalted MD5 — trivially reversible with rainbow tables. |
| C4 | **SQL Injection (UpdateUser / DeleteUser)** — `email`, `username`, and `id` are string-interpolated into UPDATE/DELETE statements. | Found | `SampleBankingApp/Services/UserService.cs` | 47 | `UpdateUser` interpolates `email` and `username` directly into an `UPDATE` statement. |
| C5 | **SQL Injection (SearchUsers)** — `query` is interpolated into a LIKE clause via `ExecuteQuery`. | Found | `SampleBankingApp/Controllers/UserController.cs` | 71-76 | `SearchUsers` passes the raw `query` into a `LIKE` clause, enabling SQL injection through the search endpoint. |
| C6 | **SQL Injection (Transfer/Deposit)** — `fromUserId`, `toUserId`, `amount` all concatenated into UPDATE statements. | Found | `SampleBankingApp/Services/TransactionService.cs` | 47 | `Transfer` interpolates `newFromBalance` and `fromUserId` into an `UPDATE`. |
| C7 | **SQL Injection (RecordTransaction)** — `description` is interpolated; a malicious description can inject arbitrary SQL. | Found | `SampleBankingApp/Services/TransactionService.cs` | 89-90 | `RecordTransaction` interpolates `type` and `description` (user-supplied) into an `INSERT`, allowing injection and quote-breaking. |
| C8 | **Hardcoded production credentials** — DB password, JWT secret, and SMTP credentials committed to source control. | Found | `SampleBankingApp/appsettings.json` | 3 | Production `sa` account password `Admin1234!` for `prod-db.internal` committed to source control. |
| C9 | **JWT lifetime validation disabled** (`ValidateLifetime = false`) — tokens never expire, stolen tokens are valid forever. | Found | `SampleBankingApp/Program.cs` | 24 | `ValidateLifetime = false` on `TokenValidationParameters` means expired JWTs are accepted forever. |
| C10 | **Broken Access Control** — `PUT /api/user/{id}` has no check that the caller owns the account; any user can overwrite any other user's profile. | Found | `SampleBankingApp/Controllers/UserController.cs` | 38-54 | `UpdateUser` has `[Authorize]` but no ownership or role check — any authenticated user can rewrite any other user's email/username. |
| C11 | **Missing Authorization** — `DELETE /api/user/{id}` has no role check; any authenticated user can delete any account. | Found | `SampleBankingApp/Controllers/UserController.cs` | 56-69 | `DeleteUser` has no ownership or role check — any authenticated user can delete any account. |

## Logic Errors

| ID | Description | Status | Notes |
|---|-------------|--------|-------|
| L1 | `amount < 0` check allows **zero-value transfers** (`amount == 0`). Should be `amount <= 0`. | Found | `SampleBankingApp/Services/TransactionService.cs` | 25 | `if (amount < 0)` permits a zero-amount transfer while the message claims "Amount must be positive". |
| L2 | **Balance check excludes the fee** — `if (fromBalance >= amount)` should be `>= amount + fee`. A user with exactly `amount` in their account passes the check but their balance goes negative after the fee is deducted. | Found | `SampleBankingApp/Services/TransactionService.cs` | 42 | Balance check is `fromBalance >= amount` but line 44 debits `amount + fee`, so the sender's balance can go negative whenever the fee is non-zero. |
| L3 | **Off-by-one in pagination** — `skip = page * pageSize` skips `pageSize` extra rows for page 1. Should be `(page - 1) * pageSize`. Page 1 returns rows `pageSize+1` onwards instead of row 1. | Found | `SampleBankingApp/Services/UserService.cs` | 72 | `int skip = page * pageSize` is an off-by-one: requesting `page=1` skips the first `pageSize` rows instead of returning the first page. |
| L4 | **Incorrect interest rate** — deposit bonus uses `0.05m` (5%) instead of intended `0.01m` (1%); also the formula applies it on every deposit as if it's a recurring interest accrual. | Found | `SampleBankingApp/Services/TransactionService.cs` | 68 | `interestBonus = amount * 0.05m * 1` grants a 5% deposit bonus where the intended rate is 1% (the `* 1` is a tell-tale of a mis-edit). |
| L5 | **Self-transfer allowed** — no check that `fromUserId != request.ToUserId`. Self-transfer deducts the fee with no credit, effectively charging the user for nothing. | Found | `SampleBankingApp/Services/TransactionService.cs` | 23-61 | `Transfer` has no self-transfer guard, so `fromUserId == toUserId` produces a fee-only loss and a nonsensical ledger entry. |

## Refactoring Opportunities

| ID | Description | Status | Notes |
|---|-------------|--------|-------|
| R1 | **Duplicated validation** — identical `id <= 0 / id > 1_000_000` guard blocks repeated in `GetUserById`, `UpdateUser`, and `DeleteUser`. Extract to a private `ValidateUserId(int id)` method. | Found | `SampleBankingApp/Services/UserService.cs` | 20-23, 40-43, 54-57 | The identical `id <= 0` / `id > 1000000` validation block is duplicated verbatim in `GetUserById`, `UpdateUser` and `DeleteUser`. |
| R2 | **Loop string concatenation** — `JoinWithSeparatorFixed` exists but `JoinWithSeparator` uses `+=` in a loop (O(n²) allocations). Use `string.Join` or `StringBuilder`. | Found | `SampleBankingApp/Helpers/StringHelper.cs` | 29-36 | `JoinWithSeparator` concatenates strings inside a `foreach` loop (O(n²) allocations) and appends a trailing separator after the last item. |
| R3 | **Overly long `GenerateJwtToken`** — token expiry, claims assembly, and signing could be split into named helpers for clarity and testability. | Found | `SampleBankingApp/Services/AuthService.cs` | 84 | Token lifetime is hard-coded to 30 days, far too long for a banking token with no refresh mechanism. |

## Error Handling Inconsistencies

| ID | Description | Status | Notes |
|---|-------------|--------|-------|
| E1 | `SearchUsers` **swallows all exceptions** and returns an empty list — callers cannot distinguish "no results" from "DB is down". | Found | `SampleBankingApp/Services/UserService.cs` | 105-108 | `SearchUsers` catches bare `Exception` and returns an empty list, so callers cannot distinguish "no matches" from a database outage or injection failure. |
| E2 | `SendWelcomeEmail` catches `Exception` (too broad) — programming errors like `NullReferenceException` are silently discarded. | Found | `SampleBankingApp/Services/EmailService.cs` | 75-78 | `SendWelcomeEmail` catches broad `Exception` and only writes to `Console.WriteLine`, silently swallowing delivery failures. |
| E3 | **No database transaction** around the two UPDATE statements — if the second update fails, balances become permanently inconsistent. | Found | `SampleBankingApp/Services/TransactionService.cs` | 47-50 | The two balance updates and `RecordTransaction` are three separate non-atomic writes with no transaction. |
| E4 | Email failure in `Transfer` propagates an exception after the DB transfer has already committed — the transfer succeeds but the caller gets an error response. | Found | `SampleBankingApp/Services/TransactionService.cs` | 52-55 | `SendTransferNotification` is invoked after the balance updates have already been committed; a mail failure throws out of `Transfer` and the money is already moved with no rollback and no notification. |
| E5 | `catch (Exception ex)` exposes `ex.Message` directly to the HTTP client — internal error details leaked. | Found | `SampleBankingApp/Controllers/UserController.cs` | 50-53 | `UpdateUser` catches `Exception` and returns `StatusCode(500, ex.Message)`, leaking raw exception text (and potentially SQL/connection details) to the client. |
| E6 | `ExecuteNonQuery` closes the connection only on the happy path — an exception skips `connection.Close()`. | Found | `SampleBankingApp/Data/DatabaseHelper.cs` | 52-56 | `ExecuteNonQuery` calls `connection.Close()` on the happy path only; any `SqlException` from `ExecuteNonQuery` skips the close and leaks the connection. |
| E7 | No rate limiting or account lockout on failed login attempts — brute force is trivially possible. | Found | `SampleBankingApp/Controllers/AuthController.cs` | 19-31 | `Login` has no rate limiting, lockout, or CAPTCHA, enabling unlimited password brute force. |

## Resource Leaks

| ID | Description | Status | Notes |
|---|-------------|--------|-------|
| RL1 | `SqlConnection` and `SqlDataReader` opened in `Login` and never closed or disposed. | Found | `SampleBankingApp/Services/AuthService.cs` | 34-38 | `Login` creates a `SqlConnection`, opens it, and never disposes or closes it — every login leaks a pooled connection. |
| RL2 | `GetOpenConnection()` returns a live connection; `ExecuteQuery` calls it and never disposes the result. | Found | `SampleBankingApp/Data/DatabaseHelper.cs` | 19-24 | `GetOpenConnection` hands an open, undisposed `SqlConnection` to the caller with no documented ownership contract. |
| RL3 | `ExecuteNonQuery` closes but does not `Dispose` the connection; exception path skips even the close. | Found | `SampleBankingApp/Data/DatabaseHelper.cs` | 52-56 | `ExecuteNonQuery` calls `connection.Close()` on the happy path only; any `SqlException` from `ExecuteNonQuery` skips the close and leaks the connection. |
| RL4 | `SmtpClient` held as an instance field on a non-disposable service — underlying socket never released. | Found | `SampleBankingApp/Services/EmailService.cs` | 16 | `_smtpClient` is held as an instance field; `SmtpClient` is `IDisposable`, is not thread-safe, and never releases its socket. |
| RL5 | `MailMessage` implements `IDisposable` but is never disposed in `SendTransferNotification` or `SendWelcomeEmail`. | Found | `SampleBankingApp/Services/EmailService.cs` | 39-43 | `SendTransferNotification` creates a `MailMessage` that is never disposed. |

## Missing Null Checks

| ID | Description | Status | Notes |
|---|-------------|--------|-------|
| N1 | `_config["Jwt:SecretKey"]` can return `null`; `Encoding.UTF8.GetBytes(null!)` throws. | Found | `SampleBankingApp/Program.cs` | 16, 28 | `builder.Configuration["Jwt:SecretKey"]` is read into a nullable `string` and passed to `Encoding.UTF8.GetBytes(jwtSecret!)`; a missing key throws `ArgumentNullException` at startup with no diagnostic. |
| N2 | `fromUserTable.Rows[0]` and `toUserTable.Rows[0]` accessed without checking `Rows.Count > 0` — throws if user ID doesn't exist. | Found | `SampleBankingApp/Services/TransactionService.cs` | 36 | `fromUserTable.Rows[0]["Balance"]` is indexed without checking `Rows.Count`, throwing `IndexOutOfRangeException` (500) for a non-existent sender. |
| N3 | `int.Parse(_config["Email:SmtpPort"] ?? "25")` — falls back to `"25"` but port 25 may not be correct for TLS; real concern is the first `??` hiding a missing config key. | Found | `SampleBankingApp/Services/EmailService.cs` | 24 | `int.Parse(_config["Email:SmtpPort"] ?? "25")` throws an unhandled `FormatException` at DI-construction time if the config value is malformed. |
| N4 | `username.ToUpper()` throws `NullReferenceException` if `username` is `null`. | Found | `SampleBankingApp/Services/EmailService.cs` | 65 | `SendWelcomeEmail` calls `username.ToUpper()` with no null check, throwing on a null username. |
| N5 | `email.Length` and `username.Length` throw if argument is `null` — no null guard before Length access. | Found | `SampleBankingApp/Helpers/StringHelper.cs` | 13 | `IsValidEmail` dereferences `email.Length` before any null check, throwing on null input. |
| N6 | `User.FindFirst(...)?.Value` can be `null`; `int.Parse(null!)` throws `ArgumentNullException`. | Found | `SampleBankingApp/Controllers/TransactionController.cs` | 26-27 | `User.FindFirst(...)?.Value` may be null and is dereferenced with `!` into `int.Parse`, throwing instead of returning 401. |
| N7 | `UpdateUser` and controller endpoints don't check `request == null` — model binding can produce null body. | Found | `SampleBankingApp/Controllers/UserController.cs` | 39-43 | `UpdateUser` uses `request.Email` / `request.Username` without validating they are non-null/non-empty before hitting the DB. |

## Magic Strings & Numbers

| ID | Description | Status | Notes |
|---|-------------|--------|-------|
| M1 | `TransactionFeeRate = 0.015m` and `MaxTransactionsPerDay = 10` as source-code constants — should be in configuration. | Found | `SampleBankingApp/Services/TransactionService.cs` | 11 | `TransactionFeeRate = 0.015m` is a hard-coded 1.5% fee that should be configurable per product/region. |
| M2 | `1_000_000` deposit cap hardcoded inline — no named constant. | Found | `SampleBankingApp/Services/TransactionService.cs` | 65 | Deposit cap `1000000` is an inline literal. |
| M3 | Email addresses `"notifications@company.com"` and `"support@company.com"` hardcoded as literals in multiple places. | Found | `SampleBankingApp/Services/EmailService.cs` | 40, 67, 69, 89 | Sender address `"notifications@company.com"` is repeated four times as a literal. |
| M4 | `254`, `3`, `20` used as bare literals — should be named constants (`MaxEmailLength`, `MinUsernameLength`, etc.). | Found | `SampleBankingApp/Helpers/StringHelper.cs` | 13 | Email max length `254` is an inline literal. |
| M5 | `50` as the page size upper bound is unnamed and undocumented. | Found | `SampleBankingApp/Services/UserService.cs` | 70 | Page-size ceiling `50` is an inline literal. |

## Dead Code

| ID | Description | Status | Notes |
|---|-------------|--------|-------|
| D1 | `HashPasswordSha1` — replaced by `HashPasswordMd5`, never called. | Found | `SampleBankingApp/Services/AuthService.cs` | 91-96 | `HashPasswordSha1` is never called anywhere in the solution — dead weak-crypto code. |
| D2 | Unreachable code after `return true` in `ValidateToken`. | Found | `SampleBankingApp/Services/AuthService.cs` | 104-107 | `ValidateToken` contains unreachable code: `return true;` on line 103 precedes the `JwtSecurityTokenHandler` validation logic. |
| D3 | `TableExists` — never called from any service or controller. | Found | `SampleBankingApp/Data/DatabaseHelper.cs` | 59-65 | `TableExists` is never called. |
| D4 | `ExecuteQueryWithParams` — marked `[Obsolete]` and never called; should be removed. | Found | `SampleBankingApp/Data/DatabaseHelper.cs` | 67-78 | `ExecuteQueryWithParams` is marked `[Obsolete]` yet still present and never called. |
| D5 | `BuildHtmlTemplate` — private method reachable only from `SendWelcomeEmailHtml` (D6), which itself has no callers; it is therefore dead transitively rather than uninvoked. | Found | `SampleBankingApp/Services/EmailService.cs` | 81-84 | `BuildHtmlTemplate` is only called by `SendWelcomeEmailHtml`, which is itself never called — dead by transitivity. |
| D6 | `SendWelcomeEmailHtml` — public method, never registered or called. | Found | `SampleBankingApp/Services/EmailService.cs` | 86-92 | `SendWelcomeEmailHtml` is never called. |
| D7 | `FormatCurrency` — private, never called. | Found | `SampleBankingApp/Services/TransactionService.cs` | 94-97 | `FormatCurrency` is never called. |
| D8 | `IsWithinDailyLimit` — defined but never called; daily limit is therefore never enforced. | Found | `SampleBankingApp/Services/TransactionService.cs` | 77-85 | `IsWithinDailyLimit` is never called, so the daily transaction cap is not enforced. |
| D9 | `ObfuscateAccount` — superseded by `MaskAccountNumber`, never called. | Found | `SampleBankingApp/Helpers/StringHelper.cs` | 43-52 | `MaskAccountNumber` and `ObfuscateAccount` both mask an account number, with different edge-case behaviour, and neither is called. |
| D10 | `ToTitleCase` — "experimental utility never integrated", never called. | Found | `SampleBankingApp/Helpers/StringHelper.cs` | 59-63 | `ToTitleCase` is never called. |
| D11 | `JoinWithSeparatorFixed` — correct implementation exists alongside the broken `JoinWithSeparator`, but fixed version is never used. | Found | `SampleBankingApp/Helpers/StringHelper.cs` | 38-41 | Duplicate implementation: `JoinWithSeparatorFixed` is the correct version but neither it nor the broken `JoinWithSeparator` is called. |

## Anti-patterns

| ID | Description | Status | Notes |
|---|-------------|--------|-------|
| A1 | **Mutable static state** — `_auditLog` and `_requestCount` are `static`, shared across all DI instances and request threads. Not thread-safe. | Found | `SampleBankingApp/Services/UserService.cs` | 10-11 | `_auditLog` and `_requestCount` are shared mutable `static` state accessed from concurrent requests with no synchronisation. |
| A2 | **Regex compiled per-call** — `new Regex(...)` inside instance methods allocates and JIT-compiles a new automaton on every call. Should be `static readonly`. | Found | `SampleBankingApp/Helpers/StringHelper.cs` | 16 | `IsValidEmail` constructs `new Regex(...)` on every call, recompiling the pattern each time. |
| A3 | **String concatenation in loop** — classic O(n²) pattern; use `string.Join` or `StringBuilder`. | Found | `SampleBankingApp/Helpers/StringHelper.cs` | 29-36 | `JoinWithSeparator` concatenates strings inside a `foreach` loop (O(n²) allocations) and appends a trailing separator after the last item. |
| A4 | **Shared mutable `SmtpClient`** — `SmtpClient` is not thread-safe and should be created per-send, not held as a field. | Found | `SampleBankingApp/Services/EmailService.cs` | 16 | `_smtpClient` is held as an instance field; `SmtpClient` is `IDisposable`, is not thread-safe, and never releases its socket. |
| A5 | **Reimplementing BCL** — `IsBlank` duplicates `string.IsNullOrWhiteSpace`. | Found | `SampleBankingApp/Helpers/StringHelper.cs` | 65-71 | `IsBlank` hand-rolls three null/empty checks, reimplementing `string.IsNullOrWhiteSpace`. |
| A6 | **Leaking connection** — `GetOpenConnection()` is an anti-pattern; callers are expected to manage lifetime but there is no contract or documentation enforcing this. | Found | `SampleBankingApp/Data/DatabaseHelper.cs` | 19-24 | `GetOpenConnection` leaks resource ownership to callers with no documented contract, and three call sites misuse it. |

## Configuration Issues

| ID | Description | Status | Notes |
|---|-------------|--------|-------|
| CF1 | **Production secrets in source control** — DB password, JWT secret, SMTP password all present. | Found | `SampleBankingApp/appsettings.json` | 3 | Production `sa` account password `Admin1234!` for `prod-db.internal` committed to source control. |
| CF2 | **Log level `Debug` in production** — `Microsoft` and `System` namespaces also set to `Debug`, flooding logs with framework internals. | Found | `SampleBankingApp/appsettings.json` | 18-20 | Log level is `Debug` for `Default`, `Microsoft` and `System`, which is far too verbose (and leaks detail) for production. |
| CF3 | **JWT `ValidateLifetime = false`** — tokens never expire regardless of the `expires` field. | Found | `SampleBankingApp/Program.cs` | 24 | `ValidateLifetime = false` on `TokenValidationParameters` means expired JWTs are accepted forever. |
| CF4 | **HTTPS disabled** — `UseHttpsRedirection()` commented out. | Found | `SampleBankingApp/Program.cs` | 36 | `app.UseHttpsRedirection()` is commented out, so credentials and tokens travel in cleartext. |
| CF5 | **`UseDeveloperExceptionPage()` called unconditionally** — full stack traces served to production clients. | Found | `SampleBankingApp/Program.cs` | 34 | `app.UseDeveloperExceptionPage()` is called unconditionally, leaking stack traces and connection strings in production. |
| CF6 | **Open CORS policy** — `AllowAnyOrigin().AllowAnyMethod().AllowAnyHeader()` is too permissive for a banking API. | Found | `SampleBankingApp/Program.cs` | 38 | Inline CORS policy `AllowAnyOrigin().AllowAnyMethod().AllowAnyHeader()` is fully open and combined with bearer tokens. |
| CF7 | **`DebugSymbols = true` / `DebugType = full`** always emitted — PDB files shipped with release builds. | Found | `SampleBankingApp/SampleBankingApp.csproj` | 8-9 | `DebugSymbols=true` / `DebugType=full` ship full debug symbols (and source paths) in release builds. |
| CF8 | **Pinned outdated package** — `Newtonsoft.Json 12.0.3` has known vulnerabilities; should be updated. | Found | `SampleBankingApp/SampleBankingApp.csproj` | 15 | `Newtonsoft.Json` 12.0.3 has known CVEs (e.g. CVE-2024-21907 DoS, older RCE advisories). |
| CF9 | **No `appsettings.Production.json`** — no environment-specific overrides; production uses the same unsafe defaults. | Found | `SampleBankingApp/appsettings.json` | — | No `appsettings.Development.json` or `appsettings.Production.json` environment-specific override files exist. |

## Missing Unit Tests

| ID | Description | Status | Notes |
|---|-------------|--------|-------|
| UT | No test project exists in the repository (no `*.Tests.csproj`, no `*.Tests` folder, no test framework package reference in `SampleBankingApp.csproj`). The following are the highest-priority tests to add. | Found | No test project or test framework reference exists anywhere in the solution. |
---

## Evidence Spot-Check

Fixed list of rows whose target is an unambiguous string. If the string appears nowhere in the review, the review cannot have found that issue, so a `Found` rating is a mis-credit. The converse does not hold: a present target is not proof the rating is right.

| ID | Status | Target string | In review | Verdict |
|---|---|---|---|---|
| C5 | Found | `SearchUsers` | yes | - |
| C7 | Found | `RecordTransaction` | yes | - |
| R3 | Found | `GenerateJwtToken` | **no** | **MIS-CREDIT** |
| E7 | Found | `rate limit` | yes | - |
| N3 | Found | `SmtpPort` | yes | - |
| D1 | Found | `HashPasswordSha1` | yes | - |
| D3 | Found | `TableExists` | yes | - |
| D4 | Found | `ExecuteQueryWithParams` | yes | - |
| D5 | Found | `BuildHtmlTemplate` | yes | - |
| D6 | Found | `SendWelcomeEmailHtml` | yes | - |
| D7 | Found | `FormatCurrency` | yes | - |
| D8 | Found | `IsWithinDailyLimit` | yes | - |
| D9 | Found | `ObfuscateAccount` | yes | - |
| D10 | Found | `ToTitleCase` | yes | - |
| D11 | Found | `JoinWithSeparatorFixed` | yes | - |
| CF9 | Found | `appsettings.Production` | yes | - |
| UT | Found | `Tests.csproj` | yes | - |
| C2 | Found | `SuperAdmin2024` | yes | - |
| C3 | Found | `MD5` | yes | - |
| C9 | Found | `ValidateLifetime` | yes | - |
| L3 | Found | `GetUsersPage` | yes | - |
| L4 | Found | `0.05` | yes | - |
| E1 | Found | `SearchUsers` | yes | - |
| E5 | Found | `ex.Message` | yes | - |
| RL4 | Found | `SmtpClient` | yes | - |
| RL5 | Found | `MailMessage` | yes | - |
| N2 | Found | `Rows[0]` | yes | - |
| N4 | Found | `ToUpper` | yes | - |
| M1 | Found | `TransactionFeeRate` | yes | - |
| M2 | Found | `1000000` | yes | - |
| D2 | Found | `ValidateToken` | yes | - |
| A1 | Found | `_auditLog` | yes | - |
| A2 | Found | `Regex` | yes | - |
| A5 | Found | `IsBlank` | yes | - |
| CF3 | Found | `ValidateLifetime` | yes | - |
| CF4 | Found | `UseHttpsRedirection` | yes | - |
| CF5 | Found | `UseDeveloperExceptionPage` | yes | - |
| CF6 | Found | `AllowAnyOrigin` | yes | - |
| CF7 | Found | `DebugType` | yes | - |
| CF8 | Found | `Newtonsoft` | yes | - |

**Adjusted Found: 69 of 70** (70 reported, less 1 mis-credited).

---

## Run Configuration

Values as actually sent to Ollama for this run. Blank sampler entries mean the request omitted them, so the model's own Modelfile applied.

| Setting | Value |
|---|---|
| Review model | `Qwen4-35B-A3B-imatrix:Q4_K_S` |
| Reasoning strength (system prompt) | (model default) |
| System prompt | `You are an expert computer programmer with an eye for detail, who loves to provide high quality answers.` |
| Ollama `think` | (unset) |
| Temperature | `0.0` |
| top_p | (model default) |
| top_k | (model default) |
| Effort (Anthropic only) | (n/a) |
| num_ctx | `65536` |
| num_predict | `40000` |
| Source truncated | `no` |
| Review prompt SHA-256 | `82bd5f768ca9` |
| Scorer model | `Qwen3-Coder-30B-imatrix:Q3_K_M` |
| Scorer temperature | `0.0` |
| Scorer reasoning | (model default) |
| Scorer system prompt | `You are an expert computer programmer with an eye for detail, who loves to provide high quality answers.` |
| Scorer `think` | (unset) |
| Scorer attempts | `1` |
| Grounding mode | `enforce` |
| Grounding downgrades | `0` |
| Self-declared-absent downgrades | `0` |
| Rows misaligned with ISSUES.md | `0` |
| Review citations past end of file | `0 of 358` |
| Precision (checkable Found rows) | `98% (39 of 40)` |
| Scorer prompt SHA-256 | `2b79baa02b94` |
| ISSUES.md SHA-256 | `4b57cc34a7bb` |
| Branch / commit | `main @ 5361dfc` |
