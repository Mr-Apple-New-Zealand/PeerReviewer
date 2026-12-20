# Code Review Report — `main` @ c0b9538

## 1. Security Vulnerabilities

| File | Line | Issue | Fix |
|---|---|---|---|
| AuthService.cs | 32 | `Login` builds its query by interpolating `username` and `hashedPassword`, enabling SQL-injection authentication bypass. | Replace with a parameterized query via `ExecuteQuerySafe`. |
| AuthService.cs | 17 | `AdminBypassPassword` ("SuperAdmin2024") is a hardcoded backdoor credential committed to source. | Delete the constant and the bypass branch entirely. |
| AuthService.cs | 53 | `Login` grants a `SuperAdmin` role with Id 0 to anyone who sends the hardcoded backdoor password. | Remove the bypass branch and rotate any real admin credentials. |
| AuthService.cs | 61 | `HashPasswordMd5` hashes passwords with unsalted MD5, which is trivially reversible via rainbow tables. | Use PBKDF2, bcrypt, or Argon2 with a per-user salt. |
| AuthService.cs | 91 | `HashPasswordSha1` uses SHA-1, which is broken for password storage. | Delete the method or replace with a modern KDF. |
| Program.cs | 24 | `ValidateLifetime = false` means expired JWTs are accepted forever. | Set `ValidateLifetime = true`. |
| Program.cs | 28 | The JWT signing key is the weak committed secret "mysecretkey", which is also under the 128-bit minimum for HS256. | Load a long random secret from environment/secret store and validate at startup. |
| appsettings.json | 6 | Weak JWT secret is committed to source control. | Move to user-secrets/env vars and rotate the key. |
| appsettings.json | 3 | Production DB `sa` credentials ("Admin1234!") are committed to source control. | Move credentials to a secret store and rotate the password. |
| appsettings.json | 3 | `TrustServerCertificate=True` disables TLS certificate validation on the DB connection, enabling MITM. | Remove the flag and trust the proper server certificate. |
| appsettings.json | 14 | SMTP password "EmailPass99" is committed to source control. | Move to a secret store and rotate. |
| DatabaseHelper.cs | 16 | Hardcoded fallback connection string embeds the `sa` password in source. | Fail fast when config is missing instead of falling back. |
| DatabaseHelper.cs | 26 | `ExecuteQuery` accepts a raw table name and raw WHERE clause, making SQL injection part of its design. | Delete the method and use `ExecuteQuerySafe` everywhere. |
| UserService.cs | 99 | `SearchUsers` interpolates the user-supplied `query` into a LIKE clause, allowing SQL injection and wildcard abuse. | Use a parameterized `LIKE @Pattern` and escape `%`/`_`. |
| UserService.cs | 47 | `UpdateUser` interpolates `email` and `username` into an UPDATE statement, allowing SQL injection. | Use parameterized SQL. |
| UserService.cs | 61 | `DeleteUser` builds a DELETE statement by string interpolation. | Use parameterized SQL. |
| TransactionService.cs | 47 | `Transfer` builds the sender UPDATE by string interpolation. | Use parameterized SQL. |
| TransactionService.cs | 48 | `Transfer` builds the recipient UPDATE by string interpolation. | Use parameterized SQL. |
| TransactionService.cs | 70 | `Deposit` builds an UPDATE by string interpolation. | Use parameterized SQL. |
| TransactionService.cs | 89 | `RecordTransaction` interpolates the user-controlled `description` into an INSERT, allowing SQL injection via the transfer description. | Use parameterized SQL. |
| UserController.cs | 38 | `UpdateUser` endpoint has no ownership or role check, so any authenticated user can rewrite any account's email/username. | Require an admin role or verify the caller's identity matches `id`. |
| UserController.cs | 56 | `DeleteUser` endpoint lets any authenticated user delete any user. | Restrict to an admin role. |
| UserController.cs | 21 | `GetUser` exposes any user's email and balance to any authenticated caller. | Restrict to admin or the account owner. |
| UserController.cs | 31 | `GetUsers` lists every user's email and balance to any authenticated caller. | Add an admin-role policy. |
| UserController.cs | 71 | `SearchUsers` allows unrestricted user enumeration by any authenticated caller. | Restrict to an admin role. |
| UserController.cs | 78 | `GetAuditLog` exposes the audit report to any authenticated user. | Restrict to an admin role. |
| TransactionController.cs | 48 | `Refund` performs no ownership check on `transactionId`, so any user can attempt to refund anyone's transaction. | Verify the transaction belongs to the caller before refunding. |
| Program.cs | 34 | `UseDeveloperExceptionPage()` runs unconditionally, leaking stack traces in production. | Enable only when `env.IsDevelopment()`. |
| Program.cs | 36 | `UseHttpsRedirection()` is commented out, allowing cleartext traffic. | Re-enable HTTPS redirection. |
| Program.cs | 38 | CORS allows any origin, any method, and any header. | Restrict to known origins with explicit methods/headers. |
| EmailService.cs | 29 | `EnableSsl = false` sends SMTP credentials and email contents in cleartext. | Enable SSL/TLS (port 587 with STARTTLS). |
| SampleBankingApp.csproj | 8 | `DebugSymbols=true` ships debug information in release builds. | Disable debug symbols for release builds. |
| SampleBankingApp.csproj | 9 | `DebugType=full` produces full PDBs that aid reverse engineering in production artifacts. | Use `embedded`/`portable` or none for release. |
| AuthController.cs | 25 | Attacker-controlled `request.Username` is written to logs unsanitized, permitting log forging with newlines. | Sanitize or encode the value before logging. |
| AuthService.cs | 84 | Tokens are issued with a 30-day lifetime, which is excessive for a banking app. | Shorten access-token lifetime and introduce refresh tokens. |

## 2. Logic Errors

| File | Line | Issue | Fix |
|---|---|---|---|
| UserService.cs | 72 | `GetUsersPage` computes `skip = page * pageSize`, so page 1 skips the first `pageSize` rows (off-by-one). | Use `(page - 1) * pageSize`. |
| UserService.cs | 68 | `GetUsersPage` never validates `page`/`pageSize`, so zero or negative values produce invalid OFFSET/FETCH SQL errors. | Validate and clamp both parameters. |
| TransactionService.cs | 42 | `Transfer` checks `fromBalance >= amount` but debits `amount + fee`, so balances can go negative. | Compare `fromBalance >= totalDebit`. |
| TransactionService.cs | 23 | `Transfer` has no self-transfer check, so `fromUserId == toUserId` is accepted. | Reject transfers where the IDs match. |
| TransactionService.cs | 25 | `Transfer` rejects only `amount < 0`, so zero-value transfers are accepted. | Use `amount <= 0`. |
| TransactionService.cs | 68 | `Deposit` applies a 5% interest bonus (`0.05m`) where the intended rate appears to be 1%, and the trailing `* 1` is a no-op that suggests a broken multiplier. | Correct the rate to the specified value and remove `* 1`. |
| TransactionService.cs | 73 | `Deposit` records only the base `amount` in the transaction ledger, omitting the interest bonus actually credited. | Record `amount + interestBonus`. |
| TransactionService.cs | 39 | The transaction fee is debited from the sender but never credited or recorded anywhere, so money silently disappears. | Book the fee as a separate ledger entry. |
| TransactionService.cs | 63 | `Deposit` never verifies the user exists; an UPDATE affecting zero rows still records a transaction and returns success. | Check rows affected and fail if the user is missing. |
| TransactionService.cs | 28 | `Transfer` never verifies the sender/recipient exist or are active before using their rows. | Validate existence and `IsActive` for both users. |
| TransactionService.cs | 77 | `IsWithinDailyLimit` is never called, so `MaxTransactionsPerDay` is never enforced. | Invoke it in `Transfer` and `Deposit`. |
| TransactionService.cs | 23 | `Transfer` imposes no maximum amount cap, unlike `Deposit`, allowing unbounded transfers. | Add an upper limit consistent with business rules. |
| AuthService.cs | 98 | `ValidateToken` returns `true` for any non-empty string, so its validation logic never executes. | Remove the method or restore the intended validation flow. |
| UserService.cs | 38 | `UpdateUser` returns `true` even when the UPDATE matched zero rows. | Check rows affected and return false when no user was updated. |
| UserService.cs | 52 | `DeleteUser` returns `true` even when no user existed. | Check rows affected and report the miss. |
| StringHelper.cs | 29 | `JoinWithSeparator` appends a trailing separator after the last item. | Use `string.Join` (or fix the loop). |
| StringHelper.cs | 56 | `ObfuscateAccount` throws on strings shorter than 4 characters and behaves inconsistently with `MaskAccountNumber`. | Guard the length or delete the duplicate. |
| TransactionService.cs | 47 | Interpolated `newFromBalance` is formatted with the current culture, so a comma decimal separator yields invalid SQL or wrong values. | Pass values as SQL parameters. |
| TransactionService.cs | 48 | Interpolated `newToBalance` has the same culture-formatting hazard. | Pass values as SQL parameters. |
| TransactionService.cs | 71 | Interpolated `amount + interestBonus` has the same culture-formatting hazard. | Pass values as SQL parameters. |

## 3. Error Handling

| File | Line | Issue | Fix |
|---|---|---|---|
| UserService.cs | 105 | `SearchUsers` catches all exceptions and returns an empty list, so callers cannot distinguish "no results" from "database failure". | Let exceptions propagate or return an explicit error result. |
| UserController.cs | 50 | `UpdateUser`'s catch-all returns raw `ex.Message` to the HTTP client, leaking internal details. | Log the exception and return a generic 500 message. |
| TransactionService.cs | 47 | The two balance UPDATEs plus the INSERT in `Transfer` run without a database transaction, so partial failure corrupts balances. | Wrap all writes in a `SqlTransaction`. |
| TransactionService.cs | 42 | The balance check and the balance update are separate statements, creating a TOCTOU race that allows overdrafts under concurrency. | Use an atomic conditional UPDATE or serializable transaction with locking. |
| TransactionService.cs | 52 | The notification email is sent after the DB writes commit; if all retries fail the caller gets an error although the transfer succeeded. | Queue notifications out-of-band and never fail the committed transfer on email errors. |
| EmailService.cs | 75 | `SendWelcomeEmail` swallows every exception with only a `Console.WriteLine`. | Log via `ILogger` and surface the failure appropriately. |
| EmailService.cs | 56 | Retry failures in `SendTransferNotification` are reported via `Console.WriteLine` instead of the logging infrastructure. | Inject and use `ILogger<EmailService>`. |
| AuthController.cs | 19 | The login endpoint has no rate limiting or account lockout, enabling unlimited brute-force attempts. | Add rate limiting and temporary account lockout. |
| UserController.cs | 22 | `GetUser` does not handle the `ArgumentException` thrown by `GetUserById`, producing an unhandled 500. | Catch it and return `BadRequest`. |
| TransactionController.cs | 51 | `Refund` catches only `NotImplementedException`; any other exception becomes an unhandled 500. | Add general exception handling with logging. |
| Program.cs | 34 | There is no global exception-handling middleware, so unhandled exceptions fall through to the developer exception page. | Add `UseExceptionHandler` for non-development environments. |

## 4. Resource Leaks

| File | Line | Issue | Fix |
|---|---|---|---|
| DatabaseHelper.cs | 19 | `GetOpenConnection` hands an open connection to callers with no disposal contract. | Encapsulate connection lifetime inside each helper with `using`. |
| DatabaseHelper.cs | 28 | `ExecuteQuery` never closes or disposes the connection it opens. | Wrap the connection in `using`. |
| DatabaseHelper.cs | 30 | `ExecuteQuery` never disposes the `SqlCommand` or `SqlDataAdapter`. | Wrap both in `using`. |
| DatabaseHelper.cs | 52 | `ExecuteNonQuery` closes the connection only on the success path; an exception leaks the connection. | Use `using`/try-finally. |
| DatabaseHelper.cs | 53 | `ExecuteNonQuery` never disposes the `SqlCommand`. | Wrap the command in `using`. |
| DatabaseHelper.cs | 44 | `ExecuteQuerySafe` never disposes the `SqlDataAdapter`. | Wrap the adapter in `using`. |
| DatabaseHelper.cs | 74 | `ExecuteQueryWithParams` never disposes the `SqlDataAdapter`. | Wrap the adapter in `using`. |
| AuthService.cs | 34 | `Login`'s `SqlConnection` is never closed or disposed on any path. | Wrap in `using`. |
| AuthService.cs | 37 | `Login`'s `SqlCommand` is never disposed. | Wrap in `using`. |
| AuthService.cs | 38 | `Login`'s `SqlDataReader` is never closed, keeping the connection busy. | Wrap in `using`. |
| EmailService.cs | 16 | `SmtpClient` is held as an instance field: it is not thread-safe, its socket is never released, and it is never disposed. | Create it per send inside `using`, or use MailKit. |
| EmailService.cs | 39 | `SendTransferNotification` never disposes its `MailMessage`. | Wrap the message in `using`. |
| EmailService.cs | 69 | `SendWelcomeEmail` never disposes its `MailMessage`. | Wrap the message in `using`. |
| EmailService.cs | 89 | `SendWelcomeEmailHtml` never disposes its `MailMessage`. | Wrap the message in `using`. |

## 5. Null Reference Risks

| File | Line | Issue | Fix |
|---|---|---|---|
| Program.cs | 28 | `jwtSecret` may be null and is passed to `Encoding.UTF8.GetBytes` via `!`, which throws `ArgumentNullException`. | Validate the secret at startup and fail fast. |
| AuthService.cs | 70 | `_config["Jwt:SecretKey"]!` is passed to `GetBytes` with a null-forgiving operator and no null check. | Validate the configuration value before use. |
| AuthService.cs | 34 | `GetConnectionString("DefaultConnection")` can return null, and `new SqlConnection(null)` throws. | Null-check the connection string or fail fast. |
| TransactionService.cs | 36 | `fromUserTable.Rows[0]` is accessed without checking `Rows.Count`, throwing `IndexOutOfRangeException` for a missing sender. | Check `Rows.Count > 0` first. |
| TransactionService.cs | 37 | `toUserTable.Rows[0]` is accessed without checking `Rows.Count`, throwing for a missing recipient. | Check `Rows.Count > 0` first. |
| TransactionService.cs | 83 | `IsWithinDailyLimit` reads `Rows[0]` without a count check (low risk since COUNT always returns a row, but the pattern is unsafe). | Add a count check defensively. |
| TransactionController.cs | 27 | `int.Parse(userIdClaim!)` throws if the `NameIdentifier` claim is missing or malformed. | Null-check the claim and return 401/400 on failure. |
| TransactionController.cs | 41 | `Deposit` repeats the unguarded `int.Parse(userIdClaim!)` pattern. | Null-check the claim and handle parse failure. |
| StringHelper.cs | 13 | `IsValidEmail` dereferences `email.Length` before any null check. | Add a null guard. |
| StringHelper.cs | 22 | `IsValidUsername` dereferences `username.Length` before any null check. | Add a null guard. |
| StringHelper.cs | 45 | `MaskAccountNumber` dereferences `accountNumber.Length` before any null check. | Add a null guard. |
| StringHelper.cs | 56 | `ObfuscateAccount` uses `account[^4..]`, which throws on null or strings shorter than 4 characters. | Guard for null and short input. |
| EmailService.cs | 22 | `_config["Email:SmtpHost"]` may be null and is passed straight to the `SmtpClient` constructor. | Validate the host at startup. |
| EmailService.cs | 65 | `SendWelcomeEmail` calls `username.ToUpper()` without a null check. | Add a null guard. |
| AuthController.cs | 22 | `LoginRequest` is used without validation, so an explicit JSON `null` username/password reaches `Encoding.UTF8.GetBytes(null)` and throws. | Validate the bound model before use. |
| UserService.cs | 115 | `MapRowToUser` casts row values without `DBNull` checks, risking `InvalidCastException` on nullable columns. | Handle `DBNull` for each column. |
| AuthService.cs | 44 | `Login` casts reader columns without `DBNull` checks, risking `InvalidCastException` on NULL data. | Handle `DBNull` for each column. |
| UserController.cs | 72 | The `query` parameter can arrive null and is used without a null/empty check. | Validate for null/empty and return 400. |

## 6. Dead Code

Method inventory and call-site search across all files: `AuthController.Login` (routed endpoint, used); `TransactionController.Transfer/Deposit/Refund` (endpoints, used); `UserController.GetUser/GetUsers/UpdateUser/DeleteUser/SearchUsers/GetAuditLog` (endpoints, used); `DatabaseHelper.GetOpenConnection` (called by `ExecuteQuery`, `ExecuteNonQuery`); `DatabaseHelper.ExecuteQuery` (called by `UserService.SearchUsers`); `DatabaseHelper.ExecuteQuerySafe` (called by `UserService`, `TransactionService`); `DatabaseHelper.ExecuteNonQuery` (called by `UserService`, `TransactionService`); `DatabaseHelper.TableExists` (no callers); `DatabaseHelper.ExecuteQueryWithParams` (no callers); all eight `StringHelper` methods (no callers anywhere); `AuthService.Login` (called by `AuthController`); `AuthService.HashPasswordMd5` (called by `Login`); `AuthService.GenerateJwtToken` (called by `AuthController`); `AuthService.HashPasswordSha1` (no callers); `AuthService.ValidateToken` (no callers); `EmailService.SendTransferNotification` (called by `TransactionService.Transfer`); `EmailService.SendWelcomeEmail` (no callers); `EmailService.BuildHtmlTemplate` (only called by dead `SendWelcomeEmailHtml`); `EmailService.SendWelcomeEmailHtml` (no callers); `TransactionService.Transfer/Deposit` (called by controller); `TransactionService.IsWithinDailyLimit` (no callers); `TransactionService.RecordTransaction` (called by `Transfer`/`Deposit`); `TransactionService.FormatCurrency` (no callers); `TransactionService.RefundTransaction` (called by controller but throws `NotImplementedException`); `UserService.GetUserById/UpdateUser/DeleteUser/GetUsersPage/GetAuditReport/SearchUsers` (called by controller); `UserService.MapRowToUser` (internal callers).

| File | Line | Issue | Fix |
|---|---|---|---|
| DatabaseHelper.cs | 59 | `TableExists` has no callers anywhere in the codebase. | Delete the method. |
| DatabaseHelper.cs | 67 | `ExecuteQueryWithParams` is marked `[Obsolete]` and has no callers. | Delete the method. |
| StringHelper.cs | 11 | `IsValidEmail` has no callers, so email validation never actually runs. | Delete it or wire it into `UpdateUser` validation. |
| StringHelper.cs | 20 | `IsValidUsername` has no callers. | Delete it or wire it into `UpdateUser` validation. |
| StringHelper.cs | 29 | `JoinWithSeparator` has no callers. | Delete it. |
| StringHelper.cs | 38 | `JoinWithSeparatorFixed` is a fixed duplicate of `JoinWithSeparator` and also has no callers. | Delete it (and its broken twin). |
| StringHelper.cs | 43 | `MaskAccountNumber` has no callers. | Delete it or use it where account numbers are displayed. |
| StringHelper.cs | 54 | `ObfuscateAccount` is a second, inconsistent implementation of masking with no callers. | Delete it. |
| StringHelper.cs | 59 | `ToTitleCase` has no callers. | Delete it. |
| StringHelper.cs | 65 | `IsBlank` has no callers. | Delete it. |
| AuthService.cs | 91 | `HashPasswordSha1` has no callers. | Delete the method. |
| AuthService.cs | 98 | `ValidateToken` has no callers. | Delete the method. |
| AuthService.cs | 105 | The JWT-reading code after the unconditional `return true` in `ValidateToken` is unreachable. | Remove the unreachable block. |
| EmailService.cs | 63 | `SendWelcomeEmail` has no callers, so welcome emails are never sent. | Delete it or call it from a registration flow. |
| EmailService.cs | 86 | `SendWelcomeEmailHtml` has no callers. | Delete it (this also makes `BuildHtmlTemplate` dead). |
| TransactionService.cs | 77 | `IsWithinDailyLimit` has no callers, leaving the daily limit feature dead. | Call it from `Transfer`/`Deposit` or delete it. |
| TransactionService.cs | 94 | `FormatCurrency` has no callers. | Delete the method. |
| TransactionService.cs | 99 | `RefundTransaction` throws `NotImplementedException` in shipped, non-stub code behind a live endpoint. | Implement it or remove the endpoint until ready. |
| UserService.cs | 11 | `_requestCount` is incremented in `GetUserById` and `DeleteUser` but never read. | Delete the field and its increments. |

## 7. Magic Strings and Numbers

| File | Line | Issue | Fix |
|---|---|---|---|
| TransactionService.cs | 65 | The deposit cap `1000000` is an inline magic number. | Extract a named constant or config value. |
| TransactionService.cs | 68 | The interest rate `0.05m` is an inline magic number (with a suspicious `* 1`). | Extract a named constant with the correct rate. |
| UserService.cs | 70 | The page-size cap `50` is an inline magic number. | Extract a named constant. |
| UserService.cs | 22 | The maximum user ID `1000000` is an inline magic number. | Extract a named constant. |
| UserService.cs | 42 | The maximum user ID `1000000` is repeated inline in `UpdateUser`. | Reuse the shared constant. |
| UserService.cs | 56 | The maximum user ID `1000000` is repeated inline in `DeleteUser`. | Reuse the shared constant. |
| AuthService.cs | 84 | The token lifetime `AddDays(30)` is an inline magic number. | Move to configuration or a named constant. |
| AuthService.cs | 53 | The literals `"admin"` and `"SuperAdmin"` are hardcoded role/username strings. | Remove with the backdoor; otherwise use constants/roles config. |
| EmailService.cs | 40 | The sender address `"notifications@company.com"` is hardcoded. | Move to configuration. |
| EmailService.cs | 69 | The sender address `"notifications@company.com"` is repeated. | Reference a single config value. |
| EmailService.cs | 89 | The sender address `"notifications@company.com"` is repeated a third time. | Reference a single config value. |
| EmailService.cs | 67 | `"support@company.com"` is hardcoded inside the email body. | Move to configuration. |
| EmailService.cs | 24 | The default SMTP port `"25"` is a hardcoded string literal. | Use a named constant. |
| EmailService.cs | 29 | `EnableSsl = false` is a hardcoded value that belongs in configuration. | Read from configuration. |
| StringHelper.cs | 13 | The email length limit `254` is an inline magic number. | Extract a named constant. |
| StringHelper.cs | 22 | The username length limits `3` and `20` are inline magic numbers. | Extract named constants. |
| StringHelper.cs | 45 | The visible-digits count `4` is an inline magic number. | Extract a named constant. |
| StringHelper.cs | 56 | The visible-digits count `4` is repeated inline. | Reuse the shared constant. |
| TransactionService.cs | 90 | The status literal `'Completed'` is hardcoded inside the INSERT. | Use a constant or enum mapped to a string. |
| TransactionService.cs | 50 | The transaction type `"Transfer"` is a hardcoded string literal. | Use a constant or enum. |
| TransactionService.cs | 73 | The transaction type `"Deposit"` is a hardcoded string literal. | Use a constant or enum. |
| Program.cs | 16 | The config key `"Jwt:SecretKey"` is repeated here and in `AuthService` line 70. | Centralize via a strongly-typed options class. |
| DatabaseHelper.cs | 16 | The fallback connection string embeds magic server/database/credential literals. | Remove the fallback entirely. |

## 8. Anti-patterns and Code Quality

| File | Line | Issue | Fix |
|---|---|---|---|
| StringHelper.cs | 31 | `JoinWithSeparator` concatenates strings in a loop, which is O(n²). | Use `string.Join` or `StringBuilder`. |
| UserService.cs | 87 | `GetAuditReport` concatenates strings in a loop, which is O(n²). | Use `StringBuilder` or `string.Join`. |
| StringHelper.cs | 16 | `IsValidEmail` constructs a `new Regex` on every call. | Use a `static readonly` regex or `[GeneratedRegex]`. |
| StringHelper.cs | 25 | `IsValidUsername` constructs a `new Regex` on every call. | Use a `static readonly` regex or `[GeneratedRegex]`. |
| UserService.cs | 10 | `_auditLog` is shared mutable static state accessed from multiple threads without synchronization, and it grows without bound. | Use a thread-safe, bounded store or a proper audit table. |
| UserService.cs | 11 | `_requestCount` is shared mutable static state without synchronization. | Remove it or use `Interlocked`. |
| StringHelper.cs | 65 | `IsBlank` reimplements `string.IsNullOrWhiteSpace`. | Delete it and use the BCL method. |
| DatabaseHelper.cs | 19 | `GetOpenConnection` is a helper designed to leak resource ownership to callers with no documented contract. | Keep connection lifetimes internal to the helper. |
| UserService.cs | 20 | `GetUserById` repeats the same ID-range validation block as `UpdateUser` and `DeleteUser`. | Extract a shared `ValidateUserId` method. |
| UserService.cs | 40 | `UpdateUser` repeats the same ID-range validation block. | Extract a shared `ValidateUserId` method. |
| UserService.cs | 54 | `DeleteUser` repeats the same ID-range validation block. | Extract a shared `ValidateUserId` method. |
| TransactionController.cs | 26 | `Transfer` duplicates the claim-extraction-and-parse block also found in `Deposit`. | Extract a `GetUserIdFromClaims` helper. |
| TransactionController.cs | 40 | `Deposit` duplicates the claim-extraction-and-parse block. | Extract a `GetUserIdFromClaims` helper. |
| AuthService.cs | 42 | `Login` hand-maps a data row to `User`, duplicating `UserService.MapRowToUser`. | Extract a shared row mapper. |
| EmailService.cs | 56 | `SendTransferNotification` reports failures via `Console.WriteLine` instead of `ILogger`. | Inject `ILogger<EmailService>`. |
| EmailService.cs | 77 | `SendWelcomeEmail` reports failures via `Console.WriteLine` instead of `ILogger`. | Inject `ILogger<EmailService>`. |
| TransactionService.cs | 23 | `Transfer` mixes five responsibilities — input validation, eligibility checks, balance math, persistence, and email notification. | Split into `ValidateTransfer`, `ApplyBalances`, and `NotifySender` helpers. |
| AuthService.cs | 28 | `Login` mixes password hashing, SQL construction, connection management, row mapping, and backdoor logic. | Split into `VerifyCredentials` and `MapUser` helpers (and delete the backdoor). |
| UserService.cs | 95 | `SearchUsers` mixes SQL building, execution, mapping, and exception swallowing in one body. | Extract query building and mapping into named helpers. |
| EmailService.cs | 34 | `SendTransferNotification` mixes message construction, retry orchestration, and logging. | Extract a `SendWithRetry` helper. |
| EmailService.cs | 46 | The retry loop retries immediately with no backoff delay between attempts. | Add exponential backoff between retries. |
| UserService.cs | 28 | `GetUserById` uses `SELECT *`, over-fetching columns (including the password hash) and coupling code to schema. | Select only needed columns explicitly. |
| UserService.cs | 75 | `GetUsersPage` uses `SELECT *`, over-fetching the password hash for every listed user. | Select only needed columns explicitly. |
| UserService.cs | 99 | `SearchUsers` uses `SELECT *` via `ExecuteQuery`. | Select only needed columns explicitly. |
| TransactionService.cs | 29 | `Transfer`'s sender lookup uses `SELECT *`. | Select only needed columns explicitly. |
| TransactionService.cs | 33 | `Transfer`'s recipient lookup uses `SELECT *`. | Select only needed columns explicitly. |
| AuthService.cs | 32 | `Login` uses `SELECT *`, pulling the password hash into the reader unnecessarily. | Select only needed columns explicitly. |
| Program.cs | 10 | All services are registered and injected as concrete classes with no interfaces, hindering testability. | Introduce interfaces for `AuthService`, `UserService`, `TransactionService`, and `EmailService`. |

## 9. Configuration Issues

| File | Line | Issue | Fix |
|---|---|---|---|
| Program.cs | 34 | `UseDeveloperExceptionPage()` is called unconditionally regardless of environment. | Guard with `app.Environment.IsDevelopment()`. |
| Program.cs | 24 | `ValidateLifetime = false` is set on JWT validation. | Set it to `true`. |
| Program.cs | 36 | HTTPS redirection is commented out. | Uncomment `app.UseHttpsRedirection()`. |
| Program.cs | 38 | CORS is overly permissive with `AllowAnyOrigin().AllowAnyMethod().AllowAnyHeader()`. | Restrict origins, methods, and headers explicitly. |
| appsettings.json | 18 | The default log level is `Debug`, which is noisy and leaky for production. | Set to `Information` or `Warning`. |
| appsettings.json | 19 | The `Microsoft` namespace logs at `Debug`. | Set to `Warning`. |
| appsettings.json | 20 | The `System` namespace logs at `Debug`. | Set to `Warning`. |
| appsettings.json | 12 | SMTP is configured on plaintext port 25 with no transport security. | Use port 587 with STARTTLS. |
| Solution | — | No `appsettings.Production.json` (or any environment-specific override file) exists. | Add environment-specific config files and keep secrets out of the base file. |
| SampleBankingApp.csproj | 14 | `System.Data.SqlClient` 4.8.6 is deprecated and no longer maintained. | Migrate to `Microsoft.Data.SqlClient` at the latest patched version. |
| SampleBankingApp.csproj | 15 | `Newtonsoft.Json` 12.0.3 has known high-severity advisories (fixed in 13.0.1) and appears unused by any source file. | Remove the package or upgrade to ≥ 13.0.1. |
| SampleBankingApp.csproj | 16 | `System.IdentityModel.Tokens.Jwt` 7.0.0 is outdated and version-mismatched with `JwtBearer` 8.0.0. | Align both packages to the latest 8.x patch. |

## 10. Missing Unit Tests

No test project exists anywhere in the repository; the following tests are the most critical to add first.

| File | Line | Issue | Fix |
|---|---|---|---|
| Solution | — | No test project exists at all, so every financial and auth path is unverified. | Add an `SampleBankingApp.Tests` project with xUnit and mocked `DatabaseHelper`/`EmailService`. |
| TransactionService.cs | 42 | No test covers the boundary where the balance covers `amount` but not `amount + fee`. | Add a test asserting rejection when `balance < amount + fee`. |
| TransactionService.cs | 23 | No test covers self-transfer (`fromUserId == toUserId`). | Add a test asserting self-transfers are rejected. |
| TransactionService.cs | 25 | No test covers zero and negative transfer amounts. | Add boundary tests for `amount = 0` and `amount < 0`. |
| TransactionService.cs | 39 | No test verifies fee calculation and rounding at 2 decimal places. | Add tests for known fee amounts including rounding edge cases. |
| TransactionService.cs | 63 | No test covers deposit boundaries at 0, 1,000,000, and 1,000,000.01. | Add boundary tests for the deposit cap. |
| TransactionService.cs | 68 | No test verifies the interest bonus calculation. | Add tests asserting the credited amount equals principal plus the specified interest. |
| UserService.cs | 72 | No test would catch the pagination off-by-one (page 1 must return the first rows). | Add tests asserting page 1 returns rows 1–pageSize. |
| UserService.cs | 70 | No test covers the pageSize cap of 50 or invalid page/pageSize values. | Add tests for clamping and invalid inputs. |
| UserService.cs | 20 | No test covers the ID-range boundaries (0, 1, 1000000, 1000001). | Add boundary tests for the validation. |
| AuthService.cs | 28 | No tests cover login success, failure, and SQL-injection payloads in the username field. | Add auth tests including injection-string inputs. |
| AuthService.cs | 68 | No test verifies JWT claims (Id, Name, Role) or expiry. | Add token-content tests. |
| StringHelper.cs | 11 | No tests cover email validation boundaries (254/255 chars, null, malformed). | Add boundary tests if the method is kept. |
| StringHelper.cs | 20 | No tests cover username length boundaries (2, 3, 20, 21). | Add boundary tests if the method is kept. |
| EmailService.cs | 34 | No test covers the retry loop exhausting after 3 failures and rethrowing. | Add tests with a mocked/failing SMTP send. |
| DatabaseHelper.cs | 36 | No tests verify parameterized queries behave correctly versus the raw-SQL helpers. | Add integration tests for `ExecuteQuerySafe` and `ExecuteNonQuery`. |