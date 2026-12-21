# Peer Code Review — `main` @ 018efc8

## 1. Security Vulnerabilities

| File | Line | Issue | Fix |
|---|---|---|---|
| SampleBankingApp/Services/AuthService.cs | 32 | `Login` interpolates `username` and `hashedPassword` directly into the SQL string, allowing authentication-bypassing SQL injection. | Use a parameterized query (e.g. `DatabaseHelper.ExecuteQuerySafe`) with `@Username`/`@Password` parameters. |
| SampleBankingApp/Data/DatabaseHelper.cs | 29 | `ExecuteQuery` interpolates `tableName` and `whereClause` into the SQL command text. | Remove the method or whitelist table names and parameterize the predicate. |
| SampleBankingApp/Services/UserService.cs | 99 | `SearchUsers` builds `Username LIKE '%{query}%'` and passes it to the interpolating `ExecuteQuery`, enabling LIKE-clause SQL injection. | Use `ExecuteQuerySafe` with a `@Query` parameter and escape `%`/`_` wildcards. |
| SampleBankingApp/Services/UserService.cs | 47 | `UpdateUser` interpolates `email` and `username` into the UPDATE statement. | Parameterize both values. |
| SampleBankingApp/Services/UserService.cs | 61 | `DeleteUser` interpolates `id` into the DELETE statement. | Parameterize the id. |
| SampleBankingApp/Services/TransactionService.cs | 47 | `Transfer` interpolates `newFromBalance` and `fromUserId` into the UPDATE statement. | Parameterize both values. |
| SampleBankingApp/Services/TransactionService.cs | 48 | `Transfer` interpolates `newToBalance` and `toUserId` into the UPDATE statement. | Parameterize both values. |
| SampleBankingApp/Services/TransactionService.cs | 71 | `Deposit` interpolates `amount + interestBonus` and `userId` into the UPDATE statement. | Parameterize both values. |
| SampleBankingApp/Services/TransactionService.cs | 90 | `RecordTransaction` interpolates `fromId`, `toId`, `amount`, `type`, and `description` into the INSERT, so a crafted `description` injects SQL. | Parameterize every value. |
| SampleBankingApp/Services/AuthService.cs | 17 | Hardcoded `AdminBypassPassword = "SuperAdmin2024"` constant is a backdoor credential in source. | Delete the constant and the bypass logic entirely. |
| SampleBankingApp/Services/AuthService.cs | 53-56 | `Login` returns a `SuperAdmin` user for username "admin" plus the hardcoded bypass password, bypassing the database. | Remove the backdoor branch. |
| SampleBankingApp/Data/DatabaseHelper.cs | 16 | Fallback connection string embeds hardcoded `sa` / `Admin1234!` credentials. | Fail fast when the connection string is missing instead of embedding a default. |
| SampleBankingApp/appsettings.json | 3 | Production database credentials (`sa` / `Admin1234!`) are committed to source control. | Move to environment variables or a secret manager and rotate the password. |
| SampleBankingApp/appsettings.json | 6 | JWT signing secret `"mysecretkey"` is weak, committed, and only 11 bytes (below the 128-bit minimum for HMAC-SHA256). | Use a ≥32-byte random secret stored outside source control. |
| SampleBankingApp/appsettings.json | 14 | SMTP password `EmailPass99` is committed to source control. | Move to a secret store and rotate. |
| SampleBankingApp/Services/AuthService.cs | 61-66 | `HashPasswordMd5` stores/verifies passwords with unsalted MD5, which is trivially reversible. | Hash with PBKDF2, bcrypt, or Argon2 with per-user salt. |
| SampleBankingApp/Services/AuthService.cs | 91-96 | A SHA1 password-hashing helper is present in the codebase. | Delete it; SHA1 is unsuitable for password storage. |
| SampleBankingApp/Program.cs | 24 | `ValidateLifetime = false` makes the JWT bearer accept expired tokens forever. | Set `ValidateLifetime = true` (and `RequireExpirationTime = true`). |
| SampleBankingApp/Services/AuthService.cs | 84 | Tokens are issued with a 30-day expiry (`AddDays(30)`). | Issue short-lived tokens (e.g. 15–60 minutes) with refresh tokens. |
| SampleBankingApp/Program.cs | 38 | CORS policy allows any origin, any method, and any header. | Restrict to known frontend origins and required methods/headers. |
| SampleBankingApp/Program.cs | 34 | `UseDeveloperExceptionPage()` is called unconditionally, leaking stack traces in production. | Only enable when `env.IsDevelopment()`. |
| SampleBankingApp/Program.cs | 36 | HTTPS redirection is commented out, so tokens and credentials can travel over HTTP. | Enable `app.UseHttpsRedirection()` and HSTS. |
| SampleBankingApp/Services/EmailService.cs | 29 | `EnableSsl = false` sends SMTP credentials and mail content in cleartext. | Set `EnableSsl = true` (or use STARTTLS on port 587). |
| SampleBankingApp/SampleBankingApp.csproj | 8-9 | `DebugSymbols=true` and `DebugType=full` ship debug symbols in builds. | Restrict full debug symbols to Debug configuration only. |
| SampleBankingApp/Controllers/UserController.cs | 21-29 | `GetUser` performs no ownership or role check, so any authenticated user can read any account including balance (IDOR). | Require `id == currentUserId` or an admin role. |
| SampleBankingApp/Controllers/UserController.cs | 38-54 | `UpdateUser` has no ownership check, so any user can overwrite any account's email/username. | Add an ownership/admin authorization check. |
| SampleBankingApp/Controllers/UserController.cs | 56-69 | `DeleteUser` has no role restriction, so any authenticated user can delete any account. | Add `[Authorize(Roles = "Admin")]`. |
| SampleBankingApp/Controllers/TransactionController.cs | 48-60 | `Refund` performs no ownership check on `transactionId`, so any user can refund any transaction. | Verify the transaction belongs to the calling user. |
| SampleBankingApp/Controllers/UserController.cs | 78-82 | The audit-log endpoint has no admin-role restriction and exposes internal audit data. | Add `[Authorize(Roles = "Admin")]`. |
| SampleBankingApp/Controllers/AuthController.cs | 19-31 | The login endpoint has no rate limiting or account lockout, enabling brute force. | Add rate limiting (e.g. AspNetCoreRateLimit) and temporary lockout on repeated failures. |
| SampleBankingApp/Services/AuthService.cs | 98-103 | `ValidateToken` returns `true` for any non-empty string without validating signature or expiry. | Perform real JWT validation or delete the method. |
| SampleBankingApp/SampleBankingApp.csproj | 15 | `Newtonsoft.Json 12.0.3` is affected by known high-severity deserialization CVEs. | Upgrade to 13.0.3 or later (or use System.Text.Json). |
| SampleBankingApp/SampleBankingApp.csproj | 13 | `Microsoft.AspNetCore.Authentication.JwtBearer 8.0.0` predates multiple security patches in the 8.0.x line. | Upgrade to the latest 8.0.x patch. |
| SampleBankingApp/SampleBankingApp.csproj | 14 | `System.Data.SqlClient 4.8.6` is deprecated and no longer receives security fixes. | Migrate to the latest `Microsoft.Data.SqlClient`. |
| SampleBankingApp/SampleBankingApp.csproj | 16 | `System.IdentityModel.Tokens.Jwt 7.0.0` is outdated relative to patched 7.x/8.x releases. | Upgrade to the latest 8.x. |
| SampleBankingApp/appsettings.json | 3 | `TrustServerCertificate=True` disables TLS certificate validation for the SQL connection. | Remove it and install a trusted certificate on the server. |
| SampleBankingApp/Services/UserService.cs | 45 | The audit log records users' email addresses (PII) in plaintext. | Do not log PII; log user id and action only. |

## 2. Logic Errors

| File | Line | Issue | Fix |
|---|---|---|---|
| SampleBankingApp/Services/TransactionService.cs | 25 | `amount < 0` permits zero-amount transfers. | Change the guard to `amount <= 0`. |
| SampleBankingApp/Services/TransactionService.cs | 42 | The balance check tests `fromBalance >= amount` but the debit is `amount + fee`, so a balance between the two produces a negative account balance. | Check `fromBalance >= totalDebit`. |
| SampleBankingApp/Services/TransactionService.cs | 23 | `Transfer` never rejects a self-transfer (`fromUserId == toUserId`). | Return an error when the two ids are equal. |
| SampleBankingApp/Services/TransactionService.cs | 36-37 | `fromUserTable.Rows[0]` and `toUserTable.Rows[0]` are accessed without checking `Rows.Count`, crashing when the sender or recipient does not exist. | Check `Rows.Count == 0` and return a "user not found" failure. |
| SampleBankingApp/Services/TransactionService.cs | 68 | `Deposit` credits a 5% bonus (`amount * 0.05m * 1`) on every deposit, which is free money and the `* 1` is a leftover magic factor. | Remove the bonus or make it a configured, one-time promotion. |
| SampleBankingApp/Services/TransactionService.cs | 70-73 | `Deposit` credits `amount + interestBonus` to the balance but records only `amount` in the transaction history. | Record the full credited amount. |
| SampleBankingApp/Services/TransactionService.cs | 65-74 | `Deposit` never verifies the user exists, so an UPDATE matching zero rows still returns "Deposit successful". | Check rows affected or fetch the user first. |
| SampleBankingApp/Services/UserService.cs | 72 | `skip = page * pageSize` is an off-by-one: page 1 skips the first `pageSize` rows. | Use `(page - 1) * pageSize`. |
| SampleBankingApp/Controllers/UserController.cs | 32 | No lower-bound validation on `page`, so page 0 or negative produces a wrong or negative OFFSET (SQL error). | Validate `page >= 1` and return 400 otherwise. |
| SampleBankingApp/Services/UserService.cs | 70 | `pageSize` is clamped to a max of 50 but has no minimum, so 0 or negative values break `FETCH NEXT`. | Validate `pageSize >= 1`. |
| SampleBankingApp/Services/TransactionService.cs | 77-85 | `IsWithinDailyLimit` is never called, so the daily transaction cap is not enforced anywhere. | Call it in `Transfer` (inside the transaction) or delete it. |
| SampleBankingApp/Helpers/StringHelper.cs | 29-36 | `JoinWithSeparator` appends the separator after the final item, producing a trailing separator. | Use `string.Join` (the `...Fixed` variant). |
| SampleBankingApp/Helpers/StringHelper.cs | 45-46 | `MaskAccountNumber` returns the account number completely unmasked when it has ≤ 4 characters. | Mask all but the last 4 digits regardless of length, or reject short input. |
| SampleBankingApp/Helpers/StringHelper.cs | 56 | `ObfuscateAccount` uses `account[^4..]`, which throws for strings shorter than 4 characters. | Guard `account.Length < 4` before slicing. |
| SampleBankingApp/Services/AuthService.cs | 98-107 | `ValidateToken` returns `true` before any validation runs, so the remaining checks are unreachable and the method always succeeds. | Validate the token properly or remove the method. |
| SampleBankingApp/Services/TransactionService.cs | 99-103 | `RefundTransaction` is an unimplemented stub that always throws, so the refund endpoint always returns 500. | Implement the refund or remove the endpoint. |
| SampleBankingApp/Services/UserService.cs | 47-49 | `UpdateUser` ignores the rows-affected count, reporting success when the id does not exist. | Return false / throw when zero rows were updated. |
| SampleBankingApp/Services/UserService.cs | 61-65 | `DeleteUser` ignores the rows-affected count, reporting success for a nonexistent id. | Return false / throw when zero rows were deleted. |
| SampleBankingApp/Services/TransactionService.cs | 39-48 | The 0.015 fee is debited from the sender but never recorded as its own transaction, so the fee effectively vanishes from the ledger. | Record a fee transaction or credit the fee to a house account. |
| SampleBankingApp/Services/EmailService.cs | 46-59 | The retry loop re-sends the same `MailMessage` with no delay between attempts and only retries `SmtpException`. | Recreate the message per attempt, add backoff, and decide which exceptions are retryable. |

## 3. Error Handling

| File | Line | Issue | Fix |
|---|---|---|---|
| SampleBankingApp/Services/UserService.cs | 105-108 | `SearchUsers` catches `Exception` and returns an empty list, making a database failure indistinguishable from "no results". | Log the exception and rethrow or return a typed error result. |
| SampleBankingApp/Services/TransactionService.cs | 47-50 | The two balance UPDATEs and the transaction INSERT are not wrapped in a database transaction, so a mid-sequence failure leaves balances inconsistent. | Execute all three writes inside a `SqlTransaction`. |
| SampleBankingApp/Services/TransactionService.cs | 52-57 | The notification email is sent after the DB writes have committed, and if it throws after retries the client receives an error even though the transfer succeeded. | Send the email via a background job/outbox after commit, or catch and log the failure. |
| SampleBankingApp/Controllers/UserController.cs | 50-53 | The catch-all in `UpdateUser` returns the raw `ex.Message` to the HTTP client, leaking internal details. | Return a generic 500 message and log the exception server-side. |
| SampleBankingApp/Controllers/TransactionController.cs | 26-27 | `int.Parse(userIdClaim!)` throws NullReferenceException/FormatException when the NameIdentifier claim is missing. | Null-check the claim and return 401 before parsing. |
| SampleBankingApp/Controllers/TransactionController.cs | 40-41 | `Deposit` has the same unguarded `int.Parse(userIdClaim!)`. | Null-check the claim and return 401. |
| SampleBankingApp/Controllers/AuthController.cs | 19-31 | `Login` has no try/catch, so database exceptions bubble up through the developer exception page. | Catch and return a generic 500 with server-side logging. |
| SampleBankingApp/Services/EmailService.cs | 75-78 | `SendWelcomeEmail` swallows every exception to `Console.WriteLine`, hiding delivery failures. | Log via `ILogger` and define whether failure should propagate. |
| SampleBankingApp/Data/DatabaseHelper.cs | 50-57 | `ExecuteNonQuery` only calls `connection.Close()` on the success path, leaking the connection when `ExecuteNonQuery()` throws. | Use `using` for connection and command. |
| SampleBankingApp/Controllers/UserController.cs | 21-29 | `GetUserById` throws `ArgumentException` for invalid ids, which the controller never catches, yielding a 500 instead of 400. | Catch `ArgumentException` in the action and return `BadRequest`. |
| SampleBankingApp/Controllers/AuthController.cs | 19-31 | No rate limiting or lockout exists on the login endpoint, so credential brute-forcing is unthrottled. | Add per-IP/per-account rate limiting and lockout. |
| SampleBankingApp/Controllers/TransactionController.cs | 51-59 | `Refund` catches `NotImplementedException` and returns a 500 with an internal implementation message. | Implement the refund or return a proper 501 without internals. |
| SampleBankingApp/Services/EmailService.cs | 53-59 | Only `SmtpException` is retried; other failures (e.g. invalid recipient) propagate as raw unhandled exceptions. | Handle expected failure modes explicitly. |
| SampleBankingApp/Services/UserService.cs | 96-108 | The broad try/catch in `SearchUsers` also hides SQL errors caused by the injected query string. | Narrow the catch and log before returning. |

## 4. Resource Leaks

| File | Line | Issue | Fix |
|---|---|---|---|
| SampleBankingApp/Data/DatabaseHelper.cs | 26-34 | `ExecuteQuery` never closes or disposes the connection returned by `GetOpenConnection`, nor the command or adapter. | Wrap connection, command, and adapter in `using` blocks. |
| SampleBankingApp/Data/DatabaseHelper.cs | 50-57 | `ExecuteNonQuery` does not dispose the `SqlCommand`, and `connection.Close()` is skipped if `ExecuteNonQuery()` throws. | Use `using var connection` and `using var command`. |
| SampleBankingApp/Data/DatabaseHelper.cs | 19-24 | `GetOpenConnection` hands an open connection to the caller with no documented disposal contract, and callers leak it. | Refactor helpers to own the connection internally with `using`. |
| SampleBankingApp/Services/AuthService.cs | 34-38 | `Login` opens a `SqlConnection`, `SqlCommand`, and `SqlDataReader` that are never closed or disposed on any path. | Use `using` declarations for all three. |
| SampleBankingApp/Services/EmailService.cs | 16 | A single `SmtpClient` is held as an instance field; `SmtpClient` is not thread-safe and its socket is never released. | Create and dispose a `SmtpClient` per send inside `using`, or implement `IDisposable` on the service. |
| SampleBankingApp/Services/EmailService.cs | 39-43 | The `MailMessage` in `SendTransferNotification` is never disposed. | Declare it with `using`. |
| SampleBankingApp/Services/EmailService.cs | 69 | The `MailMessage` in `SendWelcomeEmail` is never disposed. | Declare it with `using`. |
| SampleBankingApp/Services/EmailService.cs | 89-91 | The `MailMessage` in `SendWelcomeEmailHtml` is never disposed. | Declare it with `using`. |
| SampleBankingApp/Data/DatabaseHelper.cs | 61-64 | `TableExists` does not dispose the `DataTable` returned by `GetSchema`. | Dispose the schema table. |
| SampleBankingApp/Data/DatabaseHelper.cs | 44-47 | `ExecuteQuerySafe` does not dispose the `SqlDataAdapter`. | Dispose the adapter. |

## 5. Null Reference Risks

| File | Line | Issue | Fix |
|---|---|---|---|
| SampleBankingApp/Program.cs | 16, 28 | `jwtSecret` is read from config and passed as `jwtSecret!` to `Encoding.UTF8.GetBytes`, throwing `ArgumentNullException` at startup if the key is missing. | Validate the config value and fail with a clear message. |
| SampleBankingApp/Services/AuthService.cs | 70 | `_config["Jwt:SecretKey"]!` is passed to `Encoding.UTF8.GetBytes` and throws if null. | Null-check before use. |
| SampleBankingApp/Services/AuthService.cs | 81-82 | `Jwt:Issuer` / `Jwt:Audience` config values may be null when constructing the `JwtSecurityToken`. | Validate both are present. |
| SampleBankingApp/Controllers/TransactionController.cs | 26-27 | `User.FindFirst(...)?.Value` is force-unwrapped with `!` and parsed, throwing if the claim is absent. | Null-check `userIdClaim` and return 401. |
| SampleBankingApp/Controllers/TransactionController.cs | 40-41 | Same unguarded claim parse in `Deposit`. | Null-check and return 401. |
| SampleBankingApp/Controllers/AuthController.cs | 20-22 | `request` can be null when the body is empty, causing an NRE on `request.Username`. | Null-check `request` and return 400. |
| SampleBankingApp/Controllers/TransactionController.cs | 24-29, 38-43 | `request` in `Transfer` and `Deposit` is used without a null check. | Add `[Required]`/null checks returning 400. |
| SampleBankingApp/Controllers/UserController.cs | 72-75 | `query` can be null from the query string, producing `LIKE '%%'` which matches every user. | Treat null/empty as 400 or empty result. |
| SampleBankingApp/Helpers/StringHelper.cs | 13 | `IsValidEmail` dereferences `email.Length` with no null check. | Accept `string?` and return false on null. |
| SampleBankingApp/Helpers/StringHelper.cs | 22 | `IsValidUsername` dereferences `username.Length` with no null check. | Accept `string?` and return false on null. |
| SampleBankingApp/Helpers/StringHelper.cs | 45 | `MaskAccountNumber` dereferences `accountNumber.Length` with no null check. | Guard against null. |
| SampleBankingApp/Helpers/StringHelper.cs | 56 | `ObfuscateAccount` throws `ArgumentOutOfRangeException` for accounts shorter than 4 chars. | Guard the length before `account[^4..]`. |
| SampleBankingApp/Services/TransactionService.cs | 36-37 | `Rows[0]` is indexed without checking `Rows.Count` for both user lookups. | Check `Rows.Count == 0` first. |
| SampleBankingApp/Services/TransactionService.cs | 83 | `IsWithinDailyLimit` indexes `table.Rows[0]` without a count check. | Guard `Rows.Count`. |
| SampleBankingApp/Services/EmailService.cs | 22-27 | `_config["Email:SmtpHost"]` may be null (throws in the `SmtpClient` ctor) and username/password may be null in `NetworkCredential`. | Validate all Email config keys at startup. |
| SampleBankingApp/Services/UserService.cs | 47 | `email`/`username` can be null via JSON deserialization and would be interpolated as null into SQL. | Validate non-null/non-empty before the UPDATE. |
| SampleBankingApp/Data/DatabaseHelper.cs | 15-16 | A missing connection string silently falls back to hardcoded credentials instead of failing. | Throw a clear configuration exception when the value is absent. |

## 6. Dead Code

Method-by-method caller scan (controller actions are framework-invoked and therefore not dead):

| File | Line | Issue | Fix |
|---|---|---|---|
| SampleBankingApp/Data/DatabaseHelper.cs | 59 | `TableExists` has no callers anywhere in the source. | Remove it or wire it into schema initialization. |
| SampleBankingApp/Data/DatabaseHelper.cs | 68 | `ExecuteQueryWithParams` has no callers and is marked `[Obsolete]`. | Delete the method. |
| SampleBankingApp/Helpers/StringHelper.cs | 11 | `IsValidEmail` has no callers. | Remove it or use it in `UserService.UpdateUser` validation. |
| SampleBankingApp/Helpers/StringHelper.cs | 20 | `IsValidUsername` has no callers. | Remove it or use it in user validation. |
| SampleBankingApp/Helpers/StringHelper.cs | 29 | `JoinWithSeparator` has no callers and is the broken duplicate of the `Fixed` variant. | Delete the broken version. |
| SampleBankingApp/Helpers/StringHelper.cs | 38 | `JoinWithSeparatorFixed` has no callers. | Remove it or use it. |
| SampleBankingApp/Helpers/StringHelper.cs | 43 | `MaskAccountNumber` has no callers. | Remove it or use it when returning account data. |
| SampleBankingApp/Helpers/StringHelper.cs | 54 | `ObfuscateAccount` has no callers and duplicates `MaskAccountNumber`. | Keep one masking implementation and delete the other. |
| SampleBankingApp/Helpers/StringHelper.cs | 59 | `ToTitleCase` has no callers. | Remove it. |
| SampleBankingApp/Helpers/StringHelper.cs | 65 | `IsBlank` has no callers and reimplements `string.IsNullOrWhiteSpace`. | Delete it and use the BCL method. |
| SampleBankingApp/Services/AuthService.cs | 91 | `HashPasswordSha1` has no callers. | Delete it. |
| SampleBankingApp/Services/AuthService.cs | 98 | `ValidateToken` has no callers and contains unreachable code after its `return true`. | Delete the method. |
| SampleBankingApp/Services/EmailService.cs | 63 | `SendWelcomeEmail` has no callers. | Wire it into user creation or remove it. |
| SampleBankingApp/Services/EmailService.cs | 86 | `SendWelcomeEmailHtml` has no callers (its only callee, `BuildHtmlTemplate`, exists solely to serve it). | Remove both or wire them up. |
| SampleBankingApp/Services/TransactionService.cs | 77 | `IsWithinDailyLimit` has no callers, so the daily limit is never enforced. | Call it inside `Transfer` or delete it. |
| SampleBankingApp/Services/TransactionService.cs | 94 | `FormatCurrency` has no callers. | Remove it or use it in user-facing messages. |
| SampleBankingApp/Services/TransactionService.cs | 102 | `RefundTransaction` throws `NotImplementedException` in production-called code (invoked by the controller). | Implement it or remove the endpoint. |
| SampleBankingApp/Services/AuthService.cs | 105-107 | Code after the unconditional `return true` in `ValidateToken` is unreachable. | Remove the dead statements. |
| SampleBankingApp/Helpers/StringHelper.cs | 29-41 | Duplicate join implementations exist side by side, with the broken one alongside the fixed one. | Keep only `string.Join`-based version. |
| SampleBankingApp/Data/DatabaseHelper.cs | 26-78 | Three overlapping query methods exist (`ExecuteQuery`, `ExecuteQuerySafe`, `ExecuteQueryWithParams`) with different safety levels and only the unsafe/obsolete ones are partially used. | Consolidate on a single parameterized helper. |

## 7. Magic Strings and Numbers

| File | Line | Issue | Fix |
|---|---|---|---|
| SampleBankingApp/Services/TransactionService.cs | 65 | The `1000000` deposit cap is an inline literal. | Promote to a named constant or config value. |
| SampleBankingApp/Services/TransactionService.cs | 68 | The `0.05m` bonus rate and the stray `* 1` are inline magic numbers. | Name the constant or move to configuration. |
| SampleBankingApp/Services/UserService.cs | 22, 42, 55 | The `1000000` user-id upper bound is repeated in three methods (six comparisons total). | Extract a shared constant/validator. |
| SampleBankingApp/Services/UserService.cs | 70 | The `50` page-size cap is an inline literal. | Named constant. |
| SampleBankingApp/Controllers/UserController.cs | 32 | Default `pageSize = 20` is an inline literal. | Named constant. |
| SampleBankingApp/Helpers/StringHelper.cs | 13 | `254` email-length limit is a magic number. | Named constant. |
| SampleBankingApp/Helpers/StringHelper.cs | 22 | `3` and `20` username-length bounds are magic numbers. | Named constants. |
| SampleBankingApp/Services/EmailService.cs | 24 | `"25"` fallback SMTP port is a hardcoded default. | Move to configuration with a documented default. |
| SampleBankingApp/Services/EmailService.cs | 40, 69, 89 | `"notifications@company.com"` from-address is hardcoded in three places. | Single constant or config value. |
| SampleBankingApp/Services/EmailService.cs | 67 | `"support@company.com"` is hardcoded inside the email body. | Config value. |
| SampleBankingApp/Services/AuthService.cs | 32 | `"Users"` table name and `IsActive = 1` are inline literals. | Named constants. |
| SampleBankingApp/Services/AuthService.cs | 53 | `"admin"` username literal for the backdoor. | Remove with the backdoor. |
| SampleBankingApp/Services/AuthService.cs | 84 | `AddDays(30)` token lifetime is a magic number. | Configuration-driven expiry. |
| SampleBankingApp/Services/TransactionService.cs | 90 | `'Completed'` status is an inline string literal. | Enum or constant. |
| SampleBankingApp/Program.cs | 16, 26-28 and SampleBankingApp/Services/AuthService.cs | 70, 81-82 | The config keys `"Jwt:SecretKey"`, `"Jwt:Issuer"`, `"Jwt:Audience"` are repeated across files. | Shared static key-name class. |
| SampleBankingApp/appsettings.json | 7-8 | Issuer and audience are both the literal `"BankingApp"`, giving no audience separation. | Use distinct, meaningful values. |
| SampleBankingApp/Data/DatabaseHelper.cs | 16 | A full fallback connection string (with credentials) is hardcoded in source. | Remove the fallback entirely. |
| SampleBankingApp/Services/UserService.cs | 45, 64 | Audit-log message formats are inline interpolated strings. | Shared format constant. |
| SampleBankingApp/SampleBankingApp.csproj | 13-16 | Package versions are pinned to old, vulnerable releases. | Update all four packages. |

## 8. Anti-patterns and Code Quality

| File | Line | Issue | Fix |
|---|---|---|---|
| SampleBankingApp/Helpers/StringHelper.cs | 31-35 | `JoinWithSeparator` concatenates strings inside a foreach loop (O(n²)). | Use `string.Join`. |
| SampleBankingApp/Services/UserService.cs | 87-92 | `GetAuditReport` builds the report with `report += entry` inside a loop (O(n²)). | Use `string.Join` or `StringBuilder`. |
| SampleBankingApp/Helpers/StringHelper.cs | 16, 25 | `new Regex(...)` is constructed on every call in `IsValidEmail` and `IsValidUsername`. | Declare `static readonly Regex` with `RegexOptions.Compiled`. |
| SampleBankingApp/Services/UserService.cs | 10-11 | Static mutable `_auditLog` and `_requestCount` are shared across all threads with no synchronization. | Use `ConcurrentQueue`/`Interlocked` or remove the static state. |
| SampleBankingApp/Helpers/StringHelper.cs | 65-71 | `IsBlank` reimplements `string.IsNullOrWhiteSpace`. | Call the BCL method. |
| SampleBankingApp/Data/DatabaseHelper.cs | 19-24 | `GetOpenConnection` leaks resource ownership to callers with no documented disposal contract. | Document the contract or refactor so helpers own and dispose connections internally. |
| SampleBankingApp/Services/UserService.cs | 20-23, 40-43, 54-57 | The identical `id <= 0` / `id > 1000000` validation block is duplicated in `GetUserById`, `UpdateUser`, and `DeleteUser`. | Extract a single `ValidateUserId` helper. |
| SampleBankingApp/Services/TransactionService.cs | 23-61 | `Transfer` carries five responsibilities (validation, user lookup, fee/balance math, two DB writes plus audit insert, email notification) in one method. | Split into `ValidateTransfer`, `GetBalance`, `ApplyTransfer` (in a transaction), and `NotifyTransfer` helpers. |
| SampleBankingApp/Controllers/TransactionController.cs | 26-27, 40-41 | Claim extraction and `int.Parse` are duplicated in every action. | Extract a `GetCurrentUserId()` private helper returning 401 on failure. |
| SampleBankingApp/Helpers/StringHelper.cs | 43-57 | `MaskAccountNumber` and `ObfuscateAccount` duplicate account-masking logic with inconsistent behavior. | Keep a single, tested implementation. |
| SampleBankingApp/Data/DatabaseHelper.cs | 26-78 | Three overlapping data-access methods with different safety guarantees invite misuse. | Consolidate into one parameterized API. |
| SampleBankingApp/Services/AuthService.cs | 28-59 | `Login` mixes SQL construction, hashing, result mapping, and the admin backdoor in one method. | Split into `Authenticate` and `MapUser` helpers and remove the backdoor. |
| SampleBankingApp/Services/EmailService.cs | 45-60 | The retry loop has no delay/backoff and reuses a single `MailMessage` across attempts. | Recreate the message per attempt and add exponential backoff. |
| SampleBankingApp/Services/UserService.cs | 95-109 | `SearchUsers` mixes query construction, execution, row mapping, and silent error swallowing. | Split into query/execute/map layers with explicit error handling. |
| SampleBankingApp/Program.cs | 38 | The CORS policy is defined inline in `Program.cs` rather than as a named, configurable policy. | Define a named CORS policy bound to configuration. |

## 9. Configuration Issues

| File | Line | Issue | Fix |
|---|---|---|---|
| SampleBankingApp/Program.cs | 34 | `UseDeveloperExceptionPage()` is unconditional, exposing stack traces in production. | Guard with `if (app.Environment.IsDevelopment())`. |
| SampleBankingApp/Program.cs | 24 | `ValidateLifetime = false` on JWT validation accepts expired tokens. | Set to `true`. |
| SampleBankingApp/Program.cs | 36 | HTTPS redirection is commented out. | Enable `UseHttpsRedirection()` and `UseHsts()`. |
| SampleBankingApp/Program.cs | 38 | CORS allows any origin, method, and header. | Restrict to trusted origins. |
| SampleBankingApp/appsettings.json | 17-21 | Log level is `Debug` for Default, Microsoft, and System namespaces, which is inappropriate for production. | Use `Information`/`Warning` and add an `appsettings.Production.json` override. |
| SampleBankingApp/appsettings.json | 3, 6, 14 | Secrets (DB password, JWT key, SMTP password) live in the committed `appsettings.json` and no `appsettings.Production.json` or environment-specific overrides exist. | Add environment-specific config files and externalize secrets. |
| SampleBankingApp/SampleBankingApp.csproj | 8-9 | `DebugSymbols=true` / `DebugType=full` apply to all build configurations. | Restrict to the Debug configuration. |
| SampleBankingApp/SampleBankingApp.csproj | 13 | `Microsoft.AspNetCore.Authentication.JwtBearer 8.0.0` is outdated. | Upgrade to the latest 8.0.x patch release. |
| SampleBankingApp/SampleBankingApp.csproj | 14 | `System.Data.SqlClient 4.8.6` is deprecated and unpatched. | Migrate to `Microsoft.Data.SqlClient` latest. |
| SampleBankingApp/SampleBankingApp.csproj | 15 | `Newtonsoft.Json 12.0.3` carries known CVEs. | Upgrade to 13.0.3+. |
| SampleBankingApp/SampleBankingApp.csproj | 16 | `System.IdentityModel.Tokens.Jwt 7.0.0` is outdated. | Upgrade to the latest 8.x. |
| SampleBankingApp/appsettings.json | 3 | `TrustServerCertificate=True` disables SQL Server TLS certificate validation. | Remove and configure proper certificates. |
| SampleBankingApp/appsettings.json | 6 | The JWT secret is 11 bytes, below the 128-bit minimum for HMAC-SHA256, so token signing will throw at runtime. | Provide a ≥32-byte secret. |
| SampleBankingApp/appsettings.json | 23 | `AllowedHosts: "*"` permits any Host header. | Restrict to known hosts. |
| SampleBankingApp/Services/EmailService.cs | 29 | SMTP SSL is disabled by hardcoded `EnableSsl = false` rather than configuration. | Make it configurable and default to `true`. |

## 10. Missing Unit Tests

No test project exists anywhere in the repository (no `*.Tests` project, no test SDK reference), so none of the financial, auth, or pagination logic is covered. Most critical methods and scenarios to test first:

| File | Line | Issue | Fix |
|---|---|---|---|
| SampleBankingApp/Services/TransactionService.cs | 42-48 | `Transfer` with balance exactly equal to `amount` but below `amount + fee` must be rejected (currently produces a negative balance). | Add a boundary unit test asserting rejection when `balance < amount + fee`. |
| SampleBankingApp/Services/TransactionService.cs | 25 | `Transfer` with `amount == 0` and negative amounts must be rejected. | Add tests for 0, -0.01, and negative amounts. |
| SampleBankingApp/Services/TransactionService.cs | 23 | Self-transfer (`fromUserId == toUserId`) must be rejected. | Add a self-transfer test. |
| SampleBankingApp/Services/TransactionService.cs | 36-37 | `Transfer` to a nonexistent `toUserId` must return a graceful failure, not crash on `Rows[0]`. | Add a missing-recipient test. |
| SampleBankingApp/Services/TransactionService.cs | 90 | `RecordTransaction` with a `description` containing a quote must not alter SQL semantics. | Add a parameterization/injection test. |
| SampleBankingApp/Services/TransactionService.cs | 47-50 | A failure between the two UPDATEs must roll back both (atomicity). | Add a fault-injection test with a mocked failing second write. |
| SampleBankingApp/Services/TransactionService.cs | 63-75 | `Deposit` boundary tests: 0, -1, 1000000, 1000000.01, and nonexistent user. | Add boundary-value tests for the cap and user existence. |
| SampleBankingApp/Services/TransactionService.cs | 68 | The 5% deposit bonus calculation must be verified or removed. | Add a test pinning the credited amount. |
| SampleBankingApp/Services/UserService.cs | 68-83 | `GetUsersPage` page 1 must return the first page (off-by-one at `page * pageSize`), plus page 0, negative page, pageSize 0, and pageSize 51. | Add pagination boundary tests. |
| SampleBankingApp/Services/AuthService.cs | 32 | `Login` with username `' OR '1'='1 --` must fail. | Add SQL-injection authentication tests. |
| SampleBankingApp/Services/AuthService.cs | 53-56 | The admin backdoor must be verified absent. | Add a test that the bypass password no longer authenticates. |
| SampleBankingApp/Services/AuthService.cs | 68-89 | `GenerateJwtToken` claims, issuer/audience, and expiry must be validated. | Add token-content and expiry tests. |
| SampleBankingApp/Services/UserService.cs | 95-109 | `SearchUsers` with `'`, `%`, `_` in the query must not inject or swallow errors. | Add injection and error-propagation tests. |
| SampleBankingApp/Controllers/UserController.cs | 21-69 | `GetUser`/`UpdateUser`/`DeleteUser` must enforce ownership or admin role. | Add authorization tests per endpoint. |
| SampleBankingApp/Helpers/StringHelper.cs | 11-27 | `IsValidEmail`/`IsValidUsername` must handle null input. | Add null-input tests. |
| SampleBankingApp/Helpers/StringHelper.cs | 43-57 | `MaskAccountNumber`/`ObfuscateAccount` with lengths 0–4 must not throw or leak full numbers. | Add short-string tests. |
| SampleBankingApp/Helpers/StringHelper.cs | 29-36 | `JoinWithSeparator` must not emit a trailing separator. | Add expected-output tests. |
| SampleBankingApp/Controllers/AuthController.cs | 19-31 | Login must be rate-limited/locked out after repeated failures. | Add brute-force throttling tests. |
| SampleBankingApp/Services/EmailService.cs | 34-61 | `SendTransferNotification` retry-then-fail behavior after the DB commit must be defined and tested. | Add retry/failure-semantics tests. |
| SampleBankingApp/Data/DatabaseHelper.cs | 26-34 | `ExecuteQuery` with a malicious `tableName`/`whereClause` must be impossible once removed/parameterized. | Add injection tests for the data-access layer. |