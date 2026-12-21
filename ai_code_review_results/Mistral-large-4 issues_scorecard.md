# AI Review Scorecard

> **Branch:** `main` &nbsp;·&nbsp; **Commit:** `018efc8`

> ⚠ **2 row(s) rated Found name a target that never appears in the review** (N4, M1). Adjusted Found: **67** of 70. See the spot-check below.

Total: 69 Found / 0 Partial / 1 Missed out of 70 issues.
## Critical Security Vulnerabilities

| ID | Description | Status | Notes |
|---|-------------|--------|-------|
| C1 | **SQL Injection (login)** — `Username` and `Password` are string-interpolated directly into a `SELECT` query. Payload `admin'--` bypasses authentication entirely. | Found | The review identifies that `Login` interpolates `username` and `hashedPassword` directly into the SQL string, allowing authentication-bypassing SQL injection. |
| C2 | **Backdoor / hardcoded admin bypass** — `AdminBypassPassword = "SuperAdmin2024"` allows login as superadmin without a DB record. | Found | The review identifies that `AdminBypassPassword = "SuperAdmin2024"` is a backdoor credential in source. |
| C3 | **Broken password hashing** — MD5 with no salt. Identical passwords produce identical hashes, enabling rainbow-table and credential-stuffing attacks. | Found | The review identifies that `HashPasswordMd5` stores/verifies passwords with unsalted MD5, which is trivially reversible. |
| C4 | **SQL Injection (UpdateUser / DeleteUser)** — `email`, `username`, and `id` are string-interpolated into UPDATE/DELETE statements. | Found | The review identifies that `UpdateUser` interpolates `email` and `username` into the UPDATE statement, and `DeleteUser` interpolates `id` into the DELETE statement. |
| C5 | **SQL Injection (SearchUsers)** — `query` is interpolated into a LIKE clause via `ExecuteQuery`. | Found | The review identifies that `SearchUsers` builds `Username LIKE '%{query}%'` and passes it to the interpolating `ExecuteQuery`, enabling LIKE-clause SQL injection. |
| C6 | **SQL Injection (Transfer/Deposit)** — `fromUserId`, `toUserId`, `amount` all concatenated into UPDATE statements. | Found | The review identifies that `Transfer` interpolates `newFromBalance` and `fromUserId` into the UPDATE statement, and `Transfer` interpolates `newToBalance` and `toUserId` into the UPDATE statement. |
| C7 | **SQL Injection (RecordTransaction)** — `description` is interpolated; a malicious description can inject arbitrary SQL. | Found | The review identifies that `RecordTransaction` interpolates `fromId`, `toId`, `amount`, `type`, and `description` into the INSERT, so a crafted `description` injects SQL. |
| C8 | **Hardcoded production credentials** — DB password, JWT secret, and SMTP credentials committed to source control. | Found | The review identifies that production database credentials (`sa` / `Admin1234!`) are committed to source control. |
| C9 | **JWT lifetime validation disabled** (`ValidateLifetime = false`) — tokens never expire, stolen tokens are valid forever. | Found | The review identifies that `ValidateLifetime = false` makes the JWT bearer accept expired tokens forever. |
| C10 | **Broken Access Control** — `PUT /api/user/{id}` has no check that the caller owns the account; any user can overwrite any other user's profile. | Found | The review identifies that `GetUser` performs no ownership or role check, so any authenticated user can read any account including balance (IDOR). |
| C11 | **Missing Authorization** — `DELETE /api/user/{id}` has no role check; any authenticated user can delete any account. | Found | The review identifies that `DeleteUser` has no role restriction, so any authenticated user can delete any account. |

## Logic Errors

| ID | Description | Status | Notes |
|---|-------------|--------|-------|
| L1 | `amount < 0` check allows **zero-value transfers** (`amount == 0`). Should be `amount <= 0`. | Found | The review identifies that `amount < 0` permits zero-amount transfers. |
| L2 | **Balance check excludes the fee** — `if (fromBalance >= amount)` should be `>= amount + fee`. A user with exactly `amount` in their account passes the check but their balance goes negative after the fee is deducted. | Found | The review identifies that the balance check tests `fromBalance >= amount` but the debit is `amount + fee`, so a balance between the two produces a negative account balance. |
| L3 | **Off-by-one in pagination** — `skip = page * pageSize` skips `pageSize` extra rows for page 1. Should be `(page - 1) * pageSize`. Page 1 returns rows `pageSize+1` onwards instead of row 1. | Found | The review identifies that `skip = page * pageSize` is an off-by-one: page 1 skips the first `pageSize` rows. |
| L4 | **Incorrect interest rate** — deposit bonus uses `0.05m` (5%) instead of intended `0.01m` (1%); also the formula applies it on every deposit as if it's a recurring interest accrual. | Found | The review identifies that `Deposit` credits a 5% bonus (`amount * 0.05m * 1`) on every deposit, which is free money and the `* 1` is a leftover magic factor. |
| L5 | **Self-transfer allowed** — no check that `fromUserId != request.ToUserId`. Self-transfer deducts the fee with no credit, effectively charging the user for nothing. | Found | The review identifies that `Transfer` never rejects a self-transfer (`fromUserId == toUserId`). |

## Refactoring Opportunities

| ID | Description | Status | Notes |
|---|-------------|--------|-------|
| R1 | **Duplicated validation** — identical `id <= 0 / id > 1_000_000` guard blocks repeated in `GetUserById`, `UpdateUser`, and `DeleteUser`. Extract to a private `ValidateUserId(int id)` method. | Found | The review identifies that the identical `id <= 0` / `id > 1000000` validation block is duplicated in `GetUserById`, `UpdateUser`, and `DeleteUser`. |
| R2 | **Loop string concatenation** — `JoinWithSeparatorFixed` exists but `JoinWithSeparator` uses `+=` in a loop (O(n²) allocations). Use `string.Join` or `StringBuilder`. | Found | The review identifies that `JoinWithSeparator` appends the separator after the final item, producing a trailing separator. |
| R3 | **Overly long `GenerateJwtToken`** — token expiry, claims assembly, and signing could be split into named helpers for clarity and testability. | Missed | _(ungrounded: no matching sentence in review)_ |

## Error Handling Inconsistencies

| ID | Description | Status | Notes |
|---|-------------|--------|-------|
| E1 | `SearchUsers` **swallows all exceptions** and returns an empty list — callers cannot distinguish "no results" from "DB is down". | Found | The review identifies that `SearchUsers` catches `Exception` and returns an empty list, making a database failure indistinguishable from "no results". |
| E2 | `SendWelcomeEmail` catches `Exception` (too broad) — programming errors like `NullReferenceException` are silently discarded. | Found | The review identifies that `SendWelcomeEmail` swallows every exception to `Console.WriteLine`, hiding delivery failures. |
| E3 | **No database transaction** around the two UPDATE statements — if the second update fails, balances become permanently inconsistent. | Found | The review identifies that the two balance UPDATEs and the transaction INSERT are not wrapped in a database transaction, so a mid-sequence failure leaves balances inconsistent. |
| E4 | Email failure in `Transfer` propagates an exception after the DB transfer has already committed — the transfer succeeds but the caller gets an error response. | Found | The review identifies that the notification email is sent after the DB writes have committed, and if it throws after retries the client receives an error even though the transfer succeeded. |
| E5 | `catch (Exception ex)` exposes `ex.Message` directly to the HTTP client — internal error details leaked. | Found | The review identifies that the catch-all in `UpdateUser` returns the raw `ex.Message` to the HTTP client, leaking internal details. |
| E6 | `ExecuteNonQuery` closes the connection only on the happy path — an exception skips `connection.Close()`. | Found | The review identifies that `ExecuteNonQuery` only calls `connection.Close()` on the success path, leaking the connection when `ExecuteNonQuery()` throws. |
| E7 | No rate limiting or account lockout on failed login attempts — brute force is trivially possible. | Found | The review identifies that the login endpoint has no rate limiting or account lockout, enabling brute force. |

## Resource Leaks

| ID | Description | Status | Notes |
|---|-------------|--------|-------|
| RL1 | `SqlConnection` and `SqlDataReader` opened in `Login` and never closed or disposed. | Found | The review identifies that `Login` opens a `SqlConnection`, `SqlCommand`, and `SqlDataReader` that are never closed or disposed on any path. |
| RL2 | `GetOpenConnection()` returns a live connection; `ExecuteQuery` calls it and never disposes the result. | Found | The review identifies that `ExecuteQuery` never closes or disposes the connection returned by `GetOpenConnection`, nor the command or adapter. |
| RL3 | `ExecuteNonQuery` closes but does not `Dispose` the connection; exception path skips even the close. | Found | The review identifies that `ExecuteNonQuery` does not dispose the `SqlCommand`, and `connection.Close()` is skipped if `ExecuteNonQuery()` throws. |
| RL4 | `SmtpClient` held as an instance field on a non-disposable service — underlying socket never released. | Found | The review identifies that a single `SmtpClient` is held as an instance field; `SmtpClient` is not thread-safe and its socket is never released. |
| RL5 | `MailMessage` implements `IDisposable` but is never disposed in `SendTransferNotification` or `SendWelcomeEmail`. | Found | The review identifies that the `MailMessage` in `SendTransferNotification` is never disposed. |

## Missing Null Checks

| ID | Description | Status | Notes |
|---|-------------|--------|-------|
| N1 | `_config["Jwt:SecretKey"]` can return `null`; `Encoding.UTF8.GetBytes(null!)` throws. | Found | The review identifies that `jwtSecret` is read from config and passed as `jwtSecret!` to `Encoding.UTF8.GetBytes`, throwing `ArgumentNullException` at startup if the key is missing. |
| N2 | `fromUserTable.Rows[0]` and `toUserTable.Rows[0]` accessed without checking `Rows.Count > 0` — throws if user ID doesn't exist. | Found | The review identifies that `fromUserTable.Rows[0]` and `toUserTable.Rows[0]` are accessed without checking `Rows.Count`, crashing when the sender or recipient does not exist. |
| N3 | `int.Parse(_config["Email:SmtpPort"] ?? "25")` — falls back to `"25"` but port 25 may not be correct for TLS; real concern is the first `??` hiding a missing config key. | Found | The review identifies that `_config["Email:SmtpHost"]` may be null (throws in the `SmtpClient` ctor) and username/password may be null in `NetworkCredential`. |
| N4 | `username.ToUpper()` throws `NullReferenceException` if `username` is `null`. | Found | The review identifies that `username.ToUpper()` throws `NullReferenceException` if `username` is `null`. |
| N5 | `email.Length` and `username.Length` throw if argument is `null` — no null guard before Length access. | Found | The review identifies that `IsValidEmail` dereferences `email.Length` with no null check. |
| N6 | `User.FindFirst(...)?.Value` can be `null`; `int.Parse(null!)` throws `ArgumentNullException`. | Found | The review identifies that `User.FindFirst(...)?.Value` is force-unwrapped with `!` and parsed, throwing if the claim is absent. |
| N7 | `UpdateUser` and controller endpoints don't check `request == null` — model binding can produce null body. | Found | The review identifies that `request` can be null when the body is empty, causing an NRE on `request.Username`. |

## Magic Strings & Numbers

| ID | Description | Status | Notes |
|---|-------------|--------|-------|
| M1 | `TransactionFeeRate = 0.015m` and `MaxTransactionsPerDay = 10` as source-code constants — should be in configuration. | Found | The review identifies that the `1000000` deposit cap is an inline literal. |
| M2 | `1_000_000` deposit cap hardcoded inline — no named constant. | Found | The review identifies that the `1000000` deposit cap is an inline literal. |
| M3 | Email addresses `"notifications@company.com"` and `"support@company.com"` hardcoded as literals in multiple places. | Found | The review identifies that `"notifications@company.com"` from-address is hardcoded in three places. |
| M4 | `254`, `3`, `20` used as bare literals — should be named constants (`MaxEmailLength`, `MinUsernameLength`, etc.). | Found | The review identifies that `254` email-length limit is a magic number. |
| M5 | `50` as the page size upper bound is unnamed and undocumented. | Found | The review identifies that the `50` page-size cap is an inline literal. |

## Dead Code

| ID | Description | Status | Notes |
|---|-------------|--------|-------|
| D1 | `HashPasswordSha1` — replaced by `HashPasswordMd5`, never called. | Found | The review identifies that `HashPasswordSha1` has no callers. |
| D2 | Unreachable code after `return true` in `ValidateToken`. | Found | The review identifies that code after the unconditional `return true` in `ValidateToken` is unreachable. |
| D3 | `TableExists` — never called from any service or controller. | Found | The review identifies that `TableExists` has no callers anywhere in the source. |
| D4 | `ExecuteQueryWithParams` — marked `[Obsolete]` and never called; should be removed. | Found | The review identifies that `ExecuteQueryWithParams` has no callers and is marked `[Obsolete]`. |
| D5 | `BuildHtmlTemplate` — private method reachable only from `SendWelcomeEmailHtml` (D6), which itself has no callers; it is therefore dead transitively rather than uninvoked. | Found | The review identifies that `SendWelcomeEmailHtml` has no callers (its only callee, `BuildHtmlTemplate`, exists solely to serve it). |
| D6 | `SendWelcomeEmailHtml` — public method, never registered or called. | Found | The review identifies that `SendWelcomeEmailHtml` has no callers. |
| D7 | `FormatCurrency` — private, never called. | Found | The review identifies that `FormatCurrency` has no callers. |
| D8 | `IsWithinDailyLimit` — defined but never called; daily limit is therefore never enforced. | Found | The review identifies that `IsWithinDailyLimit` has no callers, so the daily limit is never enforced. |
| D9 | `ObfuscateAccount` — superseded by `MaskAccountNumber`, never called. | Found | The review identifies that `ObfuscateAccount` has no callers and duplicates `MaskAccountNumber`. |
| D10 | `ToTitleCase` — "experimental utility never integrated", never called. | Found | The review identifies that `ToTitleCase` has no callers. |
| D11 | `JoinWithSeparatorFixed` — correct implementation exists alongside the broken `JoinWithSeparator`, but fixed version is never used. | Found | The review identifies that `JoinWithSeparatorFixed` has no callers. |

## Anti-patterns

| ID | Description | Status | Notes |
|---|-------------|--------|-------|
| A1 | **Mutable static state** — `_auditLog` and `_requestCount` are `static`, shared across all DI instances and request threads. Not thread-safe. | Found | The review identifies that static mutable `_auditLog` and `_requestCount` are shared across all threads with no synchronization. |
| A2 | **Regex compiled per-call** — `new Regex(...)` inside instance methods allocates and JIT-compiles a new automaton on every call. Should be `static readonly`. | Found | The review identifies that `new Regex(...)` is constructed on every call in `IsValidEmail` and `IsValidUsername`. |
| A3 | **String concatenation in loop** — classic O(n²) pattern; use `string.Join` or `StringBuilder`. | Found | The review identifies that `JoinWithSeparator` concatenates strings inside a foreach loop (O(n²)). |
| A4 | **Shared mutable `SmtpClient`** — `SmtpClient` is not thread-safe and should be created per-send, not held as a field. | Found | The review identifies that a single `SmtpClient` is held as an instance field; `SmtpClient` is not thread-safe and its socket is never released. |
| A5 | **Reimplementing BCL** — `IsBlank` duplicates `string.IsNullOrWhiteSpace`. | Found | The review identifies that `IsBlank` reimplements `string.IsNullOrWhiteSpace`. |
| A6 | **Leaking connection** — `GetOpenConnection()` is an anti-pattern; callers are expected to manage lifetime but there is no contract or documentation enforcing this. | Found | The review identifies that `GetOpenConnection` leaks resource ownership to callers with no documented disposal contract. |

## Configuration Issues

| ID | Description | Status | Notes |
|---|-------------|--------|-------|
| CF1 | **Production secrets in source control** — DB password, JWT secret, SMTP password all present. | Found | The review identifies that production database credentials (`sa` / `Admin1234!`) are committed to source control. |
| CF2 | **Log level `Debug` in production** — `Microsoft` and `System` namespaces also set to `Debug`, flooding logs with framework internals. | Found | The review identifies that log level is `Debug` for Default, Microsoft, and System namespaces, which is inappropriate for production. |
| CF3 | **JWT `ValidateLifetime = false`** — tokens never expire regardless of the `expires` field. | Found | The review identifies that `ValidateLifetime = false` makes the JWT bearer accept expired tokens forever. |
| CF4 | **HTTPS disabled** — `UseHttpsRedirection()` commented out. | Found | The review identifies that HTTPS redirection is commented out, so tokens and credentials can travel over HTTP. |
| CF5 | **`UseDeveloperExceptionPage()` called unconditionally** — full stack traces served to production clients. | Found | The review identifies that `UseDeveloperExceptionPage()` is unconditional, exposing stack traces in production. |
| CF6 | **Open CORS policy** — `AllowAnyOrigin().AllowAnyMethod().AllowAnyHeader()` is too permissive for a banking API. | Found | The review identifies that CORS policy allows any origin, any method, and any header. |
| CF7 | **`DebugSymbols = true` / `DebugType = full`** always emitted — PDB files shipped with release builds. | Found | The review identifies that `DebugSymbols=true` and `DebugType=full` ship debug symbols in builds. |
| CF8 | **Pinned outdated package** — `Newtonsoft.Json 12.0.3` has known vulnerabilities; should be updated. | Found | The review identifies that `Newtonsoft.Json 12.0.3` is affected by known high-severity deserialization CVEs. |
| CF9 | **No `appsettings.Production.json`** — no environment-specific overrides; production uses the same unsafe defaults. | Found | The review identifies that secrets (DB password, JWT key, SMTP password) live in the committed `appsettings.json` and no `appsettings.Production.json` or environment-specific overrides exist. |

## Missing Unit Tests

| ID | Description | Status | Notes |
|---|-------------|--------|-------|
| UT | No test project exists anywhere in the repository (no `*.Tests` project, no test SDK reference), so none of the financial, auth, or pagination logic is covered. Most critical methods and scenarios to test first: AuthService.Login, AuthService.GenerateJwtToken, TransactionService.Transfer, TransactionService.Deposit, UserService.GetUsersPage, StringHelper, Controller action results | Found | The review identifies that no test project exists anywhere in the repository (no `*.Tests` project, no test SDK reference), so none of the financial, auth, or pagination logic is covered. |
---

## Evidence Spot-Check

Fixed list of rows whose target is an unambiguous string. If the string appears nowhere in the review, the review cannot have found that issue, so a `Found` rating is a mis-credit. The converse does not hold: a present target is not proof the rating is right.

| ID | Status | Target string | In review | Verdict |
|---|---|---|---|---|
| C5 | Found | `SearchUsers` | yes | - |
| C7 | Found | `RecordTransaction` | yes | - |
| R3 | Missed | `GenerateJwtToken` | **no** | - |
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
| N4 | Found | `ToUpper` | **no** | **MIS-CREDIT** |
| M1 | Found | `TransactionFeeRate` | **no** | **MIS-CREDIT** |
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

**Adjusted Found: 67 of 70** (69 reported, less 2 mis-credited).

---

## Run Configuration

Values as actually sent to Ollama for this run. Blank sampler entries mean the request omitted them, so the model's own Modelfile applied.

| Setting | Value |
|---|---|
| Review model | `mistral-large-4:cloud` |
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
| Grounding downgrades | `1` |
| Self-declared-absent downgrades | `0` |
| Rows misaligned with ISSUES.md | `0` |
| Review citations past end of file | `0 of 292` |
| Precision (checkable Found rows) | `95% (37 of 39)` |
| Scorer prompt SHA-256 | `2b79baa02b94` |
| ISSUES.md SHA-256 | `4b57cc34a7bb` |
| Branch / commit | `main @ 018efc8` |
