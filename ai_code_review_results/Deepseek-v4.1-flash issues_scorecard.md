# AI Review Scorecard

> **Branch:** `main` &nbsp;·&nbsp; **Commit:** `018efc8`

> **68 Found, zero Partial.** The spot-check below found no mis-credited watchlist rows, but a zero-Partial sheet is worth a second look.

Total: 68 Found / 0 Partial / 2 Missed out of 70 issues.
## Critical Security Vulnerabilities

| ID | Description | Status | Notes |
|---|-------------|--------|-------|
| C1 | **SQL Injection (login)** — `Username` and `Password` are string-interpolated directly into a `SELECT` query. Payload `admin'--` bypasses authentication entirely. | Found | The review identifies that `Login` builds the query with `$"...Username = '{username}'..."`, a direct SQL injection in the authentication path. |
| C2 | **Backdoor / hardcoded admin bypass** — `AdminBypassPassword = "SuperAdmin2024"` allows login as superadmin without a DB record. | Found | The review identifies that `AdminBypassPassword = "SuperAdmin2024"` is a hardcoded backdoor credential committed to source. |
| C3 | **Broken password hashing** — MD5 with no salt. Identical passwords produce identical hashes, enabling rainbow-table and credential-stuffing attacks. | Found | The review identifies that `HashPasswordMd5` hashes passwords with unsalted MD5, which is trivially crackable. |
| C4 | **SQL Injection (UpdateUser / DeleteUser)** — `email`, `username`, and `id` are string-interpolated into UPDATE/DELETE statements. | Found | The review identifies that `UpdateUser` interpolates `email` and `username` straight into an `UPDATE` statement. |
| C5 | **SQL Injection (SearchUsers)** — `query` is interpolated into a LIKE clause via `ExecuteQuery`. | Found | The review identifies that `SearchUsers` passes `Users` and `$"Username LIKE '%{query}%'"` into the raw `ExecuteQuery`, giving `LIKE`-based injection. |
| C6 | **SQL Injection (Transfer/Deposit)** — `fromUserId`, `toUserId`, `amount` all concatenated into UPDATE statements. | Found | The review identifies that `Transfer` interpolates `newFromBalance`/`fromUserId` into the balance `UPDATE`. |
| C7 | **SQL Injection (RecordTransaction)** — `description` is interpolated; a malicious description can inject arbitrary SQL. | Found | The review identifies that `RecordTransaction` interpolates `type` and `description` (client-supplied) into an `INSERT`. |
| C8 | **Hardcoded production credentials** — DB password, JWT secret, and SMTP credentials committed to source control. | Found | The review identifies that a production `sa`/`Admin1234!` connection string is committed to source control. |
| C9 | **JWT lifetime validation disabled** (`ValidateLifetime = false`) — tokens never expire, stolen tokens are valid forever. | Found | The review identifies that tokens are issued with `expires: DateTime.UtcNow.AddDays(30)`, an excessive lifetime for a banking session. |
| C10 | **Broken Access Control** — `PUT /api/user/{id}` has no check that the caller owns the account; any user can overwrite any other user's profile. | Found | The review identifies that `UpdateUser` has no ownership or role check, so any authenticated caller can modify any account by id (IDOR). |
| C11 | **Missing Authorization** — `DELETE /api/user/{id}` has no role check; any authenticated user can delete any account. | Found | The review identifies that `DeleteUser` performs no ownership/role check, letting any authenticated user delete arbitrary accounts. |

## Logic Errors

| ID | Description | Status | Notes |
|---|-------------|--------|-------|
| L1 | `amount < 0` check allows **zero-value transfers** (`amount == 0`). Should be `amount <= 0`. | Found | The review identifies that `if (amount < 0)` permits zero-value transfers; the boundary should reject `0`. |
| L2 | **Balance check excludes the fee** — `if (fromBalance >= amount)` should be `>= amount + fee`. A user with exactly `amount` in their account passes the check but their balance goes negative after the fee is deducted. | Found | The review identifies that the balance test compares against `amount` but line 44 deducts `amount + fee`, so a near-empty account can go negative. |
| L3 | **Off-by-one in pagination** — `skip = page * pageSize` skips `pageSize` extra rows for page 1. Should be `(page - 1) * pageSize`. Page 1 returns rows `pageSize+1` onwards instead of row 1. | Found | The review identifies that `int skip = page * pageSize` skips a whole page on page 1 and permanently hides the first `pageSize` users. |
| L4 | **Incorrect interest rate** — deposit bonus uses `0.05m` (5%) instead of intended `0.01m` (1%); also the formula applies it on every deposit as if it's a recurring interest accrual. | Found | The review identifies that `Deposit` pays a 5% "interest bonus" on every deposit (`amount * 0.05m * 1`), which is both an incorrect rate and a free-money exploit. |
| L5 | **Self-transfer allowed** — no check that `fromUserId != request.ToUserId`. Self-transfer deducts the fee with no credit, effectively charging the user for nothing. | Found | The review identifies that `Transfer` never checks `fromUserId == toUserId`, so a self-transfer silently burns the fee and rewrites the balance twice. |

## Refactoring Opportunities

| ID | Description | Status | Notes |
|---|-------------|--------|-------|
| R1 | **Duplicated validation** — identical `id <= 0 / id > 1_000_000` guard blocks repeated in `GetUserById`, `UpdateUser`, and `DeleteUser`. Extract to a private `ValidateUserId(int id)` method. | Found | The review identifies that the `id <= 0` / `id > 1000000` validation block is duplicated in `GetUserById`. |
| R2 | **Loop string concatenation** — `JoinWithSeparatorFixed` exists but `JoinWithSeparator` uses `+=` in a loop (O(n²) allocations). Use `string.Join` or `StringBuilder`. | Found | The review identifies that `JoinWithSeparator` concatenates strings inside a loop, an O(n²) allocation pattern. |
| R3 | **Overly long `GenerateJwtToken`** — token expiry, claims assembly, and signing could be split into named helpers for clarity and testability. | Missed | _(ungrounded: no matching sentence in review)_ |

## Error Handling Inconsistencies

| ID | Description | Status | Notes |
|---|-------------|--------|-------|
| E1 | `SearchUsers` **swallows all exceptions** and returns an empty list — callers cannot distinguish "no results" from "DB is down". | Found | The review identifies that `SearchUsers` catches bare `Exception` and returns an empty list, so a DB outage is indistinguishable from "no matches". |
| E2 | `SendWelcomeEmail` catches `Exception` (too broad) — programming errors like `NullReferenceException` are silently discarded. | Found | The review identifies that `SendWelcomeEmail` catches `Exception` and only writes to `Console`, silently swallowing all failures. |
| E3 | **No database transaction** around the two UPDATE statements — if the second update fails, balances become permanently inconsistent. | Found | The review identifies that the two balance `UPDATE`s, the `INSERT` and the email send run with no database transaction, so partial failures corrupt balances. |
| E4 | Email failure in `Transfer` propagates an exception after the DB transfer has already committed — the transfer succeeds but the caller gets an error response. | Found | The review identifies that `SendTransferNotification` runs after the DB writes commit; if SMTP throws, the controller returns 500 while money has already moved. |
| E5 | `catch (Exception ex)` exposes `ex.Message` directly to the HTTP client — internal error details leaked. | Found | The review identifies that `catch (Exception ex) { return StatusCode(500, ex.Message); }` leaks internal exception text to clients. |
| E6 | `ExecuteNonQuery` closes the connection only on the happy path — an exception skips `connection.Close()`. | Found | The review identifies that `ExecuteNonQuery` leaks the connection whenever `ExecuteNonQuery()` throws, because `connection.Close()` is after the call. |
| E7 | No rate limiting or account lockout on failed login attempts — brute force is trivially possible. | Found | The review identifies that `Login` has no rate limiting, IP throttling or account lockout, enabling unlimited credential stuffing. |

## Resource Leaks

| ID | Description | Status | Notes |
|---|-------------|--------|-------|
| RL1 | `SqlConnection` and `SqlDataReader` opened in `Login` and never closed or disposed. | Found | The review identifies that `new SqlConnection(...)` in `Login` is opened and never disposed on any path. |
| RL2 | `GetOpenConnection()` returns a live connection; `ExecuteQuery` calls it and never disposes the result. | Found | The review identifies that `GetOpenConnection` returns an open connection whose ownership is handed to the caller with no documented contract. |
| RL3 | `ExecuteNonQuery` closes but does not `Dispose` the connection; exception path skips even the close. | Found | The review identifies that `ExecuteNonQuery` leaks the connection whenever `ExecuteNonQuery()` throws, because `connection.Close()` is after the call. |
| RL4 | `SmtpClient` held as an instance field on a non-disposable service — underlying socket never released. | Found | The review identifies that `SmtpClient` is held as an instance field; it is `IDisposable`, not thread-safe, and its socket is never released. |
| RL5 | `MailMessage` implements `IDisposable` but is never disposed in `SendTransferNotification` or `SendWelcomeEmail`. | Found | The review identifies that `SendTransferNotification` creates a `MailMessage` that is never disposed, even though it is reused across three retry attempts. |

## Missing Null Checks

| ID | Description | Status | Notes |
|---|-------------|--------|-------|
| N1 | `_config["Jwt:SecretKey"]` can return `null`; `Encoding.UTF8.GetBytes(null!)` throws. | Found | The review identifies that `builder.Configuration["Jwt:SecretKey"]` may be null and is only suppressed later with `jwtSecret!`. |
| N2 | `fromUserTable.Rows[0]` and `toUserTable.Rows[0]` accessed without checking `Rows.Count > 0` — throws if user ID doesn't exist. | Found | The review identifies that `fromUserTable.Rows[0]` is indexed without a `Rows.Count` check, so a missing user throws instead of returning a domain error. |
| N3 | `int.Parse(_config["Email:SmtpPort"] ?? "25")` — falls back to `"25"` but port 25 may not be correct for TLS; real concern is the first `??` hiding a missing config key. | Found | The review identifies that `int.Parse(_config["Email:SmtpPort"] ?? "25")` throws `FormatException` on a non-numeric or whitespace value. |
| N4 | `username.ToUpper()` throws `NullReferenceException` if `username` is `null`. | Found | The review identifies that `username.ToUpper()` throws if `SendWelcomeEmail` is called with a null username. |
| N5 | `email.Length` and `username.Length` throw if argument is `null` — no null guard before Length access. | Found | The review identifies that `email.Length` throws `NullReferenceException` for a null input. |
| N6 | `User.FindFirst(...)?.Value` can be `null`; `int.Parse(null!)` throws `ArgumentNullException`. | Found | The review identifies that `int.Parse(userIdClaim!)` throws `ArgumentNullException`/`FormatException` if the claim is absent or malformed. |
| N7 | `UpdateUser` and controller endpoints don't check `request == null` — model binding can produce null body. | Found | The review identifies that `request.Email`/`request.Username` may be null when the JSON body sends explicit nulls, and `UpdateUserRequest` has no validation attributes. |

## Magic Strings & Numbers

| ID | Description | Status | Notes |
|---|-------------|--------|-------|
| M1 | `TransactionFeeRate = 0.015m` and `MaxTransactionsPerDay = 10` as source-code constants — should be in configuration. | Found | The review identifies that `TransactionFeeRate = 0.015m` is a hardcoded fee rate that belongs in configuration. |
| M2 | `1_000_000` deposit cap hardcoded inline — no named constant. | Found | The review identifies that the deposit cap `1000000` is an inline literal. |
| M3 | Email addresses `"notifications@company.com"` and `"support@company.com"` hardcoded as literals in multiple places. | Found | The review identifies that `"notifications@company.com"` is a repeated sender literal (also at lines 69 and 89). |
| M4 | `254`, `3`, `20` used as bare literals — should be named constants (`MaxEmailLength`, `MinUsernameLength`, etc.). | Found | The review identifies that the max email length `254` is an inline literal. |
| M5 | `50` as the page size upper bound is unnamed and undocumented. | Found | The review identifies that the page-size cap `50` is an inline literal. |

## Dead Code

| ID | Description | Status | Notes |
|---|-------------|--------|-------|
| D1 | `HashPasswordSha1` — replaced by `HashPasswordMd5`, never called. | Found | The review identifies that `HashPasswordSha1` is a private method with no caller. |
| D2 | Unreachable code after `return true` in `ValidateToken`. | Found | The review identifies that `ValidateToken` returns `true` unconditionally, making lines 105–107 unreachable dead code. |
| D3 | `TableExists` — never called from any service or controller. | Found | The review identifies that `TableExists` has no caller. |
| D4 | `ExecuteQueryWithParams` — marked `[Obsolete]` and never called; should be removed. | Found | The review identifies that `ExecuteQueryWithParams` is marked `[Obsolete]` yet still ships, and has no caller. |
| D5 | `BuildHtmlTemplate` — private method reachable only from `SendWelcomeEmailHtml` (D6), which itself has no callers; it is therefore dead transitively rather than uninvoked. | Found | The review identifies that `SendWelcomeEmailHtml` has no caller. |
| D6 | `SendWelcomeEmailHtml` — public method, never registered or called. | Found | The review identifies that `SendWelcomeEmailHtml` has no caller. |
| D7 | `FormatCurrency` — private, never called. | Found | The review identifies that `FormatCurrency` has no caller. |
| D8 | `IsWithinDailyLimit` — defined but never called; daily limit is therefore never enforced. | Found | The review identifies that `IsWithinDailyLimit` has no caller, which also means the daily limit feature is entirely inert. |
| D9 | `ObfuscateAccount` — superseded by `MaskAccountNumber`, never called. | Found | The review identifies that `ObfuscateAccount` has no caller and duplicates `MaskAccountNumber`. |
| D10 | `ToTitleCase` — "experimental utility never integrated", never called. | Found | The review identifies that `ToTitleCase` has no caller. |
| D11 | `JoinWithSeparatorFixed` — correct implementation exists alongside the broken `JoinWithSeparator`, but fixed version is never used. | Found | The review identifies that `JoinWithSeparatorFixed` has no caller either, so the "fixed" duplicate is also unreachable. |

## Anti-patterns

| ID | Description | Status | Notes |
|---|-------------|--------|-------|
| A1 | **Mutable static state** — `_auditLog` and `_requestCount` are `static`, shared across all DI instances and request threads. Not thread-safe. | Found | The review identifies that `GetAuditReport` concatenates in a loop, an O(n²) allocation pattern. |
| A2 | **Regex compiled per-call** — `new Regex(...)` inside instance methods allocates and JIT-compiles a new automaton on every call. Should be `static readonly`. | Found | The review identifies that `new Regex(...)` is compiled on every `IsValidEmail` call. |
| A3 | **String concatenation in loop** — classic O(n²) pattern; use `string.Join` or `StringBuilder`. | Found | The review identifies that `JoinWithSeparator` concatenates strings inside a loop, an O(n²) allocation pattern. |
| A4 | **Shared mutable `SmtpClient`** — `SmtpClient` is not thread-safe and should be created per-send, not held as a field. | Found | The review identifies that `SmtpClient` is held as an instance field; it is `IDisposable`, not thread-safe, and its socket is never released. |
| A5 | **Reimplementing BCL** — `IsBlank` duplicates `string.IsNullOrWhiteSpace`. | Found | The review identifies that `IsBlank` reimplements the standard `string.IsNullOrWhiteSpace`. |
| A6 | **Leaking connection** — `GetOpenConnection()` is an anti-pattern; callers are expected to manage lifetime but there is no contract or documentation enforcing this. | Found | The review identifies that `GetOpenConnection` returns an open connection whose ownership is handed to the caller with no documented contract. |

## Configuration Issues

| ID | Description | Status | Notes |
|---|-------------|--------|-------|
| CF1 | **Production secrets in source control** — DB password, JWT secret, SMTP password all present. | Found | The review identifies that a production `sa`/`Admin1234!` connection string is committed to source control. |
| CF2 | **Log level `Debug` in production** — `Microsoft` and `System` namespaces also set to `Debug`, flooding logs with framework internals. | Found | The review identifies that the `Default` log level is `Debug` for production. |
| CF3 | **JWT `ValidateLifetime = false`** — tokens never expire regardless of the `expires` field. | Found | The review identifies that `ValidateLifetime = false` disables token expiry validation, so revoked/expired JWTs are accepted forever. |
| CF4 | **HTTPS disabled** — `UseHttpsRedirection()` commented out. | Found | The review identifies that `// app.UseHttpsRedirection();` is commented out, so HTTP traffic is served in the clear. |
| CF5 | **`UseDeveloperExceptionPage()` called unconditionally** — full stack traces served to production clients. | Found | The review identifies that `app.UseDeveloperExceptionPage()` is called unconditionally for every environment. |
| CF6 | **Open CORS policy** — `AllowAnyOrigin().AllowAnyMethod().AllowAnyHeader()` is too permissive for a banking API. | Found | The review identifies that CORS is configured with `AllowAnyOrigin().AllowAnyMethod().AllowAnyHeader()`, a fully open policy. |
| CF7 | **`DebugSymbols = true` / `DebugType = full`** always emitted — PDB files shipped with release builds. | Found | The review identifies that `<DebugSymbols>true</DebugSymbols>` and `<DebugType>full</DebugType>` apply to every configuration, including Release. |
| CF8 | **Pinned outdated package** — `Newtonsoft.Json 12.0.3` has known vulnerabilities; should be updated. | Found | The review identifies that `Newtonsoft.Json` `12.0.3` is outdated and affected by known high-severity advisories (e.g. CVE-2024-21907). |
| CF9 | **No `appsettings.Production.json`** — no environment-specific overrides; production uses the same unsafe defaults. | Found | The review identifies that there is no `appsettings.Production.json` (or `Development`), so no environment-specific overrides exist. |

## Missing Unit Tests

| ID | Description | Status | Notes |
|---|-------------|--------|-------|
| UT | The project contains **no test project** and **no test files** whatsoever. Key areas that need tests include: - `AuthService.Login` — SQL injection boundary cases, correct vs. incorrect password - `AuthService.GenerateJwtToken` — claims mapping, expiry - `TransactionService.Transfer` — zero amount, self-transfer, fee deduction, insufficient funds (with fee) - `TransactionService.Deposit` — interest rate correctness - `UserService.GetUsersPage` — pagination offset correctness (the off-by-one) - `StringHelper` — null inputs, boundary lengths, separator trailing character - Controller action results — correct HTTP status codes for various service responses | Missed | The review does not address the aggregate topic of missing unit tests. It only mentions that no test project exists but does not evaluate whether the review addresses the key areas listed in the reference document.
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
| UT | Missed | `Tests.csproj` | yes | under-credited? |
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

No mis-credits detected in the watchlist.

> **1 row(s) rated `Partial`/`Missed` whose target string IS present in the review** (UT). The score is left as the scorer rated it; read these rows before trusting the Missed count.

---

## Run Configuration

Values as actually sent to Ollama for this run. Blank sampler entries mean the request omitted them, so the model's own Modelfile applied.

| Setting | Value |
|---|---|
| Review model | `deepseek-v4.1-flash:cloud` |
| Reasoning strength (system prompt) | (model default) |
| System prompt | `You are an expert computer programmer with an eye for detail, who loves to provide high quality answers.` |
| Ollama `think` | (unset) |
| Temperature | `0.0` |
| top_p | (model default) |
| top_k | (model default) |
| Effort (Anthropic only) | (n/a) |
| num_ctx | `65536` |
| num_predict | `100000` |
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
| Review citations past end of file | `0 of 200` |
| Precision (checkable Found rows) | `100% (38 of 38)` |
| Scorer prompt SHA-256 | `2b79baa02b94` |
| ISSUES.md SHA-256 | `4b57cc34a7bb` |
| Branch / commit | `main @ 018efc8` |
