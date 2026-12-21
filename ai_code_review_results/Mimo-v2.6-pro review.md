# Code Review Report — `main` @ `6ce8065f`

## 1. Security Vulnerabilities

| File | Line | Issue | Fix |
|---|---|---|---|
| SampleBankingApp/Services/AuthService.cs | 32 | `Login` builds the SELECT with `$"... Username = '{username}' AND Password = '{hashedPassword}' ..."` allowing SQL injection via the username field. | Rewrite `Login` to use `ExecuteQuerySafe` with `@Username`/`@Password` parameters. |
| SampleBankingApp/Services/AuthService.cs | 17 | `AdminBypassPassword` constant `"SuperAdmin2024"` is a hardcoded backdoor credential in source. | Delete the bypass entirely and require real authentication for admin accounts. |
| SampleBankingApp/Services/AuthService.cs | 53 | `Login` compares `password == AdminBypassPassword` in plaintext, creating a second authentication path that ignores the database. | Remove the plaintext comparison branch from `Login`. |
| SampleBankingApp/Services/AuthService.cs | 61 | `HashPasswordMd5` uses unsalted MD5 for password storage, which is trivially brute-forced. | Replace with `PasswordHasher<T>` (PBKDF2/bcrypt/Argon2) with a per-user salt. |
| SampleBankingApp/Services/AuthService.cs | 91 | `HashPasswordSha1` uses unsalted SHA1 for password storage. | Delete `HashPasswordSha1` and use a proper password hashing algorithm. |
| SampleBankingApp/Services/AuthService.cs | 84 | `GenerateJwtToken` sets `expires: DateTime.UtcNow.AddDays(30)`, an excessively long-lived bearer token. | Reduce expiry to minutes/hours and issue a refresh token. |
| SampleBankingApp/Services/AuthService.cs | 70 | `GenerateJwtToken` reads `_config["Jwt:SecretKey"]!` and feeds a 10-character secret (`"mysecretkey"`) to HMAC-SHA256. | Require a 256-bit+ secret from a secret store and fail fast if absent. |
| SampleBankingApp/Services/AuthService.cs | 98 | `ValidateToken` returns `true` for any non-empty string without verifying signature, issuer, or expiry. | Delete `ValidateToken` and rely on the JWT bearer middleware, or validate with `TokenValidationParameters`. |
| SampleBankingApp/Services/EmailService.cs | 29 | `EmailService` constructor sets `EnableSsl = false` on the `SmtpClient`, sending credentials in cleartext. | Set `EnableSsl = true` and make it configurable. |
| SampleBankingApp/Services/EmailService.cs | 25 | `EmailService` constructor builds `NetworkCredential` from `_config["Email:Username"]`/`_config["Email:Password"]` which are committed plaintext secrets. | Move SMTP credentials to a secret store or user-secrets. |
| SampleBankingApp/Services/TransactionService.cs | 47 | `Transfer` interpolates `newFromBalance` and `fromUserId` into an UPDATE statement. | Use `ExecuteQuerySafe` with `@Balance`/`@Id` parameters. |
| SampleBankingApp/Services/TransactionService.cs | 48 | `Transfer` interpolates `newToBalance` and `toUserId` into an UPDATE statement. | Use `ExecuteQuerySafe` with `@Balance`/`@Id` parameters. |
| SampleBankingApp/Services/TransactionService.cs | 70 | `Deposit` interpolates `amount + interestBonus` and `userId` into an UPDATE statement. | Use `ExecuteQuerySafe` with `@Amount`/`@Id` parameters. |
| SampleBankingApp/Services/TransactionService.cs | 89 | `RecordTransaction` interpolates `fromId`, `toId`, `amount`, `type`, and `description` into an INSERT, allowing SQL injection through `TransferRequest.Description`. | Use `ExecuteQuerySafe` with named parameters for every value. |
| SampleBankingApp/Services/UserService.cs | 47 | `UpdateUser` interpolates `email` and `username` into an UPDATE statement, allowing SQL injection. | Use `ExecuteQuerySafe` with `@Email`/`@Username`/`@Id` parameters. |
| SampleBankingApp/Services/UserService.cs | 61 | `DeleteUser` interpolates `id` into a DELETE statement. | Use `ExecuteQuerySafe` with an `@Id` parameter. |
| SampleBankingApp/Services/UserService.cs | 99 | `SearchUsers` passes `$"Username LIKE '%{query}%'"` as a raw `whereClause`, allowing SQL injection through the search box. | Use `ExecuteQuerySafe` with `@Query` and `LIKE @Query` plus explicit wildcard escaping. |
| SampleBankingApp/Data/DatabaseHelper.cs | 29 | `ExecuteQuery` interpolates `tableName` and `whereClause` directly into `SELECT * FROM {tableName} WHERE {whereClause}`. | Remove `ExecuteQuery` or restrict `tableName` to a whitelist and require parameterized predicates. |
| SampleBankingApp/Data/DatabaseHelper.cs | 50 | `ExecuteNonQuery` accepts a raw `sql` string and is the sink used by every interpolated call site. | Change the signature to accept a parameterized `SqlCommand` or a `Dictionary<string,object>` of parameters. |
| SampleBankingApp/Data/DatabaseHelper.cs | 16 | `DatabaseHelper` constructor falls back to `"Server=localhost;...User Id=sa;Password=Admin1234!;"`, a hardcoded sa credential. | Throw if the connection string is missing instead of substituting credentials. |
| SampleBankingApp/Data/DatabaseHelper.cs | 68 | `ExecuteQueryWithParams` is marked `[Obsolete]` but still present and callable. | Delete `ExecuteQueryWithParams`. |
| SampleBankingApp/Controllers/UserController.cs | 21 | `GetUser` has no ownership or role check, so any authenticated user can read any other user's balance and email. | Add `[Authorize(Roles="Admin")]` or compare `id` to the caller's `NameIdentifier` claim. |
| SampleBankingApp/Controllers/UserController.cs | 38 | `UpdateUser` has no ownership or role check, so any authenticated user can change any account's email and username. | Add an ownership check against `ClaimTypes.NameIdentifier` or restrict to admins. |
| SampleBankingApp/Controllers/UserController.cs | 56 | `DeleteUser` has no role check, so any authenticated user can delete any account. | Add `[Authorize(Roles="Admin")]`. |
| SampleBankingApp/Controllers/UserController.cs | 78 | `GetAuditLog` exposes the audit trail to every authenticated user with no role restriction. | Add `[Authorize(Roles="Admin")]`. |
| SampleBankingApp/Controllers/TransactionController.cs | 48 | `Refund` accepts any `transactionId` with no ownership or role check. | Restrict to admins or verify the caller owns the transaction. |
| SampleBankingApp/Controllers/AuthController.cs | 19 | `Login` has no rate limiting, lockout, or lockout delay, enabling credential stuffing. | Add ASP.NET Core rate limiting and a failed-attempt lockout. |
| SampleBankingApp/Models/User.cs | 7 | `User.Password` is a public settable property on a model that is serialized back to clients by `UserController.GetUser`. | Remove `Password` from the API-facing model or mark it `[JsonIgnore]`. |
| SampleBankingApp/Program.cs | 24 | `TokenValidationParameters.ValidateLifetime = false` means expired JWTs are accepted forever. | Set `ValidateLifetime = true`. |
| SampleBankingApp/Program.cs | 28 | `Encoding.UTF8.GetBytes(jwtSecret!)` uses the null-forgiving operator on an unvalidated config value. | Throw at startup if `Jwt:SecretKey` is null or shorter than 32 bytes. |
| SampleBankingApp/Program.cs | 34 | `app.UseDeveloperExceptionPage()` is called unconditionally and leaks stack traces in production. | Wrap in `if (app.Environment.IsDevelopment())` and add `UseExceptionHandler` otherwise. |
| SampleBankingApp/Program.cs | 36 | `app.UseHttpsRedirection()` is commented out, so the API serves plaintext. | Uncomment `UseHttpsRedirection` and enforce HSTS. |
| SampleBankingApp/Program.cs | 38 | `UseCors(policy => policy.AllowAnyOrigin().AllowAnyMethod().AllowAnyHeader())` is a fully open CORS policy. | Restrict to an explicit origin allow-list and required methods. |
| SampleBankingApp/appsettings.json | 3 | Production connection string with `User Id=sa;Password=Admin1234!` is committed to source control. | Rotate the password immediately and move the string to a secret store. |
| SampleBankingApp/appsettings.json | 6 | JWT signing secret `"mysecretkey"` is committed to source control and is far too short. | Rotate the key and load it from a secret store. |
| SampleBankingApp/appsettings.json | 14 | SMTP password `"EmailPass99"` is committed to source control. | Rotate the password and load it from a secret store. |
| SampleBankingApp/SampleBankingApp.csproj | 8 | `<DebugSymbols>true</DebugSymbols>` forces debug symbols in all build configurations. | Set `DebugSymbols` only for `Debug` configurations. |
| SampleBankingApp/SampleBankingApp.csproj | 9 | `<DebugType>full</DebugType>` embeds full debug information including paths in release output. | Use `DebugType=portable` or `none` for release builds. |

## 2. Logic Errors

| File | Line | Issue | Fix |
|---|---|---|---|
| SampleBankingApp/Services/TransactionService.cs | 25 | `Transfer` rejects only `amount < 0`, so a zero-value transfer is accepted and still incurs work. | Change the guard to `amount <= 0`. |
| SampleBankingApp/Services/TransactionService.cs | 42 | `Transfer` checks `fromBalance >= amount` but then debits `totalDebit = amount + fee`, allowing the sender's balance to go negative. | Compare `fromBalance >= totalDebit`. |
| SampleBankingApp/Services/TransactionService.cs | 23 | `Transfer` has no self-transfer check, so `fromUserId == toUserId` credits the same row it debits and corrupts the balance. | Return an error when `fromUserId == toUserId`. |
| SampleBankingApp/Services/TransactionService.cs | 36 | `Transfer` reads `fromUserTable.Rows[0]` without verifying the sender exists or is active. | Return "user not found" when `Rows.Count == 0` or `IsActive` is false. |
| SampleBankingApp/Services/TransactionService.cs | 37 | `Transfer` reads `toUserTable.Rows[0]` without verifying the recipient exists, so an unknown `ToUserId` throws instead of returning a message. | Return "recipient not found" when `Rows.Count == 0`. |
| SampleBankingApp/Services/TransactionService.cs | 68 | `Deposit` computes `interestBonus = amount * 0.05m * 1`, applying a 5% bonus with a placeholder `* 1` period multiplier that looks like a wrong constant. | Confirm the intended rate and period, and move both to named configuration. |
| SampleBankingApp/Services/TransactionService.cs | 73 | `Deposit` records `RecordTransaction(0, userId, amount, ...)` but credits `amount + interestBonus`, so the ledger does not reconcile with the balance. | Record `amount + interestBonus` or add a separate bonus transaction row. |
| SampleBankingApp/Services/TransactionService.cs | 77 | `IsWithinDailyLimit` is never called, so `MaxTransactionsPerDay` is never enforced on `Transfer` or `Deposit`. | Call `IsWithinDailyLimit` at the start of `Transfer` and `Deposit`. |
| SampleBankingApp/Services/TransactionService.cs | 90 | `RecordTransaction` interpolates `'{description}'` where `description` is nullable, producing an empty string instead of SQL `NULL`. | Emit `NULL` when `description` is null, or use a parameter. |
| SampleBankingApp/Services/TransactionService.cs | 99 | `RefundTransaction` always throws `NotImplementedException`, so `POST /api/transaction/refund/{id}` can never succeed. | Implement the refund or remove the endpoint. |
| SampleBankingApp/Services/UserService.cs | 72 | `GetUsersPage` computes `int skip = page * pageSize`, which skips the first page entirely for 1-based `page`. | Use `(page - 1) * pageSize`. |
| SampleBankingApp/Services/UserService.cs | 70 | `GetUsersPage` caps `pageSize` at 50 but never validates `page` or a lower bound on `pageSize`, so `pageSize=0` or negative `page` produce nonsense offsets. | Validate `page >= 1` and `1 <= pageSize <= 50`. |
| SampleBankingApp/Services/UserService.cs | 22 | `GetUserById` rejects `id > 1000000` with an arbitrary upper bound that will silently break once real IDs exceed it. | Remove the artificial upper bound and rely on the database. |
| SampleBankingApp/Services/UserService.cs | 42 | `UpdateUser` applies the same arbitrary `id > 1000000` upper bound. | Remove the artificial upper bound. |
| SampleBankingApp/Services/UserService.cs | 56 | `DeleteUser` applies the same arbitrary `id > 1000000` upper bound. | Remove the artificial upper bound. |
| SampleBankingApp/Services/UserService.cs | 49 | `UpdateUser` always returns `true`, so the return value carries no information. | Change the return type to `void` or return whether a row was actually updated. |
| SampleBankingApp/Services/UserService.cs | 65 | `DeleteUser` always returns `true` even when zero rows were deleted. | Return `rowsAffected > 0`. |
| SampleBankingApp/Services/UserService.cs | 95 | `SearchUsers` does not validate `query`, so an empty or wildcard-only query returns the whole user table. | Reject null/empty `query` and escape `%` and `_` in the LIKE pattern. |
| SampleBankingApp/Services/AuthService.cs | 55 | `Login`'s admin bypass returns `new User { Id = 0, ... }`, a nonsensical primary key that will break `ClaimTypes.NameIdentifier` consumers. | Remove the bypass; if kept, look up a real admin row. |
| SampleBankingApp/Services/AuthService.cs | 65 | `HashPasswordMd5` returns lowercase hex while `HashPasswordSha1` returns uppercase hex, so hashes are not comparable across the two helpers. | Delete `HashPasswordSha1` and use one canonical representation. |
| SampleBankingApp/Helpers/StringHelper.cs | 33 | `JoinWithSeparator` appends `separator` after every item including the last, producing a trailing separator unlike `string.Join`. | Delete `JoinWithSeparator` and use `JoinWithSeparatorFixed`. |
| SampleBankingApp/Helpers/StringHelper.cs | 56 | `ObfuscateAccount` uses `account[^4..]` which throws on accounts shorter than 4 characters, unlike `MaskAccountNumber` which handles that case. | Guard `account.Length <= 4` before slicing. |
| SampleBankingApp/Helpers/StringHelper.cs | 43 | `MaskAccountNumber` and `ObfuscateAccount` produce different masking formats for the same concept. | Keep one masking helper and delete the other. |
| SampleBankingApp/Controllers/TransactionController.cs | 27 | `Transfer` calls `int.Parse(userIdClaim!)` which throws `FormatException`/`ArgumentNullException` if the claim is missing or malformed. | Use `int.TryParse` and return `Unauthorized` on failure. |
| SampleBankingApp/Controllers/TransactionController.cs | 41 | `Deposit` calls `int.Parse(userIdClaim!)` with the same unguarded parse. | Use `int.TryParse` and return `Unauthorized` on failure. |
| SampleBankingApp/Controllers/UserController.cs | 32 | `GetUsers` defaults `pageSize = 20` but never validates `page`, so `page=0` or negative values reach the service. | Validate `page >= 1` in the action or the service. |

## 3. Error Handling

| File | Line | Issue | Fix |
|---|---|---|---|
| SampleBankingApp/Services/UserService.cs | 105 | `SearchUsers` catches broad `Exception` and returns `new List<User>()`, so callers cannot distinguish "no matches" from a database failure. | Let the exception propagate or return a result type that carries the error. |
| SampleBankingApp/Services/EmailService.cs | 75 | `SendWelcomeEmail` catches broad `Exception` and swallows it with `Console.WriteLine`, hiding delivery failures. | Log via `ILogger` and rethrow or surface a delivery status. |
| SampleBankingApp/Services/EmailService.cs | 56 | `SendTransferNotification` writes retry failures to `Console.WriteLine` instead of `ILogger`. | Inject `ILogger<EmailService>` and use `_logger.LogWarning`. |
| SampleBankingApp/Services/EmailService.cs | 77 | `SendWelcomeEmail` writes failures to `Console.WriteLine` instead of `ILogger`. | Inject `ILogger<EmailService>` and use `_logger.LogError`. |
| SampleBankingApp/Services/EmailService.cs | 86 | `SendWelcomeEmailHtml` has no error handling at all, unlike `SendWelcomeEmail`, so failures surface as unhandled 500s. | Wrap the send in the same retry/logging pattern as `SendTransferNotification`. |
| SampleBankingApp/Services/TransactionService.cs | 47 | `Transfer` performs two UPDATEs, one INSERT, and one email send with no database transaction, so a failure mid-sequence leaves balances inconsistent. | Wrap the writes in a `SqlTransaction`/`TransactionScope`. |
| SampleBankingApp/Services/TransactionService.cs | 52 | `Transfer` calls `SendTransferNotification` after the balance writes have committed, so an SMTP failure makes a successful transfer report as failed. | Send the email after returning success, or move it to a background queue. |
| SampleBankingApp/Services/TransactionService.cs | 70 | `Deposit` performs an UPDATE and an INSERT with no transaction, so the ledger row can be lost while the balance is credited. | Wrap both writes in a single transaction. |
| SampleBankingApp/Controllers/UserController.cs | 52 | `UpdateUser`'s generic `catch` returns `StatusCode(500, ex.Message)`, leaking raw exception text to the client. | Return a generic message and log the exception. |
| SampleBankingApp/Controllers/UserController.cs | 48 | `UpdateUser`'s `ArgumentException` handler returns `BadRequest(ex.Message)`, exposing internal validation text. | Return a stable error code and message. |
| SampleBankingApp/Controllers/UserController.cs | 50 | `DeleteUser` catches broad `Exception` and collapses every failure into a 500. | Catch specific exceptions and return appropriate status codes. |
| SampleBankingApp/Controllers/UserController.cs | 24 | `GetUser` does not catch the `ArgumentException` thrown by `UserService.GetUserById`, so invalid IDs produce an unhandled 500. | Catch `ArgumentException` and return `BadRequest`. |
| SampleBankingApp/Controllers/TransactionController.cs | 56 | `Refund` catches only `NotImplementedException`; any other exception escapes as a 500 with a developer stack trace. | Catch `Exception`, log it, and return a generic 500 body. |
| SampleBankingApp/Controllers/AuthController.cs | 19 | `Login` has no rate limiting or account lockout, allowing unlimited password guesses. | Add `AddRateLimiter` and a failed-attempt counter with lockout. |
| SampleBankingApp/Services/AuthService.cs | 34 | `Login` has no try/catch around `connection.Open()`/`ExecuteReader()`, so a DB outage surfaces as an unhandled 500 rather than a clean 503. | Wrap in try/catch and return a controlled failure. |
| SampleBankingApp/Data/DatabaseHelper.cs | 54 | `ExecuteNonQuery` calls `connection.Close()` only on the success path, so any exception from `ExecuteNonQuery()` leaks the connection. | Use `using` declarations or a `finally` block. |
| SampleBankingApp/Data/DatabaseHelper.cs | 26 | `ExecuteQuery` never closes the connection on any path, so every call leaks a pooled connection. | Wrap the connection in a `using` block. |

## 4. Resource Leaks

| File | Line | Issue | Fix |
|---|---|---|---|
| SampleBankingApp/Services/AuthService.cs | 34 | `Login` creates `new SqlConnection(...)` and opens it but never closes or disposes it. | Wrap the connection in a `using` declaration. |
| SampleBankingApp/Services/AuthService.cs | 37 | `Login` creates `new SqlCommand(sql, connection)` which is never disposed. | Wrap the command in a `using` declaration. |
| SampleBankingApp/Services/AuthService.cs | 38 | `Login` creates `command.ExecuteReader()` whose `SqlDataReader` is never closed or disposed. | Wrap the reader in a `using` declaration. |
| SampleBankingApp/Data/DatabaseHelper.cs | 19 | `GetOpenConnection` returns a live `SqlConnection` to callers with no documented disposal contract. | Rename to `CreateOpenConnection` and document that callers own disposal, or return a wrapper. |
| SampleBankingApp/Data/DatabaseHelper.cs | 28 | `ExecuteQuery` obtains a connection from `GetOpenConnection` and never closes it on any code path. | Use `using var connection = GetOpenConnection();`. |
| SampleBankingApp/Data/DatabaseHelper.cs | 29 | `ExecuteQuery` creates a `SqlCommand` that is never disposed. | Wrap the command in a `using` declaration. |
| SampleBankingApp/Data/DatabaseHelper.cs | 30 | `ExecuteQuery` creates a `SqlDataAdapter` that is never disposed. | Wrap the adapter in a `using` declaration. |
| SampleBankingApp/Data/DatabaseHelper.cs | 44 | `ExecuteQuerySafe` creates a `SqlDataAdapter` that is never disposed. | Wrap the adapter in a `using` declaration. |
| SampleBankingApp/Data/DatabaseHelper.cs | 52 | `ExecuteNonQuery` calls `GetOpenConnection` and only calls `Close()` on the success path, leaking on exceptions. | Use `using var connection = GetOpenConnection();`. |
| SampleBankingApp/Data/DatabaseHelper.cs | 53 | `ExecuteNonQuery` creates a `SqlCommand` that is never disposed. | Wrap the command in a `using` declaration. |
| SampleBankingApp/Data/DatabaseHelper.cs | 74 | `ExecuteQueryWithParams` creates a `SqlDataAdapter` that is never disposed. | Delete the obsolete method or wrap the adapter in `using`. |
| SampleBankingApp/Services/EmailService.cs | 16 | `_smtpClient` is held as an instance field, is not thread-safe, and is never disposed. | Create and dispose a `SmtpClient` per send, or use `IEmailSender`. |
| SampleBankingApp/Services/EmailService.cs | 39 | `SendTransferNotification` creates a `MailMessage` that is never disposed. | Wrap the message in a `using` declaration. |
| SampleBankingApp/Services/EmailService.cs | 69 | `SendWelcomeEmail` creates a `MailMessage` that is never disposed. | Wrap the message in a `using` declaration. |
| SampleBankingApp/Services/EmailService.cs | 89 | `SendWelcomeEmailHtml` creates a `MailMessage` that is never disposed. | Wrap the message in a `using` declaration. |
| SampleBankingApp/Program.cs | 14 | `EmailService` is registered `Scoped`, so a new undisposed `SmtpClient` socket is created per request. | Register as a singleton with a properly managed transport, or resolve per send. |

## 5. Null Reference Risks

| File | Line | Issue | Fix |
|---|---|---|---|
| SampleBankingApp/Program.cs | 28 | `Encoding.UTF8.GetBytes(jwtSecret!)` is called on a config value that may be null, causing `ArgumentNullException` at startup. | Null-check `jwtSecret` and throw a descriptive configuration exception. |
| SampleBankingApp/Services/AuthService.cs | 70 | `GenerateJwtToken` passes `_config["Jwt:SecretKey"]!` to `Encoding.UTF8.GetBytes` with no null guard. | Null-check the config value before use. |
| SampleBankingApp/Services/AuthService.cs | 30 | `Login` passes `password` to `HashPasswordMd5` which calls `Encoding.UTF8.GetBytes(password)` without a null check. | Guard `password` for null at the top of `Login`. |
| SampleBankingApp/Services/AuthService.cs | 44 | `Login` casts `reader["Id"]`, `reader["Username"]`, etc. without checking for `DBNull`. | Use `reader.IsDBNull(...)` guards or `GetValueOrDefault`. |
| SampleBankingApp/Services/EmailService.cs | 22 | `EmailService` constructor passes `_config["Email:SmtpHost"]` (nullable) to `new SmtpClient(...)`. | Null-check and throw a descriptive configuration exception. |
| SampleBankingApp/Services/EmailService.cs | 24 | `EmailService` constructor calls `int.Parse(_config["Email:SmtpPort"] ?? "25")`, which throws `FormatException` on a non-numeric value. | Use `int.TryParse` with a fallback. |
| SampleBankingApp/Services/EmailService.cs | 65 | `SendWelcomeEmail` calls `username.ToUpper()` before any null check on `username`. | Guard `username` for null at the top of the method. |
| SampleBankingApp/Services/EmailService.cs | 34 | `SendTransferNotification` uses `toEmail` and `recipientName` in `MailMessage`/interpolation without null checks. | Validate both parameters before building the message. |
| SampleBankingApp/Services/TransactionService.cs | 36 | `Transfer` reads `fromUserTable.Rows[0]` without checking `Rows.Count > 0`. | Check `Rows.Count` and return "user not found" when zero. |
| SampleBankingApp/Services/TransactionService.cs | 37 | `Transfer` reads `toUserTable.Rows[0]` without checking `Rows.Count > 0`. | Check `Rows.Count` and return "recipient not found" when zero. |
| SampleBankingApp/Services/TransactionService.cs | 83 | `IsWithinDailyLimit` reads `table.Rows[0]["TxCount"]` without checking `Rows.Count > 0`. | Check `Rows.Count` before indexing. |
| SampleBankingApp/Services/TransactionService.cs | 53 | `Transfer` casts `fromUserTable.Rows[0]["Email"]` to `string` without a `DBNull` guard. | Use `row.IsNull("Email")` before casting. |
| SampleBankingApp/Services/UserService.cs | 115 | `MapRowToUser` casts `row["Id"]`, `row["Username"]`, `row["Email"]`, `row["Role"]`, `row["Balance"]`, `row["IsActive"]`, `row["CreatedAt"]` without `DBNull` guards. | Add `IsNull` checks or use nullable-safe accessors. |
| SampleBankingApp/Controllers/TransactionController.cs | 26 | `Transfer` uses `User.FindFirst(ClaimTypes.NameIdentifier)?.Value` and then `int.Parse(userIdClaim!)`, which throws when the claim is absent. | Use `int.TryParse` and return `Unauthorized` on failure. |
| SampleBankingApp/Controllers/TransactionController.cs | 40 | `Deposit` repeats the same unguarded `?.Value` then `int.Parse(userIdClaim!)` pattern. | Use `int.TryParse` and return `Unauthorized` on failure. |
| SampleBankingApp/Controllers/AuthController.cs | 22 | `Login` dereferences `request.Username` and `request.Password` without checking `request` for null. | Add `if (request is null) return BadRequest();`. |
| SampleBankingApp/Controllers/UserController.cs | 43 | `UpdateUser` dereferences `request.Email` and `request.Username` without checking `request` for null. | Add `if (request is null) return BadRequest();`. |
| SampleBankingApp/Controllers/UserController.cs | 74 | `SearchUsers` passes `query` (nullable `string`) straight into `SearchUsers` with no null check. | Return `BadRequest` when `query` is null or empty. |
| SampleBankingApp/Helpers/StringHelper.cs | 13 | `IsValidEmail` calls `email.Length` before any null check on `email`. | Guard `email` for null first. |
| SampleBankingApp/Helpers/StringHelper.cs | 22 | `IsValidUsername` calls `username.Length` before any null check on `username`. | Guard `username` for null first. |
| SampleBankingApp/Helpers/StringHelper.cs | 45 | `MaskAccountNumber` calls `accountNumber.Length` before any null check on `accountNumber`. | Guard `accountNumber` for null first. |
| SampleBankingApp/Helpers/StringHelper.cs | 56 | `ObfuscateAccount` indexes `account[^4..]` before any null check and throws on strings shorter than 4 characters. | Guard null and `account.Length < 4` first. |
| SampleBankingApp/Models/Transaction.cs | 19 | `TransferRequest.Description` is `string?` but is passed to `RecordTransaction` which interpolates it into SQL without a null guard. | Handle null explicitly in `RecordTransaction`. |

## 6. Dead Code

| File | Line | Issue | Fix |
|---|---|---|---|
| SampleBankingApp/Data/DatabaseHelper.cs | 59 | `TableExists` is defined but has no caller anywhere in the source. | Delete `TableExists`. |
| SampleBankingApp/Data/DatabaseHelper.cs | 68 | `ExecuteQueryWithParams` is marked `[Obsolete]` and has no caller anywhere in the source. | Delete `ExecuteQueryWithParams`. |
| SampleBankingApp/Helpers/StringHelper.cs | 11 | `IsValidEmail` is defined but has no caller anywhere in the source. | Delete `IsValidEmail` or call it from `UserService.UpdateUser`. |
| SampleBankingApp/Helpers/StringHelper.cs | 20 | `IsValidUsername` is defined but has no caller anywhere in the source. | Delete `IsValidUsername` or call it from `UserService.UpdateUser`. |
| SampleBankingApp/Helpers/StringHelper.cs | 29 | `JoinWithSeparator` is defined but has no caller anywhere in the source. | Delete `JoinWithSeparator`. |
| SampleBankingApp/Helpers/StringHelper.cs | 38 | `JoinWithSeparatorFixed` is defined but has no caller anywhere in the source. | Delete `JoinWithSeparatorFixed`. |
| SampleBankingApp/Helpers/StringHelper.cs | 43 | `MaskAccountNumber` is defined but has no caller anywhere in the source. | Delete `MaskAccountNumber`. |
| SampleBankingApp/Helpers/StringHelper.cs | 54 | `ObfuscateAccount` is defined but has no caller anywhere in the source. | Delete `ObfuscateAccount`. |
| SampleBankingApp/Helpers/StringHelper.cs | 59 | `ToTitleCase` is defined but has no caller anywhere in the source. | Delete `ToTitleCase`. |
| SampleBankingApp/Helpers/StringHelper.cs | 65 | `IsBlank` is defined but has no caller anywhere in the source. | Delete `IsBlank` and use `string.IsNullOrWhiteSpace`. |
| SampleBankingApp/Services/AuthService.cs | 91 | `HashPasswordSha1` is defined but has no caller anywhere in the source. | Delete `HashPasswordSha1`. |
| SampleBankingApp/Services/AuthService.cs | 98 | `ValidateToken` is defined but has no caller anywhere in the source. | Delete `ValidateToken`. |
| SampleBankingApp/Services/EmailService.cs | 63 | `SendWelcomeEmail` is defined but has no caller anywhere in the source. | Delete `SendWelcomeEmail` or call it from user registration. |
| SampleBankingApp/Services/EmailService.cs | 86 | `SendWelcomeEmailHtml` is defined but has no caller anywhere in the source. | Delete `SendWelcomeEmailHtml` or call it from user registration. |
| SampleBankingApp/Services/EmailService.cs | 81 | `BuildHtmlTemplate` is only reachable from the dead `SendWelcomeEmailHtml`, making it transitively dead. | Delete `BuildHtmlTemplate` along with `SendWelcomeEmailHtml`. |
| SampleBankingApp/Services/TransactionService.cs | 77 | `IsWithinDailyLimit` is defined but has no caller anywhere in the source. | Call `IsWithinDailyLimit` from `Transfer` and `Deposit`. |
| SampleBankingApp/Services/TransactionService.cs | 94 | `FormatCurrency` is defined but has no caller anywhere in the source. | Delete `FormatCurrency` or use it in `SendTransferNotification`. |
| SampleBankingApp/Services/AuthService.cs | 103 | `ValidateToken` contains `return true;` followed by unreachable code on lines 105-107. | Delete the unreachable `handler`/`jwtToken` block. |
| SampleBankingApp/Services/TransactionService.cs | 102 | `RefundTransaction` contains `throw new NotImplementedException()` in a non-stub method that is exposed via a live endpoint. | Implement the refund or remove the endpoint. |
| SampleBankingApp/Helpers/StringHelper.cs | 29 | `JoinWithSeparator` is a broken duplicate of `JoinWithSeparatorFixed` on line 38, and both are uncalled. | Delete both and use `string.Join` at call sites. |
| SampleBankingApp/Helpers/StringHelper.cs | 43 | `MaskAccountNumber` duplicates `ObfuscateAccount` on line 54 with different output formats, and both are uncalled. | Keep one masking helper and delete the other. |
| SampleBankingApp/Services/AuthService.cs | 61 | `HashPasswordMd5` (called) coexists with the unused `HashPasswordSha1` on line 91, a second broken hashing implementation. | Delete `HashPasswordSha1` and replace `HashPasswordMd5` with a proper hasher. |
| SampleBankingApp/Services/EmailService.cs | 63 | `SendWelcomeEmail` duplicates `SendWelcomeEmailHtml` on line 86, and both are uncalled. | Keep one welcome-email method and delete the other. |
| SampleBankingApp/Data/DatabaseHelper.cs | 26 | `ExecuteQuery` (raw-SQL, broken) is used by `UserService.SearchUsers` while the parameterized `ExecuteQuerySafe` exists alongside it. | Migrate `SearchUsers` to `ExecuteQuerySafe` and delete `ExecuteQuery`. |
| SampleBankingApp/Services/TransactionService.cs | 12 | `MaxTransactionsPerDay` is only referenced by the dead `IsWithinDailyLimit`, so the constant is effectively unused. | Wire `IsWithinDailyLimit` into `Transfer`/`Deposit` or delete the constant. |

## 7. Magic Strings and Numbers

| File | Line | Issue | Fix |
|---|---|---|---|
| SampleBankingApp/Services/AuthService.cs | 17 | `AdminBypassPassword = "SuperAdmin2024"` is a hardcoded credential literal. | Delete the constant and the bypass branch. |
| SampleBankingApp/Services/AuthService.cs | 53 | `"admin"` is a hardcoded username literal in the bypass comparison. | Delete the bypass branch. |
| SampleBankingApp/Services/AuthService.cs | 55 | `"SuperAdmin"` is a hardcoded role literal. | Define role names in a shared `Roles` static class. |
| SampleBankingApp/Services/AuthService.cs | 84 | `AddDays(30)` is an inline numeric literal for token lifetime. | Move token lifetime to `Jwt:ExpiryMinutes` configuration. |
| SampleBankingApp/Services/AuthService.cs | 32 | `"Users"` table name and column names are inline SQL literals. | Centralize table/column names or use a query constant. |
| SampleBankingApp/Services/TransactionService.cs | 39 | `TransactionFeeRate` is a `const` but the `2` in `Math.Round(..., 2)` is an inline literal for currency decimals. | Define `CurrencyDecimalPlaces = 2`. |
| SampleBankingApp/Services/TransactionService.cs | 65 | `1000000` is an inline literal for the maximum deposit amount. | Define `MaxDepositAmount` as a named constant or configuration value. |
| SampleBankingApp/Services/TransactionService.cs | 68 | `0.05m` is an inline literal for the deposit interest rate. | Define `DepositInterestRate` as a named constant or configuration value. |
| SampleBankingApp/Services/TransactionService.cs | 68 | `1` is an inline literal for the interest period multiplier. | Define `InterestPeriodMultiplier` as a named constant. |
| SampleBankingApp/Services/TransactionService.cs | 50 | `"Transfer"` is a hardcoded transaction type literal. | Define transaction types in a shared `TransactionTypes` static class. |
| SampleBankingApp/Services/TransactionService.cs | 73 | `"Deposit"` is a hardcoded transaction type literal. | Define transaction types in a shared `TransactionTypes` static class. |
| SampleBankingApp/Services/TransactionService.cs | 90 | `'Completed'` is a hardcoded transaction status literal inside the INSERT SQL. | Define statuses in a shared `TransactionStatuses` static class. |
| SampleBankingApp/Services/UserService.cs | 22 | `1000000` is an inline literal for the maximum user ID in `GetUserById`. | Remove the bound or define `MaxUserId` as a named constant. |
| SampleBankingApp/Services/UserService.cs | 42 | `1000000` is an inline literal for the maximum user ID in `UpdateUser`. | Remove the bound or define `MaxUserId` as a named constant. |
| SampleBankingApp/Services/UserService.cs | 56 | `1000000` is an inline literal for the maximum user ID in `DeleteUser`. | Remove the bound or define `MaxUserId` as a named constant. |
| SampleBankingApp/Services/UserService.cs | 70 | `50` is an inline literal for the maximum page size in `GetUsersPage`. | Define `MaxPageSize` as a named constant. |
| SampleBankingApp/Controllers/UserController.cs | 32 | `20` is an inline literal for the default page size in `GetUsers`. | Define `DefaultPageSize` as a named constant. |
| SampleBankingApp/Helpers/StringHelper.cs | 13 | `254` is an inline literal for the maximum email length in `IsValidEmail`. | Define `MaxEmailLength` as a named constant. |
| SampleBankingApp/Helpers/StringHelper.cs | 22 | `3` and `20` are inline literals for username length bounds in `IsValidUsername`. | Define `MinUsernameLength` and `MaxUsernameLength`. |
| SampleBankingApp/Helpers/StringHelper.cs | 45 | `4` is an inline literal for the visible account suffix length in `MaskAccountNumber`. | Define `VisibleAccountSuffixLength` as a named constant. |
| SampleBankingApp/Helpers/StringHelper.cs | 56 | `"****"` and `4` are inline literals for the mask prefix and suffix length in `ObfuscateAccount`. | Define `MaskPrefix` and `VisibleAccountSuffixLength` as named constants. |
| SampleBankingApp/Services/EmailService.cs | 40 | `"notifications@company.com"` is a hardcoded sender address in `SendTransferNotification`. | Move the sender address to `Email:FromAddress` configuration. |
| SampleBankingApp/Services/EmailService.cs | 69 | `"notifications@company.com"` is repeated as a hardcoded sender address in `SendWelcomeEmail`. | Move the sender address to `Email:FromAddress` configuration. |
| SampleBankingApp/Services/EmailService.cs | 89 | `"notifications@company.com"` is repeated as a hardcoded sender address in `SendWelcomeEmailHtml`. | Move the sender address to `Email:FromAddress` configuration. |
| SampleBankingApp/Services/EmailService.cs | 67 | `"support@company.com"` is a hardcoded support address in the welcome body. | Move the support address to configuration. |
| SampleBankingApp/Services/EmailService.cs | 24 | `"25"` is an inline literal for the default SMTP port fallback. | Define `DefaultSmtpPort` as a named constant. |
| SampleBankingApp/Data/DatabaseHelper.cs | 16 | `"Server=localhost;Database=BankingDB;User Id=sa;Password=Admin1234!;"` is a hardcoded fallback connection string. | Throw when the connection string is missing instead of substituting a literal. |
| SampleBankingApp/Data/DatabaseHelper.cs | 15 | `"DefaultConnection"` is a config key literal also repeated in `AuthService.cs` line 34. | Define a shared `ConnectionNames.Default` constant. |
| SampleBankingApp/Services/AuthService.cs | 34 | `"DefaultConnection"` config key literal is repeated from `DatabaseHelper`. | Define a shared `ConnectionNames.Default` constant. |
| SampleBankingApp/Program.cs | 16 | `"Jwt:SecretKey"` config key literal is repeated in `AuthService.cs` line 70. | Define shared `ConfigKeys.JwtSecretKey` constants. |
| SampleBankingApp/Services/AuthService.cs | 70 | `"Jwt:SecretKey"` config key literal is repeated from `Program.cs`. | Define shared `ConfigKeys.JwtSecretKey` constants. |
| SampleBankingApp/Program.cs | 26 | `"Jwt:Issuer"` config key literal is repeated in `AuthService.cs` line 81. | Define shared `ConfigKeys.JwtIssuer` constants. |
| SampleBankingApp/Program.cs | 27 | `"Jwt:Audience"` config key literal is repeated in `AuthService.cs` line 82. | Define shared `ConfigKeys.JwtAudience` constants. |
| SampleBankingApp/Controllers/UserController.cs | 52 | `500` is an inline literal status code in `UpdateUser`. | Use `StatusCodes.Status500InternalServerError`. |
| SampleBankingApp/Controllers/UserController.cs | 67 | `500` is an inline literal status code in `DeleteUser`. | Use `StatusCodes.Status500InternalServerError`. |
| SampleBankingApp/Controllers/TransactionController.cs | 58 | `500` is an inline literal status code in `Refund`. | Use `StatusCodes.Status500InternalServerError`. |
| SampleBankingApp/appsettings.json | 3 | The production connection string belongs in a secret store, not `appsettings.json`. | Move to Azure Key Vault, environment variables, or user-secrets. |
| SampleBankingApp/appsettings.json | 6 | `Jwt:SecretKey` value belongs in a secret store, not `appsettings.json`. | Move to a secret store. |
| SampleBankingApp/appsettings.json | 14 | `Email:Password` value belongs in a secret store, not `appsettings.json`. | Move to a secret store. |

## 8. Anti-patterns and Code Quality

| File | Line | Issue | Fix |
|---|---|---|---|
| SampleBankingApp/Helpers/StringHelper.cs | 31 | `JoinWithSeparator` builds `result += item + separator` inside a loop, an O(n²) string concatenation. | Delete the method and use `string.Join`. |
| SampleBankingApp/Services/UserService.cs | 87 | `GetAuditReport` builds `report += entry + "\n"` inside a loop, an O(n²) string concatenation. | Use `StringBuilder` or `string.Join(Environment.NewLine, _auditLog)`. |
| SampleBankingApp/Helpers/StringHelper.cs | 16 | `IsValidEmail` constructs `new Regex(...)` on every call instead of a `static readonly` compiled pattern. | Use `private static readonly Regex EmailRegex = new(..., RegexOptions.Compiled);`. |
| SampleBankingApp/Helpers/StringHelper.cs | 25 | `IsValidUsername` constructs `new Regex(...)` on every call instead of a `static readonly` compiled pattern. | Use `private static readonly Regex UsernameRegex = new(..., RegexOptions.Compiled);`. |
| SampleBankingApp/Services/UserService.cs | 10 | `_auditLog` is a `static List<string>` mutated from request threads with no synchronization. | Make it an instance field or use a concurrent collection with locking. |
| SampleBankingApp/Services/UserService.cs | 11 | `_requestCount` is a `static int` incremented with `_requestCount++` from multiple threads with no synchronization. | Use `Interlocked.Increment` or make it an instance field. |
| SampleBankingApp/Helpers/StringHelper.cs | 65 | `IsBlank` reimplements `string.IsNullOrWhiteSpace` with three manual checks. | Delete `IsBlank` and call `string.IsNullOrWhiteSpace`. |
| SampleBankingApp/Helpers/StringHelper.cs | 38 | `JoinWithSeparatorFixed` reimplements `string.Join` as a one-line wrapper. | Delete `JoinWithSeparatorFixed` and call `string.Join` directly. |
| SampleBankingApp/Services/AuthService.cs | 98 | `ValidateToken` reimplements JWT validation that `JwtBearerHandler` already performs. | Delete `ValidateToken` and rely on the authentication middleware. |
| SampleBankingApp/Helpers/StringHelper.cs | 59 | `ToTitleCase` wraps `CultureInfo.CurrentCulture.TextInfo.ToTitleCase` in a one-line wrapper. | Delete `ToTitleCase` and call the BCL method directly. |
| SampleBankingApp/Data/DatabaseHelper.cs | 19 | `GetOpenConnection` transfers an open `SqlConnection` to callers with no documented disposal contract. | Rename to `CreateOpenConnection`, document ownership, and prefer internal `using` blocks. |
| SampleBankingApp/Services/UserService.cs | 40 | `UpdateUser` repeats the `id <= 0` / `id > 1000000` validation block already written in `GetUserById` and `DeleteUser`. | Extract a shared `ValidateUserId(int id)` helper. |
| SampleBankingApp/Services/UserService.cs | 54 | `DeleteUser` repeats the `id <= 0` / `id > 1000000` validation block already written in `GetUserById` and `UpdateUser`. | Extract a shared `ValidateUserId(int id)` helper. |
| SampleBankingApp/Controllers/TransactionController.cs | 40 | `Deposit` repeats the `User.FindFirst(ClaimTypes.NameIdentifier)?.Value` + `int.Parse` block already written in `Transfer`. | Extract a shared `GetCurrentUserId()` private helper. |
| SampleBankingApp/Services/AuthService.cs | 42 | `Login` duplicates the row-to-`User` mapping already implemented in `UserService.MapRowToUser`. | Move `MapRowToUser` to a shared mapper and reuse it. |
| SampleBankingApp/Services/EmailService.cs | 16 | `_smtpClient` is shared mutable state used from concurrent requests without synchronization. | Create a client per send or use a thread-safe email abstraction. |
| SampleBankingApp/Services/AuthService.cs | 28 | `Login` carries five responsibilities: hash the password, build SQL, open a connection, map the row, and handle the admin bypass. | Split into `HashPassword`, `FindUserByCredentials`, and `TryAdminBypass` private helpers. |
| SampleBankingApp/Services/TransactionService.cs | 23 | `Transfer` carries six responsibilities: validate input, load both users, compute the fee, update both balances, record the transaction, and send email. | Split into `ValidateTransfer`, `LoadAccount`, `ComputeFee`, `PersistTransfer`, and `NotifyTransfer` helpers. |
| SampleBankingApp/Services/TransactionService.cs | 63 | `Deposit` carries four responsibilities: validate the amount, compute the interest bonus, persist the balance change, and record the transaction. | Split into `ValidateDeposit`, `ComputeInterestBonus`, and `PersistDeposit` helpers. |
| SampleBankingApp/Services/UserService.cs | 38 | `UpdateUser` carries four responsibilities: validate the ID, write the audit entry, build the SQL, and execute the update. | Split into `ValidateUserId`, `LogAudit`, and `PersistUserUpdate` helpers. |
| SampleBankingApp/Services/EmailService.cs | 34 | `SendTransferNotification` carries four responsibilities: build the body, create the `MailMessage`, run the retry loop, and report failures. | Split into `BuildTransferBody`, `CreateMessage`, and `SendWithRetry` helpers. |
| SampleBankingApp/Services/UserService.cs | 95 | `SearchUsers` carries three responsibilities: execute the query, map rows, and swallow errors. | Split into `ExecuteSearch` and `MapRows` helpers and remove the blanket catch. |
| SampleBankingApp/Services/UserService.cs | 85 | `GetAuditReport` carries two responsibilities: iterate the log and format the output. | Extract a `FormatAuditEntry` helper and use `StringBuilder`. |
| SampleBankingApp/Controllers/UserController.cs | 38 | `UpdateUser` mixes transport concerns with exception-to-status mapping inline. | Extract `MapExceptionToResult(Exception)` private helper. |

## 9. Configuration Issues

| File | Line | Issue | Fix |
|---|---|---|---|
| SampleBankingApp/Program.cs | 34 | `app.UseDeveloperExceptionPage()` is called unconditionally regardless of environment. | Guard with `if (app.Environment.IsDevelopment())`. |
| SampleBankingApp/Program.cs | 24 | `ValidateLifetime = false` disables JWT expiry validation. | Set `ValidateLifetime = true`. |
| SampleBankingApp/Program.cs | 36 | `app.UseHttpsRedirection()` is commented out. | Uncomment and add `UseHsts` for production. |
| SampleBankingApp/Program.cs | 38 | CORS policy is `AllowAnyOrigin().AllowAnyMethod().AllowAnyHeader()`. | Replace with an explicit origin allow-list. |
| SampleBankingApp/Program.cs | 32 | No `app.UseExceptionHandler("/error")` is configured for non-development environments. | Add a production exception handler alongside the dev page. |
| SampleBankingApp/appsettings.json | 18 | `"Default": "Debug"` sets debug logging for all categories. | Use `"Information"` as the default level. |
| SampleBankingApp/appsettings.json | 19 | `"Microsoft": "Debug"` sets debug logging for all Microsoft namespaces. | Use `"Warning"` for Microsoft namespaces. |
| SampleBankingApp/appsettings.json | 20 | `"System": "Debug"` sets debug logging for all System namespaces. | Use `"Warning"` for System namespaces. |
| SampleBankingApp/appsettings.json | 23 | `"AllowedHosts": "*"` accepts any Host header. | Restrict to the deployed hostname. |
| SampleBankingApp/appsettings.json | 1 | No `appsettings.Production.json` (or `appsettings.Development.json`) override file exists. | Add environment-specific configuration files. |
| SampleBankingApp/SampleBankingApp.csproj | 7 | `<TreatWarningsAsErrors>false</TreatWarningsAsErrors>` suppresses build-time safety warnings. | Set to `true` and fix the resulting warnings. |
| SampleBankingApp/SampleBankingApp.csproj | 8 | `<DebugSymbols>true</DebugSymbols>` applies to all configurations including release. | Scope to the `Debug` property group. |
| SampleBankingApp/SampleBankingApp.csproj | 9 | `<DebugType>full</DebugType>` applies to all configurations including release. | Use `portable` or `none` for release. |
| SampleBankingApp/SampleBankingApp.csproj | 13 | `Microsoft.AspNetCore.Authentication.JwtBearer` 8.0.0 has known CVEs fixed in 8.0.1+. | Bump to the latest 8.0.x patch. |
| SampleBankingApp/SampleBankingApp.csproj | 14 | `System.Data.SqlClient` 4.8.6 is deprecated and has known vulnerabilities. | Migrate to `Microsoft.Data.SqlClient` latest. |
| SampleBankingApp/SampleBankingApp.csproj | 15 | `Newtonsoft.Json` 12.0.3 has known high-severity CVEs (CVE-2024-21907). | Bump to 13.0.3+ or remove in favor of `System.Text.Json`. |
| SampleBankingApp/SampleBankingApp.csproj | 16 | `System.IdentityModel.Tokens.Jwt` 7.0.0 has known CVEs fixed in 7.0.3+. | Bump to the latest 7.x/8.x patch. |
| SampleBankingApp/Services/EmailService.cs | 29 | `EnableSsl = false` is hardcoded rather than driven by configuration. | Add `Email:EnableSsl` to `appsettings.json` and read it here. |

## 10. Missing Unit Tests

No test project exists in the repository — there is no `*Tests*.csproj`, no xUnit/NUnit/MSTest package reference, and no test source files.

| File | Line | Issue | Fix |
|---|---|---|---|
| SampleBankingApp/Services/TransactionService.cs | 23 | `TransactionService.Transfer` has no tests for the boundary where `fromBalance == amount` versus `fromBalance == amount + fee`. | Add tests asserting the balance check uses `totalDebit` and never produces a negative balance. |
| SampleBankingApp/Services/TransactionService.cs | 25 | `TransactionService.Transfer` has no tests for `amount == 0` and negative amounts. | Add boundary tests for zero and negative transfer amounts. |
| SampleBankingApp/Services/TransactionService.cs | 23 | `TransactionService.Transfer` has no test for the self-transfer case `fromUserId == toUserId`. | Add a test asserting self-transfer is rejected. |
| SampleBankingApp/Services/TransactionService.cs | 39 | `TransactionService.Transfer` has no tests for the `TransactionFeeRate` rounding behaviour at 2 decimal places. | Add tests for fee rounding on amounts like 0.01, 0.033, and 999.995. |
| SampleBankingApp/Services/TransactionService.cs | 36 | `TransactionService.Transfer` has no test for a missing sender or recipient row. | Add tests asserting a clean error rather than `IndexOutOfRangeException`. |
| SampleBankingApp/Services/TransactionService.cs | 63 | `TransactionService.Deposit` has no tests for `amount == 0`, `amount == 1000000`, and `amount == 1000001`. | Add boundary tests around the deposit cap. |
| SampleBankingApp/Services/TransactionService.cs | 68 | `TransactionService.Deposit` has no test verifying the `interestBonus` calculation and that the ledger row matches the credited amount. | Add a test asserting the recorded amount equals `amount + interestBonus`. |
| SampleBankingApp/Services/TransactionService.cs | 77 | `TransactionService.IsWithinDailyLimit` has no tests for the `MaxTransactionsPerDay` boundary. | Add tests at count 9, 10, and 11. |
| SampleBankingApp/Services/TransactionService.cs | 99 | `TransactionService.RefundTransaction` has no tests and currently only throws. | Add tests once implemented, covering double-refund prevention. |
| SampleBankingApp/Services/UserService.cs | 68 | `UserService.GetUsersPage` has no tests for the pagination off-by-one at `page == 1` and `page == 2`. | Add tests asserting `skip == (page-1) * pageSize`. |
| SampleBankingApp/Services/UserService.cs | 70 | `UserService.GetUsersPage` has no tests for `pageSize` of 0, negative, 50, and 51. | Add boundary tests for the page-size clamp. |
| SampleBankingApp/Services/UserService.cs | 18 | `UserService.GetUserById` has no tests for `id == 0`, `id == -1`, `id == 1000000`, and `id == 1000001`. | Add boundary tests for the ID validation. |
| SampleBankingApp/Services/UserService.cs | 38 | `UserService.UpdateUser` has no tests for SQL-injection payloads in `email` and `username`. | Add tests asserting malicious input is stored literally, not executed. |
| SampleBankingApp/Services/UserService.cs | 95 | `UserService.SearchUsers` has no tests for null, empty, wildcard, and injection payloads in `query`. | Add tests covering all four input classes. |
| SampleBankingApp/Services/AuthService.cs | 28 | `AuthService.Login` has no tests for SQL-injection payloads in `username` and for the admin bypass path. | Add tests asserting injection is neutralised and the bypass is rejected. |
| SampleBankingApp/Services/AuthService.cs | 61 | `AuthService.HashPasswordMd5` has no tests and is cryptographically unsuitable. | Replace with a proper hasher and add known-vector tests. |
| SampleBankingApp/Services/AuthService.cs | 68 | `AuthService.GenerateJwtToken` has no tests for claim contents, issuer, audience, and expiry. | Add tests asserting `NameIdentifier`, `Name`, and `Role` claims and the configured lifetime. |
| SampleBankingApp/Services/AuthService.cs | 98 | `AuthService.ValidateToken` has no tests and currently accepts any non-empty string. | Add negative tests for tampered, expired, and empty tokens. |
| SampleBankingApp/Controllers/AuthController.cs | 19 | `AuthController.Login` has no tests for the 401 path and for rate limiting/lockout behaviour. | Add integration tests for repeated failed logins. |
| SampleBankingApp/Controllers/TransactionController.cs | 23 | `TransactionController.Transfer` has no tests for a missing `NameIdentifier` claim. | Add a test asserting `Unauthorized` rather than an unhandled `FormatException`. |
| SampleBankingApp/Controllers/UserController.cs | 38 | `UserController.UpdateUser` and `DeleteUser` have no authorization tests proving a non-admin cannot modify another user's account. | Add integration tests asserting 403 for cross-user access. |
| SampleBankingApp/Helpers/StringHelper.cs | 11 | `StringHelper` has no tests for `IsValidEmail`, `IsValidUsername`, `MaskAccountNumber`, `ObfuscateAccount`, `ToTitleCase`, and `IsBlank` boundary inputs. | Add unit tests for null, empty, minimum-length, and maximum-length inputs. |
| SampleBankingApp/Data/DatabaseHelper.cs | 26 | `DatabaseHelper` has no tests proving connections are disposed on success and on exception. | Add tests using a connection-tracking fake or integration tests with pool counters. |
| SampleBankingApp/Services/EmailService.cs | 34 | `EmailService` has no tests for the `MaxRetries` retry loop and for `MailMessage` disposal. | Add tests with a fake `SmtpClient` asserting three attempts then rethrow. |