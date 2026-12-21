# Code Review Report — `main` @ `5361dfc`

---

## 1. Security Vulnerabilities

| File | Line | Issue | Fix |
|---|---|---|---|
| SampleBankingApp/Services/AuthService.cs | 32 | `Login` builds the authentication query by string interpolation (`WHERE Username = '{username}'`), allowing full SQL injection / authentication bypass (e.g. `' OR '1'='1`). | Use `ExecuteQuerySafe` with `@Username`/`@Password` parameters. |
| SampleBankingApp/Services/AuthService.cs | 17 | Hard-coded backdoor credential `AdminBypassPassword = "SuperAdmin2024"` compiled into the assembly. | Remove entirely; use a seeded admin account with a properly hashed password. |
| SampleBankingApp/Services/AuthService.cs | 53-56 | `Login` returns a synthetic `SuperAdmin` user with `Id = 0` when the backdoor password matches, granting privileged access with no DB record. | Delete the bypass branch. |
| SampleBankingApp/Services/AuthService.cs | 61-66 | `HashPasswordMd5` uses unsalted MD5 — trivially reversible with rainbow tables. | Replace with `PasswordHasher<TUser>` / PBKDF2 / Argon2id via ASP.NET Core Identity. |
| SampleBankingApp/Services/AuthService.cs | 91-96 | `HashPasswordSha1` uses unsalted SHA1, which is even weaker than MD5 for passwords. | Remove; use a slow KDF. |
| SampleBankingApp/Data/DatabaseHelper.cs | 16 | Constructor falls back to a hard-coded `sa` connection string with password `Admin1234!` when config is missing. | Throw `InvalidOperationException` if the connection string is absent; never embed credentials. |
| SampleBankingApp/appsettings.json | 3 | Production `sa` account password `Admin1234!` for `prod-db.internal` committed to source control. | Move to a secret store (User Secrets / Key Vault / env vars) and rotate the credential. |
| SampleBankingApp/appsettings.json | 6 | JWT signing secret `"mysecretkey"` is weak (guessable) and committed to source control. | Generate a ≥256-bit random key, store in a secret manager, and rotate. |
| SampleBankingApp/appsettings.json | 14 | SMTP password `EmailPass99` committed to source control. | Move to secret store and rotate. |
| SampleBankingApp/Program.cs | 24 | `ValidateLifetime = false` on `TokenValidationParameters` means expired JWTs are accepted forever. | Set `ValidateLifetime = true` and configure `ClockSkew`. |
| SampleBankingApp/Program.cs | 34 | `app.UseDeveloperExceptionPage()` is called unconditionally, leaking stack traces and connection strings in production. | Guard with `if (app.Environment.IsDevelopment())` and add a global exception handler for other environments. |
| SampleBankingApp/Program.cs | 36 | `app.UseHttpsRedirection()` is commented out, so credentials and tokens travel in cleartext. | Uncomment and enable HSTS with `app.UseHsts()`. |
| SampleBankingApp/Program.cs | 38 | Inline CORS policy `AllowAnyOrigin().AllowAnyMethod().AllowAnyHeader()` is fully open and combined with bearer tokens. | Define a named policy restricted to known origins and register it with `AddCors`/`UseCors`. |
| SampleBankingApp/Services/EmailService.cs | 29 | `EnableSsl = false` sends SMTP credentials and message bodies unencrypted. | Set `EnableSsl = true` (and use port 587 with STARTTLS). |
| SampleBankingApp/Controllers/UserController.cs | 38-54 | `UpdateUser` has `[Authorize]` but no ownership or role check — any authenticated user can rewrite any other user's email/username. | Require the caller's `NameIdentifier` to match `id`, or restrict to an `Admin` policy. |
| SampleBankingApp/Controllers/UserController.cs | 56-69 | `DeleteUser` has no ownership or role check — any authenticated user can delete any account. | Add `[Authorize(Roles = "Admin")]` or an ownership assertion. |
| SampleBankingApp/Controllers/UserController.cs | 78-82 | `GetAuditLog` is exposed to every authenticated user, disclosing internal audit data. | Restrict to an admin role/policy. |
| SampleBankingApp/Controllers/UserController.cs | 71-76 | `SearchUsers` passes the raw `query` into a `LIKE` clause, enabling SQL injection through the search endpoint. | Parameterise the query and escape `%`/`_`/`[` wildcards. |
| SampleBankingApp/Services/UserService.cs | 47 | `UpdateUser` interpolates `email` and `username` directly into an `UPDATE` statement. | Use `ExecuteNonQuery` overload that accepts parameters. |
| SampleBankingApp/Services/UserService.cs | 61 | `DeleteUser` interpolates `id` into a `DELETE` statement. | Use a parameterised command. |
| SampleBankingApp/Services/TransactionService.cs | 47 | `Transfer` interpolates `newFromBalance` and `fromUserId` into an `UPDATE`. | Use a parameterised update. |
| SampleBankingApp/Services/TransactionService.cs | 48 | `Transfer` interpolates `newToBalance` and `toUserId` into an `UPDATE`. | Use a parameterised update. |
| SampleBankingApp/Services/TransactionService.cs | 71 | `Deposit` interpolates `amount + interestBonus` and `userId` into an `UPDATE`. | Use a parameterised update. |
| SampleBankingApp/Services/TransactionService.cs | 89-90 | `RecordTransaction` interpolates `type` and `description` (user-supplied) into an `INSERT`, allowing injection and quote-breaking. | Use a parameterised insert. |
| SampleBankingApp/Data/DatabaseHelper.cs | 26-34 | `ExecuteQuery` accepts a raw `whereClause` fragment and interpolates both `tableName` and `whereClause` into SQL. | Remove the method or restrict `tableName` to a whitelist and require parameters. |
| SampleBankingApp/Data/DatabaseHelper.cs | 50-57 | `ExecuteNonQuery(string sql)` accepts arbitrary raw SQL with no parameter support, forcing all callers to interpolate. | Add an overload taking `Dictionary<string, object>` parameters and make the raw overload private. |
| SampleBankingApp/Controllers/AuthController.cs | 19-31 | `Login` has no rate limiting, lockout, or CAPTCHA, enabling unlimited password brute force. | Add `[EnableRateLimiting]` / ASP.NET Core Rate Limiting plus account lockout. |
| SampleBankingApp/Controllers/UserController.cs | 21-29 | `GetUser` returns the full `User` entity including `Role`, `Balance` and the `Password` property to any caller. | Return a dedicated DTO that excludes `Password` and restrict balance visibility. |
| SampleBankingApp/SampleBankingApp.csproj | 15 | `Newtonsoft.Json` 12.0.3 has known CVEs (e.g. CVE-2024-21907 DoS, older RCE advisories). | Upgrade to the latest 13.x or drop it in favour of `System.Text.Json`. |
| SampleBankingApp/SampleBankingApp.csproj | 14 | `System.Data.SqlClient` 4.8.6 is the deprecated, unpatched driver. | Migrate to `Microsoft.Data.SqlClient` (latest). |
| SampleBankingApp/SampleBankingApp.csproj | 16 | `System.IdentityModel.Tokens.Jwt` 7.0.0 is several major versions behind and carries known advisories. | Upgrade to the latest 7.x/8.x. |
| SampleBankingApp/SampleBankingApp.csproj | 13 | `Microsoft.AspNetCore.Authentication.JwtBearer` pinned to 8.0.0 (out of support band). | Upgrade to the latest 8.0.x patch. |
| SampleBankingApp/appsettings.json | 3 | `TrustServerCertificate=True` disables TLS certificate validation for the production database. | Remove it and install the server certificate properly. |
| SampleBankingApp/SampleBankingApp.csproj | 8-9 | `DebugSymbols=true` / `DebugType=full` ship full debug symbols (and source paths) in release builds. | Use `<DebugType>portable</DebugType>` and strip symbols in Release. |
| SampleBankingApp/appsettings.json | 23 | `AllowedHosts: "*"` permits Host-header spoofing. | Restrict to the real hostnames. |

---

## 2. Logic Errors

| File | Line | Issue | Fix |
|---|---|---|---|
| SampleBankingApp/Services/TransactionService.cs | 25 | `if (amount < 0)` permits a zero-amount transfer while the message claims "Amount must be positive". | Change to `if (amount <= 0)`. |
| SampleBankingApp/Services/TransactionService.cs | 42 | Balance check is `fromBalance >= amount` but line 44 debits `amount + fee`, so the sender's balance can go negative whenever the fee is non-zero. | Check `fromBalance >= totalDebit`. |
| SampleBankingApp/Services/TransactionService.cs | 23-61 | `Transfer` has no self-transfer guard, so `fromUserId == toUserId` produces a fee-only loss and a nonsensical ledger entry. | Reject `fromUserId == toUserId` with a clear error. |
| SampleBankingApp/Services/TransactionService.cs | 23-61 | `Transfer` never calls `IsWithinDailyLimit`, so `MaxTransactionsPerDay` is not enforced. | Call the limit check before debiting and return a failure when exceeded. |
| SampleBankingApp/Services/TransactionService.cs | 47-48 | The two balance `UPDATE`s run as separate statements with no transaction, so a failure between them creates or destroys money. | Wrap both updates plus `RecordTransaction` in a single `SqlTransaction`. |
| SampleBankingApp/Services/TransactionService.cs | 68 | `interestBonus = amount * 0.05m * 1` grants a 5% deposit bonus where the intended rate is 1% (the `* 1` is a tell-tale of a mis-edit). | Use a named constant `DepositBonusRate = 0.01m` and remove the `* 1`. |
| SampleBankingApp/Services/TransactionService.cs | 65 | Deposit cap `1000000` is an inline magic number with no configuration or named constant. | Extract to configuration and a named constant. |
| SampleBankingApp/Services/UserService.cs | 72 | `int skip = page * pageSize` is an off-by-one: requesting `page=1` skips the first `pageSize` rows instead of returning the first page. | Use `int skip = (page - 1) * pageSize`. |
| SampleBankingApp/Services/UserService.cs | 70 | `GetUsersPage` clamps only the upper bound of `pageSize`; `pageSize <= 0` or a negative `page` produces an invalid `OFFSET`/`FETCH` and a SQL error. | Clamp with `pageSize = Math.Clamp(pageSize, 1, 50)` and `page = Math.Max(page, 1)`. |
| SampleBankingApp/Services/UserService.cs | 22-23 | `GetUserById` rejects any `id > 1000000` with an arbitrary hard-coded ceiling that will break as the table grows. | Remove the ceiling or drive it from configuration. |
| SampleBankingApp/Services/UserService.cs | 40-43 | `UpdateUser` repeats the same arbitrary `id > 1000000` bound. | Remove or centralise the bound. |
| SampleBankingApp/Services/UserService.cs | 54-57 | `DeleteUser` repeats the same arbitrary `id > 1000000` bound. | Remove or centralise the bound. |
| SampleBankingApp/Services/UserService.cs | 49 | `UpdateUser` returns `true` unconditionally, ignoring the affected-row count, so updating a non-existent user reports success. | Return `rows > 0` and surface 404 when zero rows changed. |
| SampleBankingApp/Services/UserService.cs | 65 | `DeleteUser` returns `true` unconditionally, so deleting a non-existent user reports success. | Return `rows > 0`. |
| SampleBankingApp/Controllers/TransactionController.cs | 27 | `int.Parse(userIdClaim!)` throws an unhandled `FormatException`/`ArgumentNullException` when the claim is absent, returning a 500 instead of 401. | Use `int.TryParse` and return `Unauthorized()` on failure. |
| SampleBankingApp/Controllers/TransactionController.cs | 41 | `int.Parse(userIdClaim!)` in `Deposit` has the same unguarded parse. | Use `int.TryParse` with a 401 fallback. |
| SampleBankingApp/Services/TransactionService.cs | 99-103 | `RefundTransaction` is a live, routable endpoint that always throws `NotImplementedException`, producing a 500. | Either implement it or remove the endpoint until ready. |
| SampleBankingApp/Services/EmailService.cs | 46-60 | `SendTransferNotification`'s retry loop has no back-off delay and, if `MaxRetries` were ever 0, would fall through and silently report success without sending. | Add a delay between attempts and throw/return a failure if no attempt succeeded. |
| SampleBankingApp/Services/EmailService.cs | 50 | `_smtpClient.Send(message)` is called repeatedly on the same `SmtpClient` instance inside the retry loop, which is not safe for reuse after a failure. | Create a fresh `SmtpClient` (or `MailMessage`) per attempt. |
| SampleBankingApp/Services/AuthService.cs | 53 | The admin backdoor is checked *after* the DB query, so a valid DB user with the backdoor password still gets the DB identity — inconsistent identity resolution. | Remove the branch (see Security). |
| SampleBankingApp/Services/AuthService.cs | 84 | Token lifetime is hard-coded to 30 days, far too long for a banking token with no refresh mechanism. | Shorten to minutes/hours and add refresh tokens; read the lifetime from configuration. |
| SampleBankingApp/Services/TransactionService.cs | 73 | `Deposit` records the transaction with `FromUserId = 0`, which will collide with real user IDs and break the daily-limit query. | Use a nullable `FromUserId` or a sentinel documented as `-1`. |
| SampleBankingApp/Services/UserService.cs | 10 | `_auditLog` is an unbounded `static List<string>` that grows forever, leaking memory and retaining PII (emails) across requests. | Persist audit entries to a store and cap/rotate any in-memory buffer. |
| SampleBankingApp/Services/UserService.cs | 11 | `_requestCount++` on a `static int` is a non-atomic read-modify-write from multiple threads, losing counts. | Use `Interlocked.Increment` or remove the counter. |

---

## 3. Error Handling

| File | Line | Issue | Fix |
|---|---|---|---|
| SampleBankingApp/Services/UserService.cs | 105-108 | `SearchUsers` catches bare `Exception` and returns an empty list, so callers cannot distinguish "no matches" from a database outage or injection failure. | Let the exception propagate to a global handler, or return a result type carrying the error. |
| SampleBankingApp/Controllers/UserController.cs | 50-53 | `UpdateUser` catches `Exception` and returns `StatusCode(500, ex.Message)`, leaking raw exception text (and potentially SQL/connection details) to the client. | Log the exception and return a generic "An error occurred" message. |
| SampleBankingApp/Controllers/TransactionController.cs | 56-59 | `Refund` catches `NotImplementedException` and returns a 500 with a message, masking an unimplemented feature as a server error. | Remove the endpoint or return 501 Not Implemented. |
| SampleBankingApp/Services/EmailService.cs | 75-78 | `SendWelcomeEmail` catches broad `Exception` and only writes to `Console.WriteLine`, silently swallowing delivery failures. | Inject `ILogger`, log at Error level, and surface or queue the failure. |
| SampleBankingApp/Services/EmailService.cs | 56 | `SendTransferNotification` logs retry failures with `Console.WriteLine` instead of the injected logger, so failures never reach the logging pipeline. | Use `ILogger<EmailService>`. |
| SampleBankingApp/Services/EmailService.cs | 77 | `SendWelcomeEmail` uses string concatenation with `ex.Message` in the log call, losing the stack trace. | Use `logger.LogError(ex, "...")`. |
| SampleBankingApp/Services/TransactionService.cs | 52-55 | `SendTransferNotification` is invoked after the balance updates have already been committed; a mail failure throws out of `Transfer` and the money is already moved with no rollback and no notification. | Wrap the DB writes in a transaction, commit, then send mail in a try/catch (or enqueue it for outbox delivery). |
| SampleBankingApp/Services/TransactionService.cs | 47-50 | The two balance updates and `RecordTransaction` are three separate non-atomic writes with no transaction. | Use a single `SqlTransaction` spanning all three. |
| SampleBankingApp/Services/UserService.cs | 48 | `UpdateUser` performs the write before any audit entry is recorded, and the audit entry is in-memory only, so it is lost on crash. | Write the audit entry in the same transaction as the update, to durable storage. |
| SampleBankingApp/Services/UserService.cs | 62-64 | `DeleteUser` deletes the row before appending to the audit log; a failure in between leaves no record of the deletion. | Record the audit entry first or transactionally. |
| SampleBankingApp/Controllers/AuthController.cs | 20-31 | `Login` has no try/catch or global exception handling, so a DB outage returns an unhandled 500 with developer detail. | Add a global exception middleware returning a generic problem response. |
| SampleBankingApp/Program.cs | 32-43 | No global exception handler, no `IExceptionHandler`, and no rate limiting middleware registered. | Add `UseExceptionHandler`, `AddRateLimiter`, and a problem-details middleware. |
| SampleBankingApp/Services/AuthService.cs | 34-38 | `Login` opens a connection and reader with no `try`/`finally`; any SQL error escapes as an unhandled exception. | Wrap in `using` blocks and handle `SqlException` explicitly. |
| SampleBankingApp/Controllers/UserController.cs | 46-49 | `UpdateUser` returns `ex.Message` from `ArgumentException` directly, which may include internal field names. | Map known validation errors to a stable message/ProblemDetails. |
| SampleBankingApp/Services/EmailService.cs | 24 | `int.Parse(_config["Email:SmtpPort"] ?? "25")` throws an unhandled `FormatException` at DI-construction time if the config value is malformed. | Use `int.TryParse` with a fallback and log a warning. |

---

## 4. Resource Leaks

| File | Line | Issue | Fix |
|---|---|---|---|
| SampleBankingApp/Services/AuthService.cs | 34-38 | `Login` creates a `SqlConnection`, opens it, and never disposes or closes it — every login leaks a pooled connection. | Wrap connection, command and reader in `using` declarations. |
| SampleBankingApp/Services/AuthService.cs | 37 | The `SqlCommand` in `Login` is never disposed. | Declare with `using var command = ...`. |
| SampleBankingApp/Services/AuthService.cs | 38 | The `SqlDataReader` in `Login` is never disposed, holding the connection open. | Declare with `using var reader = ...`. |
| SampleBankingApp/Data/DatabaseHelper.cs | 19-24 | `GetOpenConnection` hands an open, undisposed `SqlConnection` to the caller with no documented ownership contract. | Return a disposed-on-scope connection or, better, remove the method and let callers own the connection. |
| SampleBankingApp/Data/DatabaseHelper.cs | 28-33 | `ExecuteQuery` opens a connection via `GetOpenConnection` and never closes or disposes it. | Use `using var connection = ...`. |
| SampleBankingApp/Data/DatabaseHelper.cs | 29 | The `SqlCommand` in `ExecuteQuery` is never disposed. | Declare with `using`. |
| SampleBankingApp/Data/DatabaseHelper.cs | 30 | The `SqlDataAdapter` in `ExecuteQuery` is never disposed. | Declare with `using`. |
| SampleBankingApp/Data/DatabaseHelper.cs | 52-56 | `ExecuteNonQuery` calls `connection.Close()` on the happy path only; any `SqlException` from `ExecuteNonQuery` skips the close and leaks the connection. | Use `using var connection = ...` instead of an explicit `Close()`. |
| SampleBankingApp/Data/DatabaseHelper.cs | 53 | The `SqlCommand` in `ExecuteNonQuery` is never disposed. | Declare with `using`. |
| SampleBankingApp/Data/DatabaseHelper.cs | 44 | `ExecuteQuerySafe` creates a `SqlDataAdapter` that is never disposed. | Declare with `using`. |
| SampleBankingApp/Data/DatabaseHelper.cs | 63 | `TableExists` calls `GetSchema`, which returns a `DataTable` that is never disposed. | Wrap the result in `using`. |
| SampleBankingApp/Data/DatabaseHelper.cs | 74 | `ExecuteQueryWithParams` creates a `SqlDataAdapter` that is never disposed. | Declare with `using`. |
| SampleBankingApp/Services/EmailService.cs | 16 | `_smtpClient` is held as an instance field; `SmtpClient` is `IDisposable`, is not thread-safe, and never releases its socket. | Create a new `SmtpClient` per send inside a `using` block (or use `MailKit`). |
| SampleBankingApp/Services/EmailService.cs | 39-43 | `SendTransferNotification` creates a `MailMessage` that is never disposed. | Wrap in `using var message = ...`. |
| SampleBankingApp/Services/EmailService.cs | 69 | `SendWelcomeEmail` creates a `MailMessage` that is never disposed. | Wrap in `using`. |
| SampleBankingApp/Services/EmailService.cs | 89 | `SendWelcomeEmailHtml` creates a `MailMessage` that is never disposed. | Wrap in `using`. |
| SampleBankingApp/Services/EmailService.cs | 25-28 | The `NetworkCredential` created in the constructor is never disposed (`NetworkCredential` implements `IDisposable`). | Dispose it or create it per-send. |
| SampleBankingApp/Program.cs | 10 | `DatabaseHelper` is registered as a singleton while it hands out raw connections; combined with the leaky helpers this amplifies pool exhaustion under load. | Register as scoped, or better, adopt `Microsoft.Data.SqlClient` with `AddDbContext`/`SqlConnectionFactory`. |

---

## 5. Null Reference Risks

| File | Line | Issue | Fix |
|---|---|---|---|
| SampleBankingApp/Program.cs | 16, 28 | `builder.Configuration["Jwt:SecretKey"]` is read into a nullable `string` and passed to `Encoding.UTF8.GetBytes(jwtSecret!)`; a missing key throws `ArgumentNullException` at startup with no diagnostic. | Validate with `ThrowIfNullOrWhiteSpace` and fail fast with a clear message. |
| SampleBankingApp/Services/AuthService.cs | 70 | `GenerateJwtToken` passes `_config["Jwt:SecretKey"]!` straight into `Encoding.UTF8.GetBytes`, throwing on missing config. | Validate and throw a descriptive `InvalidOperationException`. |
| SampleBankingApp/Services/AuthService.cs | 34 | `_config.GetConnectionString("DefaultConnection")` may return null and is passed to the `SqlConnection` constructor. | Guard with a null check and a clear error. |
| SampleBankingApp/Services/AuthService.cs | 81-82 | `_config["Jwt:Issuer"]` and `_config["Jwt:Audience"]` may be null, producing tokens that fail validation. | Validate at startup. |
| SampleBankingApp/Controllers/TransactionController.cs | 26-27 | `User.FindFirst(...)?.Value` may be null and is dereferenced with `!` into `int.Parse`, throwing instead of returning 401. | Use `int.TryParse` and return `Unauthorized()`. |
| SampleBankingApp/Controllers/TransactionController.cs | 40-41 | `Deposit` has the same unguarded `?.Value` + `int.Parse` pattern. | Use `int.TryParse` with a 401 fallback. |
| SampleBankingApp/Services/TransactionService.cs | 36 | `fromUserTable.Rows[0]["Balance"]` is indexed without checking `Rows.Count`, throwing `IndexOutOfRangeException` (500) for a non-existent sender. | Check `Rows.Count == 0` and return `(false, "User not found")`. |
| SampleBankingApp/Services/TransactionService.cs | 37 | `toUserTable.Rows[0]["Balance"]` is indexed without a `Rows.Count` check. | Check and return a "recipient not found" error. |
| SampleBankingApp/Services/TransactionService.cs | 53 | `(string)fromUserTable.Rows[0]["Email"]` is indexed and cast without a null/`DBNull` guard. | Guard `Rows.Count` and use `IsDBNull` / `Field<T>` helpers. |
| SampleBankingApp/Services/TransactionService.cs | 55 | `(string)toUserTable.Rows[0]["Username"]` is indexed and cast without a guard. | Guard as above. |
| SampleBankingApp/Services/TransactionService.cs | 83 | `IsWithinDailyLimit` reads `table.Rows[0]["TxCount"]` without a `Rows.Count` check and casts `COUNT(*)` (a `long` in SQL Server) to `int`. | Guard the row and use `Convert.ToInt32`. |
| SampleBankingApp/Helpers/StringHelper.cs | 13 | `IsValidEmail` dereferences `email.Length` before any null check, throwing on null input. | Add `if (string.IsNullOrWhiteSpace(email)) return false;`. |
| SampleBankingApp/Helpers/StringHelper.cs | 22 | `IsValidUsername` dereferences `username.Length` before any null check. | Add a null/whitespace guard. |
| SampleBankingApp/Helpers/StringHelper.cs | 32 | `JoinWithSeparator` iterates `items` without a null check and concatenates null items as empty strings. | Guard `items` and use `string.Join`. |
| SampleBankingApp/Helpers/StringHelper.cs | 45 | `MaskAccountNumber` dereferences `accountNumber.Length` without a null check. | Add a null guard. |
| SampleBankingApp/Helpers/StringHelper.cs | 56 | `ObfuscateAccount` uses `account[^4..]`, which throws `ArgumentOutOfRangeException` for strings shorter than 4 characters and `NullReferenceException` on null. | Guard length and null before slicing. |
| SampleBankingApp/Helpers/StringHelper.cs | 62 | `ToTitleCase` calls `input.ToLower()` after only an `IsNullOrEmpty` check, so a whitespace-only string still flows through; more importantly it ignores `CultureInfo.InvariantCulture`. | Use `string.IsNullOrWhiteSpace` and pass an explicit culture. |
| SampleBankingApp/Services/EmailService.cs | 22 | `_config["Email:SmtpHost"]` may be null and is passed to the `SmtpClient` constructor. | Validate at construction and throw a clear error. |
| SampleBankingApp/Services/EmailService.cs | 26-27 | `_config["Email:Username"]` / `["Email:Password"]` may be null, producing an unauthenticated or failing SMTP client. | Validate and fail fast. |
| SampleBankingApp/Services/EmailService.cs | 65 | `SendWelcomeEmail` calls `username.ToUpper()` with no null check, throwing on a null username. | Use `username?.ToUpperInvariant()` or guard first. |
| SampleBankingApp/Services/EmailService.cs | 88 | `SendWelcomeEmailHtml` interpolates `username` into the template with no null guard. | Guard before use. |
| SampleBankingApp/Controllers/UserController.cs | 39-43 | `UpdateUser` uses `request.Email` / `request.Username` without validating they are non-null/non-empty before hitting the DB. | Add `[Required]`/`[EmailAddress]` data annotations and model validation. |
| SampleBankingApp/Controllers/UserController.cs | 72-74 | `SearchUsers` accepts a nullable `query` and passes it straight through; a null query yields `LIKE '%%'` returning the whole table. | Require a non-empty `[MinLength]` query parameter. |
| SampleBankingApp/Controllers/AuthController.cs | 20-22 | `Login` uses `request.Username`/`request.Password` with no null or empty validation before the query. | Add `[Required]` annotations and `[MinLength]` on password. |
| SampleBankingApp/Services/UserService.cs | 115-121 | `MapRowToUser` casts every column directly (`(int)row["Id"]`, `(string)row["Username"]`, …) with no `DBNull` check, throwing `InvalidCastException` on any nullable column. | Use `row.Field<T>("Col")` / `IsDBNull` checks. |
| SampleBankingApp/Services/AuthService.cs | 44-49 | `Login` casts reader columns directly with no `IsDBNull` guard. | Use `reader.IsDBNull` / `Field<T>` extensions. |

---

## 6. Dead Code

**Step 1 — complete method inventory:** `AuthController.Login`, `AuthController.AuthController`, `TransactionController.Transfer`, `TransactionController.Deposit`, `TransactionController.Refund`, `TransactionController.TransactionController`, `UserController.GetUser`, `UserController.GetUsers`, `UserController.UpdateUser`, `UserController.DeleteUser`, `UserController.SearchUsers`, `UserController.GetAuditLog`, `UserController.UserController`, `DatabaseHelper.DatabaseHelper`, `DatabaseHelper.GetOpenConnection`, `DatabaseHelper.ExecuteQuery`, `DatabaseHelper.ExecuteQuerySafe`, `DatabaseHelper.ExecuteNonQuery`, `DatabaseHelper.TableExists`, `DatabaseHelper.ExecuteQueryWithParams`, `StringHelper.IsValidEmail`, `StringHelper.IsValidUsername`, `StringHelper.JoinWithSeparator`, `StringHelper.JoinWithSeparatorFixed`, `StringHelper.MaskAccountNumber`, `StringHelper.ObfuscateAccount`, `StringHelper.ToTitleCase`, `StringHelper.IsBlank`, `AuthService.AuthService`, `AuthService.Login`, `AuthService.HashPasswordMd5`, `AuthService.GenerateJwtToken`, `AuthService.HashPasswordSha1`, `AuthService.ValidateToken`, `EmailService.EmailService`, `EmailService.SendTransferNotification`, `EmailService.SendWelcomeEmail`, `EmailService.BuildHtmlTemplate`, `EmailService.SendWelcomeEmailHtml`, `TransactionService.TransactionService`, `TransactionService.Transfer`, `TransactionService.Deposit`, `TransactionService.IsWithinDailyLimit`, `TransactionService.RecordTransaction`, `TransactionService.FormatCurrency`, `TransactionService.RefundTransaction`, `UserService.UserService`, `UserService.GetUserById`, `UserService.UpdateUser`, `UserService.DeleteUser`, `UserService.GetUsersPage`, `UserService.GetAuditReport`, `UserService.SearchUsers`, `UserService.MapRowToUser`.

**Steps 2 & 3 — methods whose name appears only at its own definition:**

| File | Line | Issue | Fix |
|---|---|---|---|
| SampleBankingApp/Services/AuthService.cs | 91-96 | `HashPasswordSha1` is never called anywhere in the solution — dead weak-crypto code. | Delete it. |
| SampleBankingApp/Services/AuthService.cs | 98-108 | `ValidateToken` is never called; the JWT middleware performs validation instead. | Delete it, or wire it into an `[Authorize]`-adjacent path if genuinely needed. |
| SampleBankingApp/Helpers/StringHelper.cs | 11-18 | `IsValidEmail` is never called — email validation is entirely absent from `UpdateUser` and registration flows. | Delete or, better, call it from `UserService.UpdateUser` and add `[EmailAddress]`. |
| SampleBankingApp/Helpers/StringHelper.cs | 20-27 | `IsValidUsername` is never called — usernames are written to the DB unvalidated. | Delete or call it from `UserService.UpdateUser`. |
| SampleBankingApp/Helpers/StringHelper.cs | 29-36 | `JoinWithSeparator` is never called (and is buggy — see §8). | Delete it in favour of `JoinWithSeparatorFixed`. |
| SampleBankingApp/Helpers/StringHelper.cs | 38-41 | `JoinWithSeparatorFixed` is never called. | Delete it and use `string.Join` inline, or keep one canonical helper. |
| SampleBankingApp/Helpers/StringHelper.cs | 43-52 | `MaskAccountNumber` is never called. | Delete or use it when serialising account numbers. |
| SampleBankingApp/Helpers/StringHelper.cs | 54-57 | `ObfuscateAccount` is never called and duplicates `MaskAccountNumber`. | Delete one of the two. |
| SampleBankingApp/Helpers/StringHelper.cs | 59-63 | `ToTitleCase` is never called. | Delete it. |
| SampleBankingApp/Helpers/StringHelper.cs | 65-71 | `IsBlank` is never called and reimplements `string.IsNullOrWhiteSpace`. | Delete it. |
| SampleBankingApp/Data/DatabaseHelper.cs | 59-65 | `TableExists` is never called. | Delete it or use it in startup/migration checks. |
| SampleBankingApp/Data/DatabaseHelper.cs | 67-78 | `ExecuteQueryWithParams` is marked `[Obsolete]` yet still present and never called. | Delete it — `ExecuteQuerySafe` already supersedes it. |
| SampleBankingApp/Services/EmailService.cs | 81-84 | `BuildHtmlTemplate` is only called by `SendWelcomeEmailHtml`, which is itself never called — dead by transitivity. | Delete both, or wire the HTML welcome email into the registration flow. |
| SampleBankingApp/Services/EmailService.cs | 86-92 | `SendWelcomeEmailHtml` is never called. | Delete or invoke it. |
| SampleBankingApp/Services/EmailService.cs | 63-79 | `SendWelcomeEmail` is never called — no registration endpoint exists to trigger it. | Delete or wire it into a register endpoint. |
| SampleBankingApp/Services/TransactionService.cs | 77-85 | `IsWithinDailyLimit` is never called, so the daily transaction cap is not enforced. | Call it at the top of `Transfer` (and `Deposit` if applicable). |
| SampleBankingApp/Services/TransactionService.cs | 94-97 | `FormatCurrency` is never called. | Delete it, or use it in the transfer email body. |
| SampleBankingApp/Services/AuthService.cs | 104-107 | `ValidateToken` contains unreachable code: `return true;` on line 103 precedes the `JwtSecurityTokenHandler` validation logic. | Delete the unreachable block (or delete the whole method). |
| SampleBankingApp/Services/TransactionService.cs | 99-103 | `RefundTransaction` is a `throw new NotImplementedException()` sitting behind a live, routable `[HttpPost("refund/{transactionId}")]` endpoint. | Implement it or remove the endpoint. |
| SampleBankingApp/Helpers/StringHelper.cs | 38-41 | Duplicate implementation: `JoinWithSeparatorFixed` is the correct version but neither it nor the broken `JoinWithSeparator` is called. | Keep one, call it, delete the other. |
| SampleBankingApp/Helpers/StringHelper.cs | 43-57 | Duplicate implementation: `MaskAccountNumber` and `ObfuscateAccount` both mask an account number, with different edge-case behaviour, and neither is called. | Keep one correct implementation. |
| SampleBankingApp/Services/EmailService.cs | 63-92 | Duplicate implementation: `SendWelcomeEmail` (plain text) and `SendWelcomeEmailHtml` (HTML) both exist, neither is called. | Keep one. |
| SampleBankingApp/Data/DatabaseHelper.cs | 26-78 | Triplicate query helpers (`ExecuteQuery`, `ExecuteQuerySafe`, `ExecuteQueryWithParams`) with only `ExecuteQuerySafe` and `ExecuteQuery` in use. | Consolidate to one parameterised helper. |

---

## 7. Magic Strings and Numbers

| File | Line | Issue | Fix |
|---|---|---|---|
| SampleBankingApp/Services/AuthService.cs | 17 | `"SuperAdmin2024"` backdoor password is a hard-coded literal. | Remove (see §1). |
| SampleBankingApp/Services/AuthService.cs | 55 | Role literal `"SuperAdmin"` is hard-coded in the backdoor branch. | Use a shared role constant/enum. |
| SampleBankingApp/Services/AuthService.cs | 84 | Token lifetime `AddDays(30)` is an inline magic number. | Move to `Jwt:LifetimeDays` in configuration. |
| SampleBankingApp/Services/TransactionService.cs | 11 | `TransactionFeeRate = 0.015m` is a hard-coded 1.5% fee that should be configurable per product/region. | Move to configuration with a named constant default. |
| SampleBankingApp/Services/TransactionService.cs | 68 | Deposit bonus rate `0.05m` is an inline literal (and wrong — see §2). | Extract to a named, configurable constant. |
| SampleBankingApp/Services/TransactionService.cs | 65 | Deposit cap `1000000` is an inline literal. | Extract to configuration (`Deposits:MaxAmount`). |
| SampleBankingApp/Services/TransactionService.cs | 12 | `MaxTransactionsPerDay = 10` is hard-coded and, being unused, silently unenforced. | Make configurable and actually call `IsWithinDailyLimit`. |
| SampleBankingApp/Services/TransactionService.cs | 90 | Transaction `Status` literal `'Completed'` is hard-coded in SQL. | Use a constant/enum and parameterise. |
| SampleBankingApp/Services/UserService.cs | 70 | Page-size ceiling `50` is an inline literal. | Extract to a named constant or configuration. |
| SampleBankingApp/Services/UserService.cs | 22, 42, 56 | User-ID ceiling `1000000` repeated three times as a magic number. | Remove or centralise in one validated helper. |
| SampleBankingApp/Services/UserService.cs | 45, 64 | Audit-log message formats (`"UpdateUser called for id=…"`, `"DeleteUser: {id}"`) are ad-hoc string literals. | Use a structured audit event type. |
| SampleBankingApp/Services/EmailService.cs | 40, 67, 69, 89 | Sender address `"notifications@company.com"` is repeated four times as a literal. | Extract to `Email:FromAddress` in configuration. |
| SampleBankingApp/Services/EmailService.cs | 67 | Support address `"support@company.com"` is hard-coded in the email body. | Move to configuration. |
| SampleBankingApp/Services/EmailService.cs | 24 | Default SMTP port `"25"` is an inline string literal. | Use a named constant and parse from configuration. |
| SampleBankingApp/Data/DatabaseHelper.cs | 16 | Full fallback connection string with server, database, user and password is a hard-coded literal. | Remove; fail fast when configuration is missing. |
| SampleBankingApp/Helpers/StringHelper.cs | 13 | Email max length `254` is an inline literal. | Extract to a named constant. |
| SampleBankingApp/Helpers/StringHelper.cs | 22 | Username bounds `3` and `20` are inline literals. | Extract to named constants and drive `[MinLength]`/`[MaxLength]` from them. |
| SampleBankingApp/Helpers/StringHelper.cs | 45, 49-50 | Masking length `4` is repeated as a literal in two methods. | Extract to a named constant. |
| SampleBankingApp/Controllers/UserController.cs | 32 | Default `pageSize = 20` is an inline literal in the action signature. | Extract to a named constant shared with the service. |
| SampleBankingApp/appsettings.json | 3, 6, 14 | Production secrets (`Admin1234!`, `mysecretkey`, `EmailPass99`) live in the committed config file. | Move to a secret provider and add `appsettings.Production.json` overrides. |
| SampleBankingApp/Program.cs | 38 | CORS origins/methods are inline literals in the middleware call. | Define a named policy with configuration-driven origins. |

---

## 8. Anti-patterns and Code Quality

| File | Line | Issue | Fix |
|---|---|---|---|
| SampleBankingApp/Helpers/StringHelper.cs | 31-35 | `JoinWithSeparator` concatenates strings inside a `foreach` loop (O(n²) allocations) and appends a trailing separator after the last item. | Delete it and use `string.Join(separator, items)`. |
| SampleBankingApp/Helpers/StringHelper.cs | 16 | `IsValidEmail` constructs `new Regex(...)` on every call, recompiling the pattern each time. | Make it `private static readonly Regex EmailRegex = new(..., RegexOptions.Compiled, TimeSpan.FromSeconds(1));`. |
| SampleBankingApp/Helpers/StringHelper.cs | 25 | `IsValidUsername` constructs `new Regex(...)` on every call. | Make it a `static readonly` compiled regex. |
| SampleBankingApp/Helpers/StringHelper.cs | 65-71 | `IsBlank` hand-rolls three null/empty checks, reimplementing `string.IsNullOrWhiteSpace`. | Delete and use the BCL method. |
| SampleBankingApp/Helpers/StringHelper.cs | 48-51 | `MaskAccountNumber` uses a `StringBuilder` for two appends where simple slicing suffices, and duplicates `ObfuscateAccount`. | Keep one implementation using `string.Concat`/`Substring`. |
| SampleBankingApp/Services/UserService.cs | 87-92 | `GetAuditReport` concatenates strings inside a `foreach` loop (O(n²)). | Use `string.Join("\n", _auditLog)`. |
| SampleBankingApp/Services/UserService.cs | 10-11 | `_auditLog` and `_requestCount` are shared mutable `static` state accessed from concurrent requests with no synchronisation. | Use a scoped/injected audit service backed by durable storage; use `Interlocked` if a counter is truly needed. |
| SampleBankingApp/Services/UserService.cs | 20-23, 40-43, 54-57 | The identical `id <= 0` / `id > 1000000` validation block is duplicated verbatim in `GetUserById`, `UpdateUser` and `DeleteUser`. | Extract a single `ValidateUserId(int id)` helper (or a route/action filter). |
| SampleBankingApp/Services/UserService.cs | 38-50 | `UpdateUser` mixes validation, audit logging, SQL construction and execution in one body. | Split into `ValidateUserId`, `BuildUpdateSql`/parameter builder, and `ExecuteUpdate`. |
| SampleBankingApp/Services/UserService.cs | 52-66 | `DeleteUser` mixes validation, deletion and audit logging in one body. | Split into named helpers as above. |
| SampleBankingApp/Services/TransactionService.cs | 23-61 | `Transfer` carries at least five responsibilities: input validation, two user lookups, fee/balance arithmetic, two balance writes, ledger insert, and email dispatch. | Split into `ValidateAmount`, `GetUserOrThrow`, `CalculateDebit`, `ApplyBalances` (in a transaction), `RecordTransaction`, `NotifyAsync`. |
| SampleBankingApp/Services/TransactionService.cs | 63-75 | `Deposit` mixes validation, bonus calculation, SQL interpolation and ledger recording. | Split into `ValidateDepositAmount`, `CalculateCreditedAmount`, and a transactional write. |
| SampleBankingApp/Services/AuthService.cs | 28-59 | `Login` mixes password hashing, SQL construction, connection management, row mapping and a hard-coded backdoor. | Split into `HashPassword`, `FindActiveUser`, `MapUser`, and remove the backdoor. |
| SampleBankingApp/Services/AuthService.cs | 42-50 | `Login` duplicates the row-to-`User` mapping already implemented in `UserService.MapRowToUser`. | Extract a shared `UserMapper` used by both services. |
| SampleBankingApp/Data/DatabaseHelper.cs | 19-24 | `GetOpenConnection` leaks resource ownership to callers with no documented contract, and three call sites misuse it. | Remove it, or document ownership and make every caller use `using`. |
| SampleBankingApp/Data/DatabaseHelper.cs | 26-34 | `ExecuteQuery` is a raw-SQL helper that invites injection by design. | Delete it; force all callers through a parameterised path. |
| SampleBankingApp/Controllers/TransactionController.cs | 26-27 and 40-41 | The claim-extraction-and-parse block is duplicated verbatim in `Transfer` and `Deposit`. | Extract a `TryGetCurrentUserId(out int userId)` helper or a custom `IUserIdProvider`/action filter. |
| SampleBankingApp/Controllers/TransactionController.cs | 31-34 and 45 | Success/failure-to-status-code mapping is duplicated across actions. | Extract a shared `ToActionResult((bool, string))` helper or use a result filter. |
| SampleBankingApp/Services/EmailService.cs | 46-60 | `SendTransferNotification` implements a hand-rolled retry loop with no back-off, no jitter and no policy abstraction. | Use `Polly` (`WaitAndRetryAsync`) or a queued outbox. |
| SampleBankingApp/Services/EmailService.cs | 56, 77 | `Console.WriteLine` is used for logging instead of the injected `ILogger`, so failures bypass the logging pipeline entirely. | Inject `ILogger<EmailService>` and log structured events. |
| SampleBankingApp/Program.cs | 38 | CORS is configured with an inline lambda policy rather than a named, testable policy. | Register `AddCors(o => o.AddPolicy("Api", ...))` and reference it by name. |
| SampleBankingApp/Program.cs | 9-14 | Services are registered as concrete classes with no interfaces, making them hard to mock in tests. | Introduce `IAuthService`, `IUserService`, `ITransactionService`, `IEmailService` interfaces. |
| SampleBankingApp/Models/User.cs | 7 | The `User` domain model carries a `Password` field and is returned directly from API actions. | Split into `User` (no password) and a credential/DTO type; never serialise the hash. |
| SampleBankingApp/Models/Transaction.cs | 9-10 | `Type` and `Status` are free-form strings rather than enums, inviting inconsistent values. | Use enums with a converter. |
| SampleBankingApp/Controllers/AuthController.cs | 34-38 | `LoginRequest` is declared inside the controller file rather than in a dedicated request/DTO folder. | Move request DTOs to a `Models/Requests` or `Dtos` folder. |
| SampleBankingApp/Controllers/UserController.cs | 85-89 | `UpdateUserRequest` is declared inside the controller file. | Move to a shared DTO location. |
| SampleBankingApp/Services/TransactionService.cs | 28-34 | The same `"SELECT * FROM Users WHERE Id = @Id"` query string is duplicated twice in `Transfer`. | Extract to a constant or a `GetUser(int id)` helper. |
| SampleBankingApp/Services/UserService.cs | 99 | `SearchUsers` builds a `LIKE` pattern by string interpolation instead of escaping wildcards and parameterising. | Parameterise and escape `%`, `_`, `[`. |

---

## 9. Configuration Issues

| File | Line | Issue | Fix |
|---|---|---|---|
| SampleBankingApp/Program.cs | 34 | `app.UseDeveloperExceptionPage()` is called unconditionally, outside any environment check. | Wrap in `if (app.Environment.IsDevelopment())` and add a production-safe handler. |
| SampleBankingApp/Program.cs | 24 | `ValidateLifetime = false` disables JWT expiry validation. | Set to `true` and configure `ClockSkew`. |
| SampleBankingApp/Program.cs | 36 | `app.UseHttpsRedirection()` is commented out. | Uncomment and add `app.UseHsts()` for production. |
| SampleBankingApp/Program.cs | 38 | CORS uses `AllowAnyOrigin().AllowAnyMethod().AllowAnyHeader()` inline. | Define a named policy with an allow-list of origins from configuration. |
| SampleBankingApp/appsettings.json | 18-20 | Log level is `Debug` for `Default`, `Microsoft` and `System`, which is far too verbose (and leaks detail) for production. | Set `Default` to `Information`/`Warning` and add an `appsettings.Production.json` override. |
| SampleBankingApp/appsettings.json | 3 | Production connection string with `sa` credentials is committed in the base config file. | Remove from source control; supply via environment variables or a secret manager. |
| SampleBankingApp/appsettings.json | 6 | JWT `SecretKey` `"mysecretkey"` is committed and trivially guessable. | Generate a strong random key and store it in a secret manager. |
| SampleBankingApp/appsettings.json | 14 | SMTP password is committed in the base config file. | Move to a secret manager. |
| SampleBankingApp/appsettings.json | 23 | `AllowedHosts` is `"*"`. | Restrict to the actual allowed hostnames. |
| SampleBankingApp/appsettings.json | — | No `appsettings.Development.json` or `appsettings.Production.json` environment-specific override files exist. | Add environment-specific config files (and `.gitignore` the secrets-bearing one). |
| SampleBankingApp/SampleBankingApp.csproj | 8-9 | `DebugSymbols=true` and `DebugType=full` are set unconditionally, shipping full debug symbols in Release builds. | Use `<DebugType Condition="'$(Configuration)'=='Release'">portable</DebugType>` and strip in publish. |
| SampleBankingApp/SampleBankingApp.csproj | 7 | `TreatWarningsAsErrors=false` suppresses the compiler's security/correctness warnings (including the unreachable-code warning in `AuthService.ValidateToken`). | Enable `<TreatWarningsAsErrors>true</TreatWarningsAsErrors>` for CI. |
| SampleBankingApp/SampleBankingApp.csproj | 15 | `Newtonsoft.Json` 12.0.3 is an outdated, vulnerable package version. | Upgrade to 13.0.3+ or remove in favour of `System.Text.Json`. |
| SampleBankingApp/SampleBankingApp.csproj | 14 | `System.Data.SqlClient` 4.8.6 is the deprecated driver with no further patches. | Replace with `Microsoft.Data.SqlClient`. |
| SampleBankingApp/SampleBankingApp.csproj | 16 | `System.IdentityModel.Tokens.Jwt` 7.0.0 is outdated. | Upgrade to the latest patch. |
| SampleBankingApp/SampleBankingApp.csproj | 13 | `Microsoft.AspNetCore.Authentication.JwtBearer` 8.0.0 is not on the current servicing band. | Upgrade to the latest 8.0.x. |
| SampleBankingApp/Services/EmailService.cs | 29 | `EnableSsl = false` is hard-coded rather than configuration-driven. | Read `Email:EnableSsl` from configuration and default to `true`. |
| SampleBankingApp/Program.cs | — | No rate limiting, HSTS, response caching, or security-headers middleware is registered. | Add `AddRateLimiter`, `UseSecurityHeaders`, and `UseHsts`. |
| SampleBankingApp/Program.cs | — | No Swagger/OpenAPI or health-check endpoints are configured, hindering ops and testing. | Add `AddEndpointsApiExplorer`/`AddSwaggerGen` (dev-only) and `AddHealthChecks`. |
| SampleBankingApp/Data/DatabaseHelper.cs | 15-16 | The connection string silently falls back to a hard-coded value instead of failing when configuration is absent. | Throw `InvalidOperationException("DefaultConnection not configured")`. |

---

## 10. Missing Unit Tests

No test project exists in the repository (no `*.Tests.csproj`, no `*.Tests` folder, no test framework package reference in `SampleBankingApp.csproj`). The following are the highest-priority tests to add.

| File | Line | Issue | Fix |
|---|---|---|---|
| (repository) | — | No test project or test framework reference exists anywhere in the solution. | Add an `SampleBankingApp.Tests` project with xUnit + FluentAssertions + Moq/NSubstitute. |
| SampleBankingApp/Services/TransactionService.cs | 42 | No test covers the fee-inclusive balance check, which is the exact site of the negative-balance bug. | Test that a transfer of the full balance is rejected, and that `balance == amount + fee` succeeds while `balance == amount` fails. |
| SampleBankingApp/Services/TransactionService.cs | 25 | No test covers the zero-amount boundary (`amount < 0` vs `<= 0`). | Test `amount = 0`, `-0.01` and `0.01` all behave as specified. |
| SampleBankingApp/Services/TransactionService.cs | 23 | No test covers self-transfer (`fromUserId == toUserId`). | Assert the operation is rejected. |
| SampleBankingApp/Services/TransactionService.cs | 68 | No test covers the deposit bonus rate, which is currently 5% instead of 1%. | Assert `Deposit(100)` credits exactly the expected amount. |
| SampleBankingApp/Services/TransactionService.cs | 65 | No test covers the deposit cap boundary. | Test `amount = 0`, `1000000`, `1000000.01` and negative values. |
| SampleBankingApp/Services/TransactionService.cs | 47-48 | No test covers atomicity when the second balance update fails. | Test that a failure on the recipient update rolls back the sender debit. |
| SampleBankingApp/Services/TransactionService.cs | 77-85 | `IsWithinDailyLimit` is untested and unused; the cap is unenforced. | Test the boundary at exactly `MaxTransactionsPerDay` and wire it into `Transfer`. |
| SampleBankingApp/Services/UserService.cs | 72 | No test covers pagination, which currently has an off-by-one (`page * pageSize`). | Test that `page = 1` returns the first `pageSize` rows and `page = 2` the next block. |
| SampleBankingApp/Services/UserService.cs | 70 | No test covers `pageSize <= 0` or negative `page`. | Test that invalid paging inputs are clamped rather than throwing. |
| SampleBankingApp/Services/UserService.cs | 95-109 | `SearchUsers` swallows all exceptions and returns an empty list; no test distinguishes error from empty. | Test that a DB failure surfaces rather than being masked as "no results". |
| SampleBankingApp/Services/UserService.cs | 38-50 | `UpdateUser` always returns `true`, even for a non-existent id; untested. | Test that zero affected rows returns `false`. |
| SampleBankingApp/Services/UserService.cs | 52-66 | `DeleteUser` always returns `true`; untested. | Test the non-existent-id path. |
| SampleBankingApp/Services/AuthService.cs | 28-59 | `Login` has no tests for SQL injection, the backdoor branch, inactive users, or case sensitivity. | Test injection payloads are rejected, `IsActive = 0` fails, and the backdoor no longer exists. |
| SampleBankingApp/Services/AuthService.cs | 61-66 | `HashPasswordMd5` is untested and uses a broken algorithm. | Replace with a KDF and test that identical passwords produce different salts/hashes. |
| SampleBankingApp/Services/AuthService.cs | 68-89 | `GenerateJwtToken` is untested for claim contents, issuer/audience and expiry. | Test that the token carries `NameIdentifier`, `Name`, `Role` and a short expiry. |
| SampleBankingApp/Services/AuthService.cs | 98-108 | `ValidateToken` returns `true` for any non-empty string and contains unreachable code; untested. | Delete or implement, then test expired and malformed tokens return `false`. |
| SampleBankingApp/Controllers/TransactionController.cs | 26-27 | No test covers a request with a missing or malformed `NameIdentifier` claim. | Test that it returns 401 rather than a 500. |
| SampleBankingApp/Controllers/UserController.cs | 38-69 | No test covers authorization: any authenticated user can update or delete any account. | Test that a non-owner/non-admin receives 403. |
| SampleBankingApp/Controllers/UserController.cs | 50-53 | No test asserts that `ex.Message` is not leaked in the 500 response body. | Test that the response body contains no exception text. |
| SampleBankingApp/Helpers/StringHelper.cs | 11-27 | `IsValidEmail` and `IsValidUsername` are untested and throw on null input. | Test null, empty, 254/255-char emails and 2/3/20/21-char usernames. |
| SampleBankingApp/Helpers/StringHelper.cs | 29-41 | `JoinWithSeparator` (trailing separator bug) and `JoinWithSeparatorFixed` are untested duplicates. | Test both against `string.Join` semantics, then delete the broken one. |
| SampleBankingApp/Helpers/StringHelper.cs | 43-57 | `MaskAccountNumber` and `ObfuscateAccount` are untested and behave differently on short inputs. | Test lengths 0–5 and null for both, then consolidate. |
| SampleBankingApp/Helpers/StringHelper.cs | 65-71 | `IsBlank` is untested and reimplements a BCL method. | Delete and rely on `string.IsNullOrWhiteSpace`. |
| SampleBankingApp/Data/DatabaseHelper.cs | 19-57 | No test verifies that connections are disposed on the exception path. | Add tests using a fault-injecting connection factory, or an integration test against Testcontainers/LocalDB. |
| SampleBankingApp/Program.cs | 20-30 | No test asserts that expired JWTs are rejected (`ValidateLifetime = false`). | Add an integration test posting an expired token and asserting 401. |
| SampleBankingApp/Program.cs | 38 | No test asserts the CORS policy rejects disallowed origins. | Add an integration test with a disallowed `Origin` header. |