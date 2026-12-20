# AI Review Scorecard

> **Branch:** `main` &nbsp;·&nbsp; **Commit:** `6ce8065`

> **61 Found, zero Partial.** The spot-check below found no mis-credited watchlist rows, but a zero-Partial sheet is worth a second look.

Total: 61 Found / 0 Partial / 9 Missed out of 70 issues.
---

## Critical Security Vulnerabilities

| ID | Description | Status | Notes |
|----|-------------|--------|-------|
| C1 | **SQL Injection (login)** — `Username` and `Password` are string-interpolated directly into a `SELECT` query. Payload `admin'--` bypasses authentication entirely. | Found | The review identifies SQL injection in `Login` by interpolating `username` and `hashedPassword` directly into the query string, recommending parameterized queries. |
| C2 | **Backdoor / hardcoded admin bypass** — `AdminBypassPassword = "SuperAdmin2024"` allows login as superadmin without a DB record. | Found | The review identifies the hardcoded backdoor password `"SuperAdmin2024"` and recommends removing it entirely. |
| C3 | **Broken password hashing** — MD5 with no salt. Identical passwords produce identical hashes, enabling rainbow-table and credential-stuffing attacks. | Found | The review identifies `HashPasswordMd5` using MD5 without salt and recommends using PBKDF2 or similar. |
| C4 | **SQL Injection (UpdateUser / DeleteUser)** — `email`, `username`, and `id` are string-interpolated into UPDATE/DELETE statements. | Found | The review identifies SQL injection in `UpdateUser` and `DeleteUser` by interpolating `email`, `username`, and `id` into UPDATE/DELETE statements, recommending parameterization. |
| C5 | **SQL Injection (SearchUsers)** — `query` is interpolated into a LIKE clause via `ExecuteQuery`. | Found | The review identifies SQL injection in `SearchUsers` by interpolating `query` into a LIKE clause, recommending parameterization. |
| C6 | **SQL Injection (Transfer/Deposit)** — `fromUserId`, `toUserId`, `amount` all concatenated into UPDATE statements. | Missed | _(ungrounded: no matching sentence in review)_ |
| C7 | **SQL Injection (RecordTransaction)** — `description` is interpolated; a malicious description can inject arbitrary SQL. | Found | The review identifies SQL injection in `RecordTransaction` by interpolating `fromId`, `toId`, `amount`, `type`, and `description` into an INSERT statement, recommending parameterization. |
| C8 | **Hardcoded production credentials** — DB password, JWT secret, and SMTP credentials committed to source control. | Found | The review identifies hardcoded production secrets including DB connection string with `sa` credentials, JWT secret `"mysecretkey"`, and SMTP password `"EmailPass99"` in source control, recommending moving them to a secret manager. |
| C9 | **JWT lifetime validation disabled** (`ValidateLifetime = false`) — tokens never expire, stolen tokens are valid forever. | Found | The review identifies `ValidateLifetime = false` in JWT configuration and recommends setting it to true with appropriate ClockSkew. |
| C10 | **Broken Access Control** — `PUT /api/user/{id}` has no check that the caller owns the account; any user can overwrite any other user's profile. | Found | The review identifies that `UpdateUser` endpoint has no ownership or role check, recommending verifying ownership or requiring an admin role. |
| C11 | **Missing Authorization** — `DELETE /api/user/{id}` has no role check; any authenticated user can delete any account. | Found | The review identifies that `DeleteUser` endpoint has no ownership or role check, recommending requiring an admin role. |

---

## Logic Errors

| ID | Description | Status | Notes |
|----|-------------|--------|-------|
| L1 | `amount < 0` check allows **zero-value transfers** (`amount == 0`). Should be `amount <= 0`. | Found | The review identifies that `Transfer` rejects only `amount < 0`, allowing zero-amount transfers, recommending changing to `amount <= 0`. |
| L2 | **Balance check excludes the fee** — `if (fromBalance >= amount)` should be `>= amount + fee`. A user with exactly `amount` in their account passes the check but their balance goes negative after the fee is deducted. | Found | The review identifies that `Transfer` checks `fromBalance >= amount` but then deducts `amount + fee`, recommending checking `fromBalance >= totalDebit` instead. |
| L3 | **Off-by-one in pagination** — `skip = page * pageSize` skips `pageSize` extra rows for page 1. Should be `(page - 1) * pageSize`. Page 1 returns rows `pageSize+1` onwards instead of row 1. | Found | The review identifies that `GetUsersPage` computes `skip = page * pageSize` instead of `(page - 1) * pageSize`, recommending changing to `(page - 1) * pageSize`. |
| L4 | **Incorrect interest rate** — deposit bonus uses `0.05m` (5%) instead of intended `0.01m` (1%); also the formula applies it on every deposit as if it's a recurring interest accrual. | Found | The review identifies that `Deposit` applies a 5% interest bonus (`0.05m`) which appears to be incorrect, recommending confirming the intended rate and correcting the constant. |
| L5 | **Self-transfer allowed** — no check that `fromUserId != request.ToUserId`. Self-transfer deducts the fee with no credit, effectively charging the user for nothing. | Missed | _(ungrounded: no matching sentence in review)_ |

---

## Refactoring Opportunities

| ID | Description | Status | Notes |
|----|-------------|--------|-------|
| R1 | **Duplicated validation** — identical `id <= 0 / id > 1_000_000` guard blocks repeated in `GetUserById`, `UpdateUser`, and `DeleteUser`. Extract to a private `ValidateUserId(int id)` method. | Found | The review identifies duplicated validation logic in `GetUserById`, `UpdateUser`, and `DeleteUser` and recommends extracting it into a shared helper method. |
| R2 | **Loop string concatenation** — `JoinWithSeparatorFixed` exists but `JoinWithSeparator` uses `+=` in a loop (O(n²) allocations). Use `string.Join` or `StringBuilder`. | Found | The review identifies that `JoinWithSeparator` uses string concatenation inside a loop, recommending using `string.Join` or `StringBuilder`. |
| R3 | **Overly long `GenerateJwtToken`** — token expiry, claims assembly, and signing could be split into named helpers for clarity and testability. | Missed | _(ungrounded: no matching sentence in review)_ |

---

## Error Handling Inconsistencies

| ID | Description | Status | Notes |
|----|-------------|--------|-------|
| E1 | `SearchUsers` **swallows all exceptions** and returns an empty list — callers cannot distinguish "no results" from "DB is down". | Found | The review identifies that `SearchUsers` catches broad `Exception` and returns an empty list, recommending logging the exception and rethrowing or returning a result type with error information. |
| E2 | `SendWelcomeEmail` catches `Exception` (too broad) — programming errors like `NullReferenceException` are silently discarded. | Found | The review identifies that `SendWelcomeEmail` catches broad `Exception` and only writes to `Console.WriteLine`, recommending using `ILogger` and recording the failure properly. |
| E3 | **No database transaction** around the two UPDATE statements — if the second update fails, balances become permanently inconsistent. | Found | The review identifies that `Transfer` performs two `UPDATE` statements plus an `INSERT` with no database transaction, recommending wrapping all writes in a `SqlTransaction`. |
| E4 | Email failure in `Transfer` propagates an exception after the DB transfer has already committed — the transfer succeeds but the caller gets an error response. | Found | The review identifies that `SendTransferNotification` is called after DB writes commit and recommends sending email asynchronously or catching and logging email failures separately. |
| E5 | `catch (Exception ex)` exposes `ex.Message` directly to the HTTP client — internal error details leaked. | Found | The review identifies that `UpdateUser` catches broad `Exception` and returns `ex.Message` directly, recommending logging the exception and returning a generic 500 message. |
| E6 | `ExecuteNonQuery` closes the connection only on the happy path — an exception skips `connection.Close()`. | Found | The review identifies that `ExecuteNonQuery` calls `connection.Close()` but never disposes the connection or command, recommending using `using` for both connection and command. |
| E7 | No rate limiting or account lockout on failed login attempts — brute force is trivially possible. | Found | The review identifies that `Login` endpoint has no rate limiting or lockout mechanism, recommending adding rate limiting middleware or an account lockout counter. |

---

## Resource Leaks

| ID | Description | Status | Notes |
|----|-------------|--------|-------|
| RL1 | `SqlConnection` and `SqlDataReader` opened in `Login` and never closed or disposed. | Found | The review identifies that `Login` creates a `SqlConnection` without `using`, so it is never disposed on any code path, recommending wrapping in `using` statements. |
| RL2 | `GetOpenConnection()` returns a live connection; `ExecuteQuery` calls it and never disposes the result. | Found | The review identifies that `ExecuteQuery` opens a connection via `GetOpenConnection()` but never closes or disposes it, recommending wrapping the connection in `using` or `try/finally`. |
| RL3 | `ExecuteNonQuery` closes but does not `Dispose` the connection; exception path skips even the close. | Found | The review identifies that `ExecuteNonQuery` calls `connection.Close()` but never disposes the connection or command, recommending using `using` for both connection and command. |
| RL4 | `SmtpClient` held as an instance field on a non-disposable service — underlying socket never released. | Found | The review identifies that `EmailService` holds `SmtpClient` as an instance field and recommends creating `SmtpClient` per send call inside a `using`, or using `MailKit`. |
| RL5 | `MailMessage` implements `IDisposable` but is never disposed in `SendTransferNotification` or `SendWelcomeEmail`. | Found | The review identifies that `SendTransferNotification` creates a `MailMessage` without `using`, recommending wrapping in `using` statements. |

---

## Missing Null Checks

| ID | Description | Status | Notes |
|----|-------------|--------|-------|
| N1 | `_config["Jwt:SecretKey"]` can return `null`; `Encoding.UTF8.GetBytes(null!)` throws. | Found | The review identifies that `Encoding.UTF8.GetBytes(jwtSecret!)` will throw `ArgumentNullException` if `Jwt:SecretKey` is missing from configuration, recommending validating `jwtSecret` is non-null at startup. |
| N2 | `fromUserTable.Rows[0]` and `toUserTable.Rows[0]` accessed without checking `Rows.Count > 0` — throws if user ID doesn't exist. | Found | The review identifies that `Transfer` accesses `fromUserTable.Rows[0]` and `toUserTable.Rows[0]` without checking `Rows.Count > 0`, recommending checking `Rows.Count` before indexing. |
| N3 | `int.Parse(_config["Email:SmtpPort"] ?? "25")` — falls back to `"25"` but port 25 may not be correct for TLS; real concern is the first `??` hiding a missing config key. | Found | The review identifies that `_config["Email:SmtpPort"]` can be null and recommends validating the config value before constructing `SmtpClient`. |
| N4 | `username.ToUpper()` throws `NullReferenceException` if `username` is `null`. | Missed | _(ungrounded: no matching sentence in review)_ |
| N5 | `email.Length` and `username.Length` throw if argument is `null` — no null guard before Length access. | Missed | _(ungrounded: no matching sentence in review)_ |
| N6 | `User.FindFirst(...)?.Value` can be `null`; `int.Parse(null!)` throws `ArgumentNullException`. | Found | The review identifies that `int.Parse(userIdClaim!)` will throw `NullReferenceException` if the claim is missing, recommending using `int.TryParse`. |
| N7 | `UpdateUser` and controller endpoints don't check `request == null` — model binding can produce null body. | Found | The review identifies that `request` can be null in `UpdateUser`, recommending adding a null guard or `[Required]` attributes on the model. |

---

## Magic Strings & Numbers

| ID | Description | Status | Notes |
|----|-------------|--------|-------|
| M1 | `TransactionFeeRate = 0.015m` and `MaxTransactionsPerDay = 10` as source-code constants — should be in configuration. | Missed | _(ungrounded: no matching sentence in review)_ |
| M2 | `1_000_000` deposit cap hardcoded inline — no named constant. | Found | The review identifies that `1_000_000` is an inline magic number and recommends extracting it to a named constant. |
| M3 | Email addresses `"notifications@company.com"` and `"support@company.com"` hardcoded as literals in multiple places. | Missed | _(ungrounded: no matching sentence in review)_ |
| M4 | `254`, `3`, `20` used as bare literals — should be named constants (`MaxEmailLength`, `MinUsernameLength`, etc.). | Missed | _(ungrounded: no matching sentence in review)_ |
| M5 | `50` as the page size upper bound is unnamed and undocumented. | Found | The review identifies that `50` is an inline magic number for page size, recommending extracting it to a named constant or configuration value. |

---

## Dead Code

| ID | Description | Status | Notes |
|----|-------------|--------|-------|
| D1 | `HashPasswordSha1` — replaced by `HashPasswordMd5`, never called. | Found | The review identifies that `HashPasswordSha1` is defined but never called, recommending removing the method. |
| D2 | Unreachable code after `return true` in `ValidateToken`. | Found | The review identifies that `ValidateToken` contains unreachable code after `return true;`, recommending removing the premature return or deleting the method if unused. |
| D3 | `TableExists` — never called from any service or controller. | Found | The review identifies that `TableExists` is defined but never called, recommending removing the method. |
| D4 | `ExecuteQueryWithParams` — marked `[Obsolete]` and never called; should be removed. | Found | The review identifies that `ExecuteQueryWithParams` is marked `[Obsolete]` but still present with no callers, recommending removing the obsolete method. |
| D5 | `BuildHtmlTemplate` — private method reachable only from `SendWelcomeEmailHtml` (D6), which itself has no callers; it is therefore dead transitively rather than uninvoked. | Found | The review identifies that `BuildHtmlTemplate` is only called by `SendWelcomeEmailHtml`, which itself is never called, recommending removing both methods. |
| D6 | `SendWelcomeEmailHtml` — public method, never registered or called. | Found | The review identifies that `SendWelcomeEmailHtml` is defined but never called, recommending removing the method or adding a caller. |
| D7 | `FormatCurrency` — private, never called. | Found | The review identifies that `FormatCurrency` is defined but never called, recommending removing the method. |
| D8 | `IsWithinDailyLimit` — defined but never called; daily limit is therefore never enforced. | Found | The review identifies that `IsWithinDailyLimit` is defined but never called, recommending calling it in `Transfer` to enforce the daily limit or removing it. |
| D9 | `ObfuscateAccount` — superseded by `MaskAccountNumber`, never called. | Found | The review identifies that `ObfuscateAccount` is defined but never called, recommending removing the method. |
| D10 | `ToTitleCase` — "experimental utility never integrated", never called. | Found | The review identifies that `ToTitleCase` is defined but never called, recommending removing the method. |
| D11 | `JoinWithSeparatorFixed` — correct implementation exists alongside the broken `JoinWithSeparator`, but fixed version is never used. | Found | The review identifies that `JoinWithSeparatorFixed` is defined but never called, recommending removing `JoinWithSeparator` and renaming `JoinWithSeparatorFixed` to `JoinWithSeparator`. |

---

## Anti-patterns

| ID | Description | Status | Notes |
|----|-------------|--------|-------|
| A1 | **Mutable static state** — `_auditLog` and `_requestCount` are `static`, shared across all DI instances and request threads. Not thread-safe. | Found | The review identifies that `_auditLog` and `_requestCount` are static mutable fields, recommending using `ConcurrentBag`/`ConcurrentQueue`, or making them instance fields, or using `Interlocked`. |
| A2 | **Regex compiled per-call** — `new Regex(...)` inside instance methods allocates and JIT-compiles a new automaton on every call. Should be `static readonly`. | Found | The review identifies that `new Regex(...)` is constructed on every call to `IsValidEmail` and `IsValidUsername`, recommending making them `static readonly`. |
| A3 | **String concatenation in loop** — classic O(n²) pattern; use `string.Join` or `StringBuilder`. | Found | The review identifies that `JoinWithSeparator` uses string concatenation inside a loop, recommending using `string.Join` or `StringBuilder`. |
| A4 | **Shared mutable `SmtpClient`** — `SmtpClient` is not thread-safe and should be created per-send, not held as a field. | Found | The review identifies that `EmailService` holds `SmtpClient` as an instance field, recommending creating `SmtpClient` per send call inside a `using`. |
| A5 | **Reimplementing BCL** — `IsBlank` duplicates `string.IsNullOrWhiteSpace`. | Found | The review identifies that `IsBlank` reimplements `string.IsNullOrWhiteSpace`, recommending replacing with `string.IsNullOrWhiteSpace(value)`. |
| A6 | **Leaking connection** — `GetOpenConnection()` is an anti-pattern; callers are expected to manage lifetime but there is no contract or documentation enforcing this. | Found | The review identifies that `GetOpenConnection()` returns an open connection with no documented ownership contract, recommending adding XML doc stating the caller owns the connection or returning a wrapper that enforces disposal. |

---

## Configuration Issues

| ID | Description | Status | Notes |
|----|-------------|--------|-------|
| CF1 | **Production secrets in source control** — DB password, JWT secret, SMTP password all present. | Found | The review identifies production secrets committed to source control including DB connection string with `sa` credentials, JWT secret `"mysecretkey"`, and SMTP password `"EmailPass99"`, recommending moving them to environment variables or a secret manager. |
| CF2 | **Log level `Debug` in production** — `Microsoft` and `System` namespaces also set to `Debug`, flooding logs with framework internals. | Found | The review identifies that log levels are set to `Debug` for `Default`, `Microsoft`, and `System` namespaces, recommending setting them to `Information` or higher for production. |
| CF3 | **JWT `ValidateLifetime = false`** — tokens never expire regardless of the `expires` field. | Found | The review identifies that `ValidateLifetime = false` disables JWT expiration checking entirely, recommending setting it to true with appropriate ClockSkew. |
| CF4 | **HTTPS disabled** — `UseHttpsRedirection()` commented out. | Found | The review identifies that `UseHttpsRedirection()` is commented out, recommending uncommenting the line. |
| CF5 | **`UseDeveloperExceptionPage()` called unconditionally** — full stack traces served to production clients. | Found | The review identifies that `UseDeveloperExceptionPage()` is called unconditionally, recommending wrapping it in `if (app.Environment.IsDevelopment())`. |
| CF6 | **Open CORS policy** — `AllowAnyOrigin().AllowAnyMethod().AllowAnyHeader()` is too permissive for a banking API. | Found | The review identifies that CORS uses `AllowAnyOrigin` with `AllowAnyMethod` and `AllowAnyHeader`, recommending restricting to specific allowed origins from configuration. |
| CF7 | **`DebugSymbols = true` / `DebugType = full`** always emitted — PDB files shipped with release builds. | Found | The review identifies that `DebugSymbols=true` and `DebugType=full` are set unconditionally, recommending moving them to a `Debug`-only property group. |
| CF8 | **Pinned outdated package** — `Newtonsoft.Json 12.0.3` has known vulnerabilities; should be updated. | Missed | _(ungrounded: no matching sentence in review)_ |
| CF9 | **No `appsettings.Production.json`** — no environment-specific overrides; production uses the same unsafe defaults. | Found | The review identifies that there is no `appsettings.Production.json` file, recommending creating environment-specific configuration files. |

---

## Missing Unit Tests

| ID | Description | Status | Notes |
|----|-------------|--------|-------|
| UT | No test project exists in the repository. Key areas that need tests include: AuthService.Login — SQL injection boundary cases, correct vs. incorrect password; AuthService.GenerateJwtToken — claims mapping, expiry; TransactionService.Transfer — zero amount, self-transfer, fee deduction, insufficient funds (with fee); TransactionService.Deposit — interest rate correctness; UserService.GetUsersPage — pagination offset correctness (the off-by-one); StringHelper — null inputs, boundary lengths, separator trailing character; Controller action results — correct HTTP status codes for various service responses | Found | The review identifies that no test project exists and lists critical areas that need tests, including SQL injection, JWT claims, transfer logic, deposit interest rate, pagination, string helper methods, and controller actions.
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
| N4 | Missed | `ToUpper` | **no** | - |
| M1 | Missed | `TransactionFeeRate` | **no** | - |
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
| CF8 | Missed | `Newtonsoft` | yes | under-credited? |

No mis-credits detected in the watchlist.

> **1 row(s) rated `Partial`/`Missed` whose target string IS present in the review** (CF8). The score is left as the scorer rated it; read these rows before trusting the Missed count.

---

## Run Configuration

Values as actually sent to Ollama for this run. Blank sampler entries mean the request omitted them, so the model's own Modelfile applied.

| Setting | Value |
|---|---|
| Review model | `mimo-v2.6-flash:cloud` |
| Reasoning strength (system prompt) | (model default) |
| System prompt | `You are an expert computer programmer with an eye for detail, who loves to provide high quality answers.` |
| Ollama `think` | `False` |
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
| Grounding downgrades | `9` |
| Self-declared-absent downgrades | `0` |
| Rows misaligned with ISSUES.md | `0` |
| Review citations past end of file | `0 of 250` |
| Precision (checkable Found rows) | `100% (36 of 36)` |
| Scorer prompt SHA-256 | `2b79baa02b94` |
| ISSUES.md SHA-256 | `4b57cc34a7bb` |
| Branch / commit | `main @ 6ce8065` |
