# Code Review Report — Branch `main` (commit 6ce8065)

---

## 1. Security Vulnerabilities

| File | Line | Issue | Fix |
|---|---|---|---|
| SampleBankingApp/Services/AuthService.cs | 32 | `Login` builds SQL by interpolating `username` and `hashedPassword` directly into the query string, enabling SQL injection. | Use parameterized queries via `ExecuteQuerySafe` or `SqlCommand.Parameters`. |
| SampleBankingApp/Services/UserService.cs | 47 | `UpdateUser` interpolates `email` and `username` into an UPDATE statement, enabling SQL injection. | Parameterize the UPDATE statement. |
| SampleBankingApp/Services/UserService.cs | 61 | `DeleteUser` interpolates `id` into a DELETE statement (lower risk since `id` is `int`, but still a bad pattern). | Parameterize the DELETE statement. |
| SampleBankingApp/Services/UserService.cs | 99 | `SearchUsers` interpolates `query` into a `LIKE '%{query}%'` clause, enabling SQL injection. | Parameterize the LIKE pattern. |
| SampleBankingApp/Services/TransactionService.cs | 47 | `Transfer` interpolates `newFromBalance` and `fromUserId` into an UPDATE statement. | Parameterize the UPDATE statement. |
| SampleBankingApp/Services/TransactionService.cs | 48 | `Transfer` interpolates `newToBalance` and `toUserId` into an UPDATE statement. | Parameterize the UPDATE statement. |
| SampleBankingApp/Services/TransactionService.cs | 71 | `Deposit` interpolates `amount + interestBonus` and `userId` into an UPDATE statement. | Parameterize the UPDATE statement. |
| SampleBankingApp/Services/TransactionService.cs | 89-91 | `RecordTransaction` interpolates `fromId`, `toId`, `amount`, `type`, and `description` into an INSERT statement, enabling SQL injection via `description`. | Parameterize the INSERT statement. |
| SampleBankingApp/Data/DatabaseHelper.cs | 29 | `ExecuteQuery` accepts raw `tableName` and `whereClause` and interpolates them into SQL, enabling SQL injection for any caller. | Remove this method or restrict it to a whitelist of table names and require parameters. |
| SampleBankingApp/Data/DatabaseHelper.cs | 50 | `ExecuteNonQuery` accepts a raw SQL string with no parameters, encouraging interpolation at call sites. | Add an overload that accepts parameters, or deprecate this method. |
| SampleBankingApp/Services/AuthService.cs | 17 | Hardcoded backdoor password `AdminBypassPassword = "SuperAdmin2024"` allows bypassing database authentication entirely. | Remove the backdoor entirely. |
| SampleBankingApp/Services/AuthService.cs | 53 | `Login` grants `SuperAdmin` role to any caller who supplies the hardcoded bypass credentials, bypassing all DB checks. | Remove the bypass branch. |
| SampleBankingApp/appsettings.json | 3 | Production database connection string with `sa` credentials and password `Admin1234!` committed to source control. | Move secrets to environment variables or a secret manager; use a least-privilege DB account. |
| SampleBankingApp/appsettings.json | 6 | JWT `SecretKey` is the weak literal `"mysecretkey"` committed to source control. | Use a strong (≥256-bit) secret from a secret manager, never committed. |
| SampleBankingApp/appsettings.json | 14 | SMTP password `EmailPass99` committed to source control. | Move to environment variables or a secret manager. |
| SampleBankingApp/Data/DatabaseHelper.cs | 16 | Fallback connection string hardcodes `sa` credentials `Password=Admin1234!` in source code. | Remove the fallback or use a non-privileged placeholder. |
| SampleBankingApp/Services/AuthService.cs | 61-66 | `HashPasswordMd5` uses MD5, a broken and unsalted hash, for password storage. | Use PBKDF2, bcrypt, or Argon2 with a per-user salt. |
| SampleBankingApp/Services/AuthService.cs | 91-96 | `HashPasswordSha1` uses SHA1, a broken hash, for password storage. | Use a modern password hashing algorithm. |
| SampleBankingApp/Program.cs | 24 | `ValidateLifetime = false` means expired JWTs are accepted indefinitely. | Set `ValidateLifetime = true` and configure `ClockSkew`. |
| SampleBankingApp/Program.cs | 34 | `UseDeveloperExceptionPage()` is called unconditionally, leaking stack traces in production. | Guard with `if (app.Environment.IsDevelopment())`. |
| SampleBankingApp/Program.cs | 36 | `UseHttpsRedirection()` is commented out, allowing plaintext traffic. | Uncomment and enforce HTTPS redirection. |
| SampleBankingApp/Program.cs | 38 | CORS policy uses `AllowAnyOrigin` with `AllowAnyMethod` and `AllowAnyHeader`, allowing any site to call the API. | Restrict to known origins, methods, and headers. |
| SampleBankingApp/Controllers/UserController.cs | 21-29 | `GetUser` has no ownership check — any authenticated user can read any other user's profile including balance. | Verify the requested `id` matches the caller's `NameIdentifier` claim or require an admin role. |
| SampleBankingApp/Controllers/UserController.cs | 38-54 | `UpdateUser` has no ownership or role check — any authenticated user can modify any other user's email and username. | Verify ownership or require an admin role. |
| SampleBankingApp/Controllers/UserController.cs | 56-69 | `DeleteUser` has no ownership or role check — any authenticated user can delete any account. | Require an admin role. |
| SampleBankingApp/Controllers/UserController.cs | 78-82 | `GetAuditLog` is available to any authenticated user with no role restriction. | Require an admin role via `[Authorize(Roles = "Admin")]`. |
| SampleBankingApp/Controllers/TransactionController.cs | 48-60 | `Refund` endpoint has no ownership check — any authenticated user can attempt to refund any transaction. | Verify the transaction belongs to the caller or require an admin role. |
| SampleBankingApp/Controllers/AuthController.cs | 19-31 | `Login` endpoint has no rate limiting or account lockout, enabling brute-force attacks. | Add rate limiting or account lockout after N failed attempts. |
| SampleBankingApp/Controllers/AuthController.cs | 26 | Failed-login response distinguishes "username not found" from "wrong password", enabling username enumeration. | Return a generic "Invalid credentials" message. |
| SampleBankingApp/Services/EmailService.cs | 29 | `EnableSsl = false` sends SMTP credentials and email content in plaintext. | Set `EnableSsl = true` (or use STARTTLS). |
| SampleBankingApp/SampleBankingApp.csproj | 8-9 | `DebugSymbols` and `DebugType` are set to `true`/`full` unconditionally, shipping debug symbols in release builds. | Move these to a `Debug` build configuration only. |
| SampleBankingApp/Services/AuthService.cs | 84 | JWT token expiry is set to 30 days, an excessively long lifetime for a banking application. | Reduce to a short lifetime (e.g. 15–60 minutes) with refresh tokens. |

---

## 2. Logic Errors

| File | Line | Issue | Fix |
|---|---|---|---|
| SampleBankingApp/Services/TransactionService.cs | 42 | `Transfer` checks `fromBalance >= amount` but then deducts `amount + fee`, which can drive the balance negative. | Check `fromBalance >= totalDebit` instead. |
| SampleBankingApp/Services/TransactionService.cs | 25 | `Transfer` rejects only `amount < 0`, allowing a zero-amount transfer that still records a transaction and sends an email. | Change to `amount <= 0`. |
| SampleBankingApp/Services/TransactionService.cs | 23 | `Transfer` has no self-transfer check — `fromUserId == toUserId` produces a net loss of the fee with no error. | Add `if (fromUserId == toUserId) return (false, "Cannot transfer to yourself");`. |
| SampleBankingApp/Services/TransactionService.cs | 36 | `Transfer` accesses `fromUserTable.Rows[0]` without checking `Rows.Count > 0`, throwing if the user does not exist. | Check `Rows.Count` before indexing and return a friendly error. |
| SampleBankingApp/Services/TransactionService.cs | 37 | `Transfer` accesses `toUserTable.Rows[0]` without checking `Rows.Count > 0`, throwing if the recipient does not exist. | Check `Rows.Count` before indexing and return a friendly error. |
| SampleBankingApp/Services/TransactionService.cs | 68 | `Deposit` applies a 5% interest bonus (`0.05m`) on every deposit, which appears to be a wrong rate (likely intended 0.5% or 1%). | Confirm the intended rate and correct the constant. |
| SampleBankingApp/Services/TransactionService.cs | 77-85 | `IsWithinDailyLimit` is defined but never called, so the `MaxTransactionsPerDay` limit is never enforced. | Call `IsWithinDailyLimit` at the start of `Transfer`. |
| SampleBankingApp/Services/UserService.cs | 72 | `GetUsersPage` computes `skip = page * pageSize` instead of `(page - 1) * pageSize`, so page 1 skips the first `pageSize` records. | Change to `int skip = (page - 1) * pageSize;`. |
| SampleBankingApp/Services/UserService.cs | 70 | `GetUsersPage` clamps `pageSize` above 50 but never validates `page >= 1` or `pageSize >= 1`, allowing page 0 or negative values. | Add lower-bound validation for both `page` and `pageSize`. |
| SampleBankingApp/Services/TransactionService.cs | 65 | `Deposit` allows `amount == 0` to be rejected but the check `amount <= 0` is correct; however there is no upper-bound check on `Transfer` amount. | Add a maximum transfer amount validation. |
| SampleBankingApp/Services/AuthService.cs | 53-56 | Bypass login returns a `User` with `Id = 0`, which will cause `int.Parse` of `NameIdentifier` to yield 0 and break all subsequent ownership checks. | Remove the bypass or assign a real user ID. |

---

## 3. Error Handling

| File | Line | Issue | Fix |
|---|---|---|---|
| SampleBankingApp/Services/UserService.cs | 105-108 | `SearchUsers` catches broad `Exception` and returns an empty list, so callers cannot distinguish an error from no results. | Log the exception and rethrow, or return a result type that includes error information. |
| SampleBankingApp/Controllers/UserController.cs | 50-53 | `UpdateUser` catches broad `Exception` and returns `ex.Message` directly to the HTTP client, leaking internals. | Log the exception and return a generic 500 message. |
| SampleBankingApp/Controllers/UserController.cs | 46-49 | `UpdateUser` returns `ex.Message` for `ArgumentException`, which may contain internal details. | Return a sanitized validation message. |
| SampleBankingApp/Services/TransactionService.cs | 47-50 | `Transfer` performs two `UPDATE` statements plus an `INSERT` with no database transaction, so a failure between writes leaves balances inconsistent. | Wrap all writes in a `SqlTransaction` and commit/rollback atomically. |
| SampleBankingApp/Services/TransactionService.cs | 70-73 | `Deposit` performs an `UPDATE` and an `INSERT` with no transaction, so a failure after the balance update leaves no transaction record. | Wrap both writes in a `SqlTransaction`. |
| SampleBankingApp/Services/TransactionService.cs | 52-55 | `SendTransferNotification` is called after the DB writes commit; if it throws, the transfer is recorded but the caller receives an error. | Send email asynchronously after returning, or catch and log email failures separately. |
| SampleBankingApp/Services/EmailService.cs | 58 | `SendTransferNotification` rethrows `SmtpException` after retries, which will propagate up through `Transfer` and surface as an unhandled 500 after the DB commit. | Catch and log the final failure instead of rethrowing, or move email sending to a background queue. |
| SampleBankingApp/Services/EmailService.cs | 75-78 | `SendWelcomeEmail` catches broad `Exception` and only writes to `Console.WriteLine`, silently swallowing the error. | Use `ILogger` and record the failure properly. |
| SampleBankingApp/Services/AuthService.cs | 34-38 | `Login` opens a `SqlConnection` and `SqlDataReader` with no `using` or `try/finally`, so any exception leaks both resources. | Wrap in `using` statements. |
| SampleBankingApp/Controllers/AuthController.cs | 19-31 | `Login` endpoint has no rate limiting or lockout mechanism for repeated failed attempts. | Add rate limiting middleware or an account lockout counter. |
| SampleBankingApp/Services/UserService.cs | 45 | `UpdateUser` writes to `_auditLog` before the DB update succeeds, so a failed update still appears in the audit log. | Move the audit log write after a successful DB operation. |
| SampleBankingApp/Services/UserService.cs | 64 | `DeleteUser` writes to `_auditLog` after the delete but there is no transaction tying the delete and audit entry together. | Use a transaction for both operations. |
| SampleBankingApp/Controllers/TransactionController.cs | 56-59 | `Refund` catches `NotImplementedException` and returns a 500 with a hardcoded message, masking the fact the feature is unimplemented. | Return 501 Not Implemented or remove the endpoint until implemented. |

---

## 4. Resource Leaks

| File | Line | Issue | Fix |
|---|---|---|---|
| SampleBankingApp/Services/AuthService.cs | 34-38 | `Login` creates a `SqlConnection` without `using`, so it is never disposed on any code path. | Wrap in `using var connection = ...`. |
| SampleBankingApp/Services/AuthService.cs | 38 | `Login` creates a `SqlDataReader` without `using`, so it is never disposed. | Wrap in `using var reader = ...`. |
| SampleBankingApp/Services/AuthService.cs | 37 | `Login` creates a `SqlCommand` without `using`, so it is never disposed. | Wrap in `using var command = ...`. |
| SampleBankingApp/Data/DatabaseHelper.cs | 28-33 | `ExecuteQuery` opens a connection via `GetOpenConnection()` but never closes or disposes it, leaking a connection on every call. | Wrap the connection in `using` or `try/finally`. |
| SampleBankingApp/Data/DatabaseHelper.cs | 30 | `ExecuteQuery` creates a `SqlCommand` without disposing it. | Wrap in `using`. |
| SampleBankingApp/Data/DatabaseHelper.cs | 30-32 | `ExecuteQuery` creates a `SqlDataAdapter` without disposing it. | Wrap in `using`. |
| SampleBankingApp/Data/DatabaseHelper.cs | 52-55 | `ExecuteNonQuery` calls `connection.Close()` but never disposes the connection or command; if `ExecuteNonQuery` throws, `Close()` is skipped. | Use `using` for both connection and command. |
| SampleBankingApp/Data/DatabaseHelper.cs | 53 | `ExecuteNonQuery` creates a `SqlCommand` without disposing it. | Wrap in `using`. |
| SampleBankingApp/Data/DatabaseHelper.cs | 44-46 | `ExecuteQuerySafe` creates a `SqlDataAdapter` without disposing it. | Wrap in `using`. |
| SampleBankingApp/Data/DatabaseHelper.cs | 74-76 | `ExecuteQueryWithParams` creates a `SqlDataAdapter` without disposing it. | Wrap in `using`. |
| SampleBankingApp/Services/EmailService.cs | 16 | `EmailService` holds `SmtpClient` as an instance field; `SmtpClient` is not thread-safe and the socket is never released. | Create `SmtpClient` per send call inside a `using`, or use `MailKit`. |
| SampleBankingApp/Services/EmailService.cs | 39-43 | `SendTransferNotification` creates a `MailMessage` without `using`, so it is never disposed even on the retry path. | Wrap in `using`. |
| SampleBankingApp/Services/EmailService.cs | 69 | `SendWelcomeEmail` creates a `MailMessage` without `using`, so it is never disposed. | Wrap in `using`. |
| SampleBankingApp/Services/EmailService.cs | 89 | `SendWelcomeEmailHtml` creates a `MailMessage` without `using`, so it is never disposed. | Wrap in `using`. |
| SampleBankingApp/Services/EmailService.cs | 18-32 | `EmailService` constructor creates `SmtpClient` but the class does not implement `IDisposable`, so the client is never disposed. | Implement `IDisposable` and dispose `_smtpClient`. |

---

## 5. Null Reference Risks

| File | Line | Issue | Fix |
|---|---|---|---|
| SampleBankingApp/Program.cs | 28 | `Encoding.UTF8.GetBytes(jwtSecret!)` will throw `ArgumentNullException` if `Jwt:SecretKey` is missing from configuration. | Validate `jwtSecret` is non-null and throw a clear configuration error at startup. |
| SampleBankingApp/Services/AuthService.cs | 70 | `Encoding.UTF8.GetBytes(_config["Jwt:SecretKey"]!)` will throw if the config key is absent. | Validate the config value before use. |
| SampleBankingApp/Controllers/TransactionController.cs | 27 | `int.Parse(userIdClaim!)` will throw `NullReferenceException` if the `NameIdentifier` claim is missing. | Use `int.TryParse` and return 401 on failure. |
| SampleBankingApp/Controllers/TransactionController.cs | 41 | `int.Parse(userIdClaim!)` in `Deposit` will throw if the claim is missing. | Use `int.TryParse` and return 401 on failure. |
| SampleBankingApp/Controllers/AuthController.cs | 22 | `request.Username` and `request.Password` are used without a null check on `request`; a malformed body could pass `null`. | Add `if (request == null) return BadRequest();` or rely on model validation attributes. |
| SampleBankingApp/Controllers/UserController.cs | 43 | `request.Email` and `request.Username` are used without a null check on `request` in `UpdateUser`. | Add a null guard or `[Required]` attributes on the model. |
| SampleBankingApp/Services/TransactionService.cs | 36 | `fromUserTable.Rows[0]` throws `IndexOutOfRangeException` if the sender does not exist. | Check `Rows.Count > 0` first. |
| SampleBankingApp/Services/TransactionService.cs | 37 | `toUserTable.Rows[0]` throws `IndexOutOfRangeException` if the recipient does not exist. | Check `Rows.Count > 0` first. |
| SampleBankingApp/Services/TransactionService.cs | 53 | `fromUserTable.Rows[0]["Email"]` is cast to `string` without checking for `DBNull`. | Check for `DBNull.Value` before casting. |
| SampleBankingApp/Services/TransactionService.cs | 55 | `toUserTable.Rows[0]["Username"]` is cast to `string` without checking for `DBNull`. | Check for `DBNull.Value` before casting. |
| SampleBankingApp/Services/EmailService.cs | 22 | `new SmtpClient(_config["Email:SmtpHost"])` will throw if `Email:SmtpHost` is null. | Validate the config value before constructing `SmtpClient`. |
| SampleBankingApp/Services/EmailService.cs | 26-27 | `_config["Email:Username"]` and `_config["Email:Password"]` may be null, passed into `NetworkCredential` which may accept null but produce auth failures silently. | Validate both values at startup. |
| SampleBankingApp/Helpers/StringHelper.cs | 13 | `IsValidEmail` calls `email.Length` before any null check, throwing `NullReferenceException` on null input. | Add `if (email == null) return false;` at the top. |
| SampleBankingApp/Helpers/StringHelper.cs | 22 | `IsValidUsername` calls `username.Length` before any null check. | Add a null guard. |
| SampleBankingApp/Helpers/StringHelper.cs | 45 | `MaskAccountNumber` calls `accountNumber.Length` before any null check. | Add a null guard. |
| SampleBankingApp/Helpers/StringHelper.cs | 56 | `ObfuscateAccount` uses `account[^4..]` which throws if `account` is null or shorter than 4 characters. | Add length and null checks. |
| SampleBankingApp/Services/UserService.cs | 99 | `SearchUsers` passes `query` into a LIKE clause; if `query` is null the SQL becomes `LIKE '%%'` matching everything unexpectedly. | Validate `query` is non-null and non-empty before querying. |
| SampleBankingApp/Controllers/UserController.cs | 74 | `SearchUsers` action passes `query` from `[FromQuery]` which can be null if the parameter is omitted. | Add `[Required]` or a null check. |

---

## 6. Dead Code

| File | Line | Issue | Fix |
|---|---|---|---|
| SampleBankingApp/Services/AuthService.cs | 91-96 | `HashPasswordSha1` is defined but never called anywhere in the codebase. | Remove the method. |
| SampleBankingApp/Services/AuthService.cs | 98-108 | `ValidateToken` contains unreachable code after `return true;` on line 103 — the actual validation logic on lines 105-107 can never execute. | Remove the premature `return true;` so the validation logic runs, or delete the method if unused. |
| SampleBankingApp/Services/TransactionService.cs | 77-85 | `IsWithinDailyLimit` is defined but never called from any method. | Call it in `Transfer` to enforce the daily limit, or remove it. |
| SampleBankingApp/Services/TransactionService.cs | 94-97 | `FormatCurrency` is defined but never called anywhere. | Remove the method or use it in response messages. |
| SampleBankingApp/Services/TransactionService.cs | 99-103 | `RefundTransaction` throws `NotImplementedException` in non-stub production code reachable via an HTTP endpoint. | Implement the method or remove the endpoint. |
| SampleBankingApp/Services/EmailService.cs | 81-84 | `BuildHtmlTemplate` is only called by `SendWelcomeEmailHtml`, which itself is never called from any controller or service. | Remove both `BuildHtmlTemplate` and `SendWelcomeEmailHtml`, or wire up the caller. |
| SampleBankingApp/Services/EmailService.cs | 86-92 | `SendWelcomeEmailHtml` is defined but never called from any controller or service. | Remove the method or add a caller. |
| SampleBankingApp/Helpers/StringHelper.cs | 38-41 | `JoinWithSeparatorFixed` is defined but never called anywhere; the broken `JoinWithSeparator` is the one that exists alongside it. | Remove `JoinWithSeparator` (broken) and rename `JoinWithSeparatorFixed` to `JoinWithSeparator`, or delete both if unused. |
| SampleBankingApp/Helpers/StringHelper.cs | 59-63 | `ToTitleCase` is defined but never called anywhere in the codebase. | Remove the method. |
| SampleBankingApp/Helpers/StringHelper.cs | 65-71 | `IsBlank` is defined but never called anywhere; it reimplements `string.IsNullOrWhiteSpace`. | Remove the method. |
| SampleBankingApp/Helpers/StringHelper.cs | 43-52 | `MaskAccountNumber` is defined but never called anywhere in the codebase. | Remove the method. |
| SampleBankingApp/Helpers/StringHelper.cs | 54-57 | `ObfuscateAccount` is defined but never called anywhere in the codebase. | Remove the method. |
| SampleBankingApp/Helpers/StringHelper.cs | 11-18 | `IsValidEmail` is defined but never called anywhere in the codebase. | Remove the method or use it in `UpdateUser` validation. |
| SampleBankingApp/Helpers/StringHelper.cs | 20-27 | `IsValidUsername` is defined but never called anywhere in the codebase. | Remove the method or use it in `UpdateUser` validation. |
| SampleBankingApp/Helpers/StringHelper.cs | 29-36 | `JoinWithSeparator` is defined but never called anywhere in the codebase. | Remove the method. |
| SampleBankingApp/Data/DatabaseHelper.cs | 67-78 | `ExecuteQueryWithParams` is marked `[Obsolete]` but still present with no callers. | Remove the obsolete method. |
| SampleBankingApp/Data/DatabaseHelper.cs | 59-65 | `TableExists` is defined but never called anywhere in the codebase. | Remove the method. |
| SampleBankingApp/Services/UserService.cs | 85-93 | `GetAuditReport` is called by `UserController.GetAuditLog`, but `_auditLog` is only written by `UpdateUser` and `DeleteUser` — the audit log is in-memory static state that resets on restart and is not thread-safe. | This is functional but fragile; consider persisting audit entries to the database. |

---

## 7. Magic Strings and Numbers

| File | Line | Issue | Fix |
|---|---|---|---|
| SampleBankingApp/Services/TransactionService.cs | 65 | Deposit cap `1000000` is an inline magic number with no named constant. | Extract to a `const decimal MaxDepositAmount = 1000000m;`. |
| SampleBankingApp/Services/TransactionService.cs | 68 | Interest rate `0.05m` is an inline magic number. | Extract to a named constant like `DepositInterestRate`. |
| SampleBankingApp/Services/UserService.cs | 22 | User ID upper bound `1000000` is an inline magic number repeated in three methods. | Extract to a `const int MaxUserId = 1000000;`. |
| SampleBankingApp/Services/UserService.cs | 42 | User ID upper bound `1000000` repeated in `UpdateUser`. | Use the shared constant. |
| SampleBankingApp/Services/UserService.cs | 56 | User ID upper bound `1000000` repeated in `DeleteUser`. | Use the shared constant. |
| SampleBankingApp/Services/UserService.cs | 70 | Page size cap `50` is an inline magic number. | Extract to a `const int MaxPageSize = 50;` or move to configuration. |
| SampleBankingApp/Controllers/UserController.cs | 32 | Default `pageSize = 20` is an inline magic number in the action signature. | Extract to a constant or configuration value. |
| SampleBankingApp/Services/AuthService.cs | 84 | JWT expiry `AddDays(30)` is an inline magic number. | Extract to a named constant or configuration key. |
| SampleBankingApp/Services/AuthService.cs | 53 | Username literal `"admin"` used for the backdoor check. | Remove with the backdoor, or extract to configuration if legitimately needed. |
| SampleBankingApp/Services/AuthService.cs | 55 | Role literal `"SuperAdmin"` is hardcoded. | Extract to a constant or configuration. |
| SampleBankingApp/Services/EmailService.cs | 40 | Sender address `"notifications@company.com"` is hardcoded and repeated on lines 40, 69, and 89. | Extract to a constant or configuration key. |
| SampleBankingApp/Services/EmailService.cs | 67 | Support address `"support@company.com"` is hardcoded in the email body. | Extract to configuration. |
| SampleBankingApp/Services/EmailService.cs | 24 | Default SMTP port fallback `"25"` is an inline magic number. | Extract to a named constant. |
| SampleBankingApp/Services/EmailService.cs | 29 | `EnableSsl = false` is a hardcoded boolean that should be configurable. | Move to `Email:EnableSsl` in configuration. |
| SampleBankingApp/Services/TransactionService.cs | 90 | Status literal `'Completed'` is hardcoded in the INSERT SQL. | Extract to a constant. |
| SampleBankingApp/Services/TransactionService.cs | 50 | Type literal `"Transfer"` is hardcoded. | Extract to a constant. |
| SampleBankingApp/Services/TransactionService.cs | 73 | Type literal `"Deposit"` is hardcoded. | Extract to a constant. |
| SampleBankingApp/Services/AuthService.cs | 17 | Backdoor password `"SuperAdmin2024"` is a hardcoded credential (also a security issue). | Remove entirely. |
| SampleBankingApp/Data/DatabaseHelper.cs | 16 | Fallback connection string with `sa` password is a hardcoded credential. | Remove the fallback. |

---

## 8. Anti-patterns and Code Quality

| File | Line | Issue | Fix |
|---|---|---|---|
| SampleBankingApp/Helpers/StringHelper.cs | 31-35 | `JoinWithSeparator` uses string concatenation inside a loop, producing O(n²) allocations. | Use `string.Join(separator, items)` — which `JoinWithSeparatorFixed` already does. |
| SampleBankingApp/Helpers/StringHelper.cs | 16 | `new Regex(...)` is constructed on every call to `IsValidEmail`, recompiling the pattern each time. | Make the regex `static readonly` with `RegexOptions.Compiled`. |
| SampleBankingApp/Helpers/StringHelper.cs | 25 | `new Regex(...)` is constructed on every call to `IsValidUsername`. | Make the regex `static readonly`. |
| SampleBankingApp/Helpers/StringHelper.cs | 65-71 | `IsBlank` reimplements `string.IsNullOrWhiteSpace` from the standard library. | Replace with `string.IsNullOrWhiteSpace(value)`. |
| SampleBankingApp/Services/UserService.cs | 87-92 | `GetAuditReport` uses string concatenation (`report += entry`) inside a loop, producing O(n²) allocations. | Use `StringBuilder` or `string.Join("\n", _auditLog)`. |
| SampleBankingApp/Services/UserService.cs | 10-11 | `_auditLog` and `_requestCount` are `static` mutable fields shared across all `UserService` instances with no synchronization, causing race conditions under concurrent requests. | Use `ConcurrentBag`/`ConcurrentQueue`, or make them instance fields, or use `Interlocked` for the counter. |
| SampleBankingApp/Services/UserService.cs | 25 | `_requestCount++` is a non-atomic increment on a shared static field, losing counts under concurrency. | Use `Interlocked.Increment(ref _requestCount)`. |
| SampleBankingApp/Services/UserService.cs | 59 | `_requestCount++` in `DeleteUser` is also a non-atomic increment on shared static state. | Use `Interlocked.Increment`. |
| SampleBankingApp/Services/UserService.cs | 40-43 | `UpdateUser` repeats the same `id <= 0` / `id > 1000000` validation block found in `GetUserById` and `DeleteUser`. | Extract to a shared `ValidateUserId(int id)` helper method. |
| SampleBankingApp/Services/UserService.cs | 54-57 | `DeleteUser` repeats the same ID validation block found in `GetUserById` and `UpdateUser`. | Extract to a shared `ValidateUserId` helper. |
| SampleBankingApp/Services/UserService.cs | 20-23 | `GetUserById` repeats the same ID validation block found in `UpdateUser` and `DeleteUser`. | Extract to a shared `ValidateUserId` helper. |
| SampleBankingApp/Services/TransactionService.cs | 23-61 | `Transfer` has at least four distinct responsibilities: input validation, balance lookup, balance mutation with fee calculation, and notification dispatch — it would be clearer split into `ValidateTransfer`, `GetBalances`, `ApplyBalances`, and `NotifyParties`. | Extract named private helpers for each responsibility. |
| SampleBankingApp/Services/EmailService.cs | 34-61 | `SendTransferNotification` mixes message construction, retry loop, and error logging in one method — separate `BuildTransferBody` from the retry/send logic. | Extract `BuildTransferBody` as a private helper. |
| SampleBankingApp/Services/EmailService.cs | 63-79 | `SendWelcomeEmail` mixes message construction and sending with error handling — extract body building to a helper. | Extract `BuildWelcomeBody`. |
| SampleBankingApp/Data/DatabaseHelper.cs | 19-24 | `GetOpenConnection` returns an open connection with no documented ownership contract — callers must dispose it but nothing enforces or documents this. | Add XML doc stating the caller owns the connection, or return a wrapper that enforces disposal. |
| SampleBankingApp/Services/AuthService.cs | 28-59 | `Login` mixes password hashing, SQL query construction, connection management, user mapping, and backdoor bypass logic in one method — at least five responsibilities. | Extract `FetchUserFromDb`, `MapReaderToUser`, and remove the bypass. |
| SampleBankingApp/Controllers/UserController.cs | 38-54 | `UpdateUser` action mixes input validation, service invocation, and three different error response formats. | Extract error mapping to a helper or use exception filters. |

---

## 9. Configuration Issues

| File | Line | Issue | Fix |
|---|---|---|---|
| SampleBankingApp/Program.cs | 34 | `UseDeveloperExceptionPage()` is called unconditionally, exposing stack traces in production. | Wrap in `if (app.Environment.IsDevelopment())`. |
| SampleBankingApp/Program.cs | 24 | `ValidateLifetime = false` disables JWT expiration checking entirely. | Set to `true` and configure an appropriate `ClockSkew`. |
| SampleBankingApp/Program.cs | 36 | `UseHttpsRedirection()` is commented out, allowing unencrypted HTTP traffic. | Uncomment the line. |
| SampleBankingApp/Program.cs | 38 | CORS uses `AllowAnyOrigin` + `AllowAnyMethod` + `AllowAnyHeader`, effectively disabling CORS protection. | Restrict to specific allowed origins from configuration. |
| SampleBankingApp/appsettings.json | 18-20 | Log levels are set to `Debug` for `Default`, `Microsoft`, and `System` namespaces, which is inappropriate for production. | Set `Default` to `Information` and `Microsoft`/`System` to `Warning` for production. |
| SampleBankingApp/appsettings.json | 3 | Production database connection string with `sa` credentials is committed to source with no `appsettings.Production.json` override. | Create `appsettings.Production.json` and use environment-specific secret storage. |
| SampleBankingApp/appsettings.json | 6 | JWT secret `"mysecretkey"` is far too short (11 bytes) for HMAC-SHA256 which requires ≥32 bytes, and is committed to source. | Use a ≥256-bit secret from a secret manager. |
| SampleBankingApp/appsettings.json | 12 | SMTP port is `25` (plaintext) with no TLS configuration. | Use port 587 with STARTTLS or port 465 with SSL. |
| SampleBankingApp/SampleBankingApp.csproj | 13 | `Microsoft.AspNetCore.Authentication.JwtBearer` pinned to `8.0.0` — early 8.0.x patches contain known fixes; should be updated to latest 8.0.x. | Update to the latest patch version. |
| SampleBankingApp/SampleBankingApp.csproj | 15 | `Newtonsoft.Json` `12.0.3` is outdated; versions before 13.0.1 are vulnerable to CVE-2021-24112 (DoS via deeply nested JSON). | Upgrade to `13.0.3` or later, or remove if unused. |
| SampleBankingApp/SampleBankingApp.csproj | 14 | `System.Data.SqlClient` `4.8.6` is in maintenance mode; `Microsoft.Data.SqlClient` is the actively supported package. | Migrate to `Microsoft.Data.SqlClient`. |
| SampleBankingApp/SampleBankingApp.csproj | 7 | `TreatWarningsAsErrors` is explicitly set to `false`, allowing warnings (including nullability warnings) to be ignored. | Set to `true` to catch issues at build time. |
| SampleBankingApp/SampleBankingApp.csproj | 8-9 | `DebugSymbols=true` and `DebugType=full` are set unconditionally, shipping PDBs in release builds. | Move to a `Debug`-only property group. |
| — | — | No `appsettings.Production.json` file exists to override development defaults for production deployment. | Create environment-specific configuration files. |

---

## 10. Missing Unit Tests

No test project exists in the repository. The following methods and scenarios are most critical to test:

| File | Line | Issue | Fix |
|---|---|---|---|
| SampleBankingApp/Services/TransactionService.cs | 23-61 | `Transfer` fee calculation and balance deduction have no tests — the `fromBalance >= amount` vs `totalDebit` bug would be caught by a test asserting the balance cannot go negative. | Add tests: transfer with exact balance, transfer with balance = amount + fee - 0.01, transfer with insufficient funds, self-transfer, zero amount, negative amount. |
| SampleBankingApp/Services/TransactionService.cs | 63-75 | `Deposit` interest bonus calculation (`0.05m`) has no tests verifying the correct rate or the upper-bound cap of 1,000,000. | Add tests: deposit at boundary (1,000,000), deposit of 0, deposit of -1, verify interest amount. |
| SampleBankingApp/Services/UserService.cs | 68-83 | `GetUsersPage` pagination offset bug (`page * pageSize` vs `(page-1) * pageSize`) has no tests. | Add tests: page 1 returns first N records, page 2 returns next N, page 0 behavior, pageSize > 50 clamping, pageSize = 0. |
| SampleBankingApp/Services/AuthService.cs | 28-59 | `Login` has no tests for SQL injection attempts, backdoor bypass behavior, inactive user rejection, or null/empty credentials. | Add tests: valid credentials, invalid password, SQL injection in username, backdoor credentials, inactive user. |
| SampleBankingApp/Services/AuthService.cs | 68-89 | `GenerateJwtToken` has no tests verifying claims, expiry, issuer, and audience are correctly set. | Add tests: token contains NameIdentifier/Name/Role claims, token expiry is 30 days, token validates against configured parameters. |
| SampleBankingApp/Services/AuthService.cs | 98-108 | `ValidateToken` always returns `true` for non-empty tokens due to unreachable code — no test would catch this because no test exists. | Add tests: valid token returns true, expired token returns false, empty token returns false, garbage token returns false. |
| SampleBankingApp/Services/UserService.cs | 38-50 | `UpdateUser` has no tests for SQL injection via email/username or for the ID range validation boundaries. | Add tests: valid update, ID = 0, ID = -1, ID = 1000001, SQL injection in email field. |
| SampleBankingApp/Services/UserService.cs | 52-66 | `DeleteUser` has no tests for ID validation boundaries or for deleting a non-existent user. | Add tests: valid delete, ID = 0, ID = 1000001, non-existent ID. |
| SampleBankingApp/Services/UserService.cs | 95-109 | `SearchUsers` has no tests verifying SQL injection protection or the catch-all returning empty on error. | Add tests: normal search, SQL injection in query, null query, query that causes DB error. |
| SampleBankingApp/Helpers/StringHelper.cs | 11-18 | `IsValidEmail` has no tests for boundary conditions (254-char limit, malformed emails, null input). | Add tests: valid email, email at 254 chars, email at 255 chars, null input, empty string. |
| SampleBankingApp/Helpers/StringHelper.cs | 20-27 | `IsValidUsername` has no tests for length boundaries (3, 20, 21 chars) or invalid characters. | Add tests: 2-char username, 3-char username, 20-char username, 21-char username, username with special chars, null input. |
| SampleBankingApp/Helpers/StringHelper.cs | 43-52 | `MaskAccountNumber` has no tests for short account numbers (≤4 chars) or null input. | Add tests: 4-char account, 3-char account, null input, typical account number. |
| SampleBankingApp/Helpers/StringHelper.cs | 54-57 | `ObfuscateAccount` has no tests for accounts shorter than 4 characters (which would throw). | Add tests: 4-char account, 3-char account, null input. |
| SampleBankingApp/Services/EmailService.cs | 34-61 | `SendTransferNotification` retry logic has no tests verifying retry count, final rethrow, or message content. | Add tests: success on first attempt, success on third attempt, failure after three attempts throws. |
| SampleBankingApp/Controllers/TransactionController.cs | 23-35 | `Transfer` endpoint has no integration tests for missing `NameIdentifier` claim, unauthorized access, or malformed request bodies. | Add tests: 401 without token, 400 with missing fields, 200 on success, 400 on insufficient funds. |