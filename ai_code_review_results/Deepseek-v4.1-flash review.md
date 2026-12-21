# Code Review Report — `SampleBankingApp` @ `018efc8` (branch `main`)

---

## 1. Security Vulnerabilities

| File | Line | Issue | Fix |
|---|---|---|---|
| SampleBankingApp/Services/AuthService.cs | 32 | `Login` builds the query with `$"...Username = '{username}'..."`, a direct SQL injection in the authentication path. | Use a parameterized command with `@Username`/`@Password`. |
| SampleBankingApp/Services/AuthService.cs | 17 | `AdminBypassPassword = "SuperAdmin2024"` is a hardcoded backdoor credential committed to source. | Delete the constant and the bypass path entirely. |
| SampleBankingApp/Services/AuthService.cs | 53 | `Login` grants a `SuperAdmin` principal to anyone supplying the hardcoded admin password, without touching the database. | Remove the branch; all principals must come from the Users table. |
| SampleBankingApp/Services/AuthService.cs | 61 | `HashPasswordMd5` hashes passwords with unsalted MD5, which is trivially crackable. | Replace with PBKDF2/Argon2/bcrypt plus a per-user salt. |
| SampleBankingApp/Services/AuthService.cs | 91 | `HashPasswordSha1` implements a second broken (unsalted SHA1) password hash. | Delete the method; keep a single vetted hashing implementation. |
| SampleBankingApp/Services/AuthService.cs | 84 | Tokens are issued with `expires: DateTime.UtcNow.AddDays(30)`, an excessive lifetime for a banking session. | Use a short-lived access token (e.g. 15–60 min) with refresh tokens. |
| SampleBankingApp/Services/AuthService.cs | 34 | `new SqlConnection(_config.GetConnectionString("DefaultConnection"))` uses the same connection handling as the helper but bypasses it, spreading credential access. | Route all data access through `DatabaseHelper.ExecuteQuerySafe`. |
| SampleBankingApp/Data/DatabaseHelper.cs | 16 | The constructor falls back to a hardcoded `sa`/`Admin1234!` connection string when config is missing. | Throw on missing connection string instead of falling back to a privileged account. |
| SampleBankingApp/Data/DatabaseHelper.cs | 29 | `ExecuteQuery(tableName, whereClause)` accepts raw SQL fragments by design and interpolates both. | Remove the method; expose only parameterized query methods. |
| SampleBankingApp/Services/UserService.cs | 47 | `UpdateUser` interpolates `email` and `username` straight into an `UPDATE` statement. | Parameterize `@Email`/`@Username`/`@Id`. |
| SampleBankingApp/Services/UserService.cs | 61 | `DeleteUser` builds `DELETE FROM Users WHERE Id = {id}` by string interpolation. | Use a parameterized delete even though `id` is currently an `int`. |
| SampleBankingApp/Services/UserService.cs | 99 | `SearchUsers` passes `Users` and `$"Username LIKE '%{query}%'"` into the raw `ExecuteQuery`, giving `LIKE`-based injection. | Parameterize with `@Query` and escape `%`/`_` wildcards. |
| SampleBankingApp/Services/TransactionService.cs | 47 | `Transfer` interpolates `newFromBalance`/`fromUserId` into the balance `UPDATE`. | Parameterize the statement. |
| SampleBankingApp/Services/TransactionService.cs | 48 | `Transfer` interpolates `newToBalance`/`toUserId` into the credit `UPDATE`. | Parameterize the statement. |
| SampleBankingApp/Services/TransactionService.cs | 89 | `RecordTransaction` interpolates `type` and `description` (client-supplied) into an `INSERT`. | Parameterize all five values. |
| SampleBankingApp/Services/TransactionService.cs | 71 | `Deposit` interpolates the computed amount into the balance `UPDATE`. | Parameterize with `@Amount`/`@Id`. |
| SampleBankingApp/Controllers/UserController.cs | 38 | `UpdateUser` has no ownership or role check, so any authenticated caller can modify any account by id (IDOR). | Require `id == current user` or an `Admin` role claim. |
| SampleBankingApp/Controllers/UserController.cs | 56 | `DeleteUser` performs no ownership/role check, letting any authenticated user delete arbitrary accounts. | Add an `[Authorize(Roles="Admin")]` policy and/or ownership check. |
| SampleBankingApp/Controllers/UserController.cs | 21 | `GetUser` returns another customer's full record (balance, role) for any id without authorization. | Restrict to self or Admin. |
| SampleBankingApp/Controllers/UserController.cs | 78 | `GetAuditLog` exposes the internal audit trail to any authenticated user. | Restrict to an administrative role. |
| SampleBankingApp/Controllers/TransactionController.cs | 48 | `Refund` accepts any `transactionId` with no ownership or role check, allowing arbitrary refunds. | Verify the caller owns the transaction or is an admin. |
| SampleBankingApp/Controllers/TransactionController.cs | 37 | `Deposit` lets any authenticated user mint funds into their own account. | Restrict deposits to an admin/teller role or a verified payment channel. |
| SampleBankingApp/Controllers/AuthController.cs | 19 | `Login` has no rate limiting, IP throttling or account lockout, enabling unlimited credential stuffing. | Add ASP.NET Core rate limiting and per-account lockout counters. |
| SampleBankingApp/Services/EmailService.cs | 29 | `EnableSsl = false` sends SMTP credentials and notification content in plaintext. | Enable TLS and require STARTTLS on port 587. |
| SampleBankingApp/appsettings.json | 3 | A production `sa`/`Admin1234!` connection string is committed to source control. | Move to a secret store (Key Vault / user-secrets) and use a least-privileged login. |
| SampleBankingApp/appsettings.json | 6 | `Jwt:SecretKey` is the weak literal `"mysecretkey"`, trivially brute-forced to forge tokens. | Use a 256-bit random key from configuration/secret storage. |
| SampleBankingApp/appsettings.json | 14 | The SMTP password `EmailPass99` is committed in plaintext. | Store the SMTP credential in a secret provider. |
| SampleBankingApp/appsettings.json | 23 | `"AllowedHosts": "*"` disables host-header filtering. | Set an explicit host list per environment. |
| SampleBankingApp/SampleBankingApp.csproj | 8 | `<DebugSymbols>true</DebugSymbols>` and `<DebugType>full</DebugType>` apply to every configuration, including Release. | Set `DebugType=embedded`/`none` for Release via a Condition. |

---

## 2. Logic Errors

| File | Line | Issue | Fix |
|---|---|---|---|
| SampleBankingApp/Services/TransactionService.cs | 25 | `if (amount < 0)` permits zero-value transfers; the boundary should reject `0`. | Use `amount <= 0`. |
| SampleBankingApp/Services/TransactionService.cs | 42 | The balance test compares against `amount` but line 44 deducts `amount + fee`, so a near-empty account can go negative. | Compare `fromBalance >= amount + fee`. |
| SampleBankingApp/Services/TransactionService.cs | 23 | `Transfer` never checks `fromUserId == toUserId`, so a self-transfer silently burns the fee and rewrites the balance twice. | Reject self-transfers before any DB work. |
| SampleBankingApp/Services/TransactionService.cs | 36 | `fromUserTable.Rows[0]` is indexed without a `Rows.Count` check, so a missing user throws instead of returning a domain error. | Return `(false, "User not found")` when `Rows.Count == 0`. |
| SampleBankingApp/Services/TransactionService.cs | 37 | `toUserTable.Rows[0]` has the same unchecked indexing for the recipient. | Guard `Rows.Count` before reading. |
| SampleBankingApp/Services/TransactionService.cs | 68 | `Deposit` pays a 5% "interest bonus" on every deposit (`amount * 0.05m * 1`), which is both an incorrect rate and a free-money exploit. | Remove the bonus or move a real, documented rate to configuration. |
| SampleBankingApp/Services/TransactionService.cs | 73 | `RecordTransaction` logs only `amount`, while the balance is credited `amount + interestBonus`, so the ledger never reconciles. | Record the full credited amount (plus a separate bonus line). |
| SampleBankingApp/Services/TransactionService.cs | 77 | `IsWithinDailyLimit` is never invoked, so `MaxTransactionsPerDay` is not enforced anywhere. | Call it at the start of `Transfer`/`Deposit` and return a failure tuple. |
| SampleBankingApp/Services/TransactionService.cs | 39 | The fee is debited from the sender but never recorded in `Transactions`, so fee revenue is invisible. | Persist the fee as its own ledger entry/column. |
| SampleBankingApp/Services/TransactionService.cs | 90 | `'{description}'` renders a null description as an empty string rather than `NULL`. | Pass `DBNull.Value` for a null description. |
| SampleBankingApp/Services/UserService.cs | 72 | `int skip = page * pageSize` skips a whole page on page 1 and permanently hides the first `pageSize` users. | Use `(page - 1) * pageSize`. |
| SampleBankingApp/Services/UserService.cs | 68 | `GetUsersPage` does not validate `page`, so `page = 0` produces a negative `OFFSET` and a SQL error. | Clamp `page` to `>= 1`. |
| SampleBankingApp/Services/UserService.cs | 70 | `pageSize` is capped at 50 but never floored, so `pageSize = 0` or negative yields a broken `FETCH NEXT`. | Clamp `pageSize` to `1..50`. |
| SampleBankingApp/Services/UserService.cs | 38 | `UpdateUser` returns `true` unconditionally, even when the `WHERE Id = {id}` matches no row. | Return `rowsAffected > 0`. |
| SampleBankingApp/Services/UserService.cs | 52 | `DeleteUser` likewise returns `true` even when nothing was deleted. | Return `rowsAffected > 0`. |
| SampleBankingApp/Services/AuthService.cs | 55 | The bypass user is created with `Id = 0`, which later flows into `ClaimTypes.NameIdentifier` and `fromUserId = 0`. | Remove the synthetic principal; ids must come from the database. |
| SampleBankingApp/Services/AuthService.cs | 28 | A successful login never updates `LastLoginAt`, so the `User.LastLoginAt` field is permanently stale. | Issue a parameterized `UPDATE Users SET LastLoginAt = GETDATE()`. |
| SampleBankingApp/Services/TransactionService.cs | 44 | `newFromBalance` and `newToBalance` are computed from values read before the updates, so concurrent transfers can overwrite each other. | Use `UPDATE ... SET Balance = Balance - @Total` with an atomic `Balance >= @Total` predicate. |

---

## 3. Error Handling

| File | Line | Issue | Fix |
|---|---|---|---|
| SampleBankingApp/Services/UserService.cs | 105 | `SearchUsers` catches bare `Exception` and returns an empty list, so a DB outage is indistinguishable from "no matches". | Log the exception and rethrow or return a result object. |
| SampleBankingApp/Controllers/UserController.cs | 50 | `catch (Exception ex) { return StatusCode(500, ex.Message); }` leaks internal exception text to clients. | Log the exception and return a generic message. |
| SampleBankingApp/Controllers/UserController.cs | 48 | `BadRequest(ex.Message)` returns the raw `ArgumentException` message as the response body. | Return a validated, client-safe validation message. |
| SampleBankingApp/Controllers/TransactionController.cs | 56 | `Refund` catches only `NotImplementedException` and returns HTTP 500 with a plain string. | Implement the refund and return `404`/`400`/`409` per outcome. |
| SampleBankingApp/Controllers/TransactionController.cs | 53 | Any non-`NotImplementedException` failure escapes unhandled, yielding a developer-page stack trace. | Wrap with proper logging and a mapped error response. |
| SampleBankingApp/Services/TransactionService.cs | 47 | The two balance `UPDATE`s, the `INSERT` and the email send run with no database transaction, so partial failures corrupt balances. | Wrap the writes in a `SqlTransaction` and commit only after all succeed. |
| SampleBankingApp/Services/TransactionService.cs | 52 | `SendTransferNotification` runs after the DB writes commit; if SMTP throws, the controller returns 500 while money has already moved. | Move email to an outbox/background queue and never let it fail the transfer. |
| SampleBankingApp/Services/EmailService.cs | 75 | `SendWelcomeEmail` catches `Exception` and only writes to `Console`, silently swallowing all failures. | Inject `ILogger<EmailService>` and log with context. |
| SampleBankingApp/Services/EmailService.cs | 53 | The retry loop logs to `Console.WriteLine` and retries immediately with no backoff or jitter. | Use `ILogger` and exponential backoff. |
| SampleBankingApp/Services/EmailService.cs | 91 | `SendWelcomeEmailHtml` has no try/catch at all, so an SMTP failure propagates to the caller unexpectedly. | Apply the same handling policy as the other send methods. |
| SampleBankingApp/Services/AuthService.cs | 34 | `Login` has no try/catch/finally, so a `SqlException` surfaces through the developer exception page on the public login endpoint. | Catch, log and return a controlled authentication failure. |
| SampleBankingApp/Controllers/AuthController.cs | 19 | No rate limiting or lockout exists on the login endpoint. | Add `AddRateLimiter` and a failed-attempt counter. |
| SampleBankingApp/Program.cs | 34 | `UseDeveloperExceptionPage()` is registered unconditionally, exposing stack traces and source paths in production. | Guard with `if (app.Environment.IsDevelopment())`. |
| SampleBankingApp/Controllers/TransactionController.cs | 29 | A failed transfer is returned to the client but never logged, so fraud/limit failures leave no trace. | Log the failure with user id, target id and amount. |

---

## 4. Resource Leaks

| File | Line | Issue | Fix |
|---|---|---|---|
| SampleBankingApp/Services/AuthService.cs | 34 | `new SqlConnection(...)` in `Login` is opened and never disposed on any path. | Wrap in `using var connection = ...`. |
| SampleBankingApp/Services/AuthService.cs | 37 | `new SqlCommand(sql, connection)` in `Login` is never disposed. | Use `using var command = ...`. |
| SampleBankingApp/Services/AuthService.cs | 38 | `command.ExecuteReader()` returns a `SqlDataReader` that is never disposed, and an exception in `reader.Read()` skips cleanup entirely. | Use `using var reader = ...`. |
| SampleBankingApp/Data/DatabaseHelper.cs | 19 | `GetOpenConnection` returns an open connection whose ownership is handed to the caller with no documented contract. | Return `IDisposable` wrappers only, or mark clearly and audit every caller. |
| SampleBankingApp/Data/DatabaseHelper.cs | 28 | `ExecuteQuery` never disposes the connection it obtains from `GetOpenConnection`. | Use `using var connection = new SqlConnection(...)`. |
| SampleBankingApp/Data/DatabaseHelper.cs | 29 | `ExecuteQuery` never disposes its `SqlCommand`. | Wrap the command in `using`. |
| SampleBankingApp/Data/DatabaseHelper.cs | 30 | `ExecuteQuery` never disposes its `SqlDataAdapter`. | Wrap the adapter in `using`. |
| SampleBankingApp/Data/DatabaseHelper.cs | 52 | `ExecuteNonQuery` leaks the connection whenever `ExecuteNonQuery()` throws, because `connection.Close()` is after the call. | Use `using var connection` and `using var command`. |
| SampleBankingApp/Data/DatabaseHelper.cs | 44 | `ExecuteQuerySafe` never disposes its `SqlDataAdapter`. | Wrap it in `using`. |
| SampleBankingApp/Data/DatabaseHelper.cs | 74 | `ExecuteQueryWithParams` never disposes its `SqlDataAdapter`. | Wrap it in `using`. |
| SampleBankingApp/Data/DatabaseHelper.cs | 63 | The `DataTable` returned by `connection.GetSchema(...)` is never disposed. | Wrap the result in `using`. |
| SampleBankingApp/Services/EmailService.cs | 16 | `SmtpClient` is held as an instance field; it is `IDisposable`, not thread-safe, and its socket is never released. | Create a short-lived `SmtpClient` per send inside `using`, or use a pooled mail factory. |
| SampleBankingApp/Services/EmailService.cs | 39 | `SendTransferNotification` creates a `MailMessage` that is never disposed, even though it is reused across three retry attempts. | Wrap the message in `using` and recreate it per attempt. |
| SampleBankingApp/Services/EmailService.cs | 69 | `SendWelcomeEmail` creates a `MailMessage` that is never disposed. | Wrap in `using`. |
| SampleBankingApp/Services/EmailService.cs | 89 | `SendWelcomeEmailHtml` creates a `MailMessage` that is never disposed. | Wrap in `using`. |

---

## 5. Null Reference Risks

| File | Line | Issue | Fix |
|---|---|---|---|
| SampleBankingApp/Program.cs | 16 | `builder.Configuration["Jwt:SecretKey"]` may be null and is only suppressed later with `jwtSecret!`. | Validate at startup and fail fast with a clear message. |
| SampleBankingApp/Program.cs | 28 | `Encoding.UTF8.GetBytes(jwtSecret!)` throws `ArgumentNullException` when the secret is missing. | Use `GetRequiredSection("Jwt")` and validate non-empty. |
| SampleBankingApp/Program.cs | 26 | `ValidIssuer`/`ValidAudience` are read without a null check while `ValidateIssuer`/`ValidateAudience` are `true`, so validation can throw at request time. | Read them via a strongly-typed, validated options object. |
| SampleBankingApp/Services/AuthService.cs | 70 | `Encoding.UTF8.GetBytes(_config["Jwt:SecretKey"]!)` will NRE if the key is absent. | Inject `IOptions<JwtOptions>` with a validated secret. |
| SampleBankingApp/Services/AuthService.cs | 34 | `_config.GetConnectionString("DefaultConnection")` may return null, and `SqlConnection(null)` throws. | Null-check and throw a descriptive configuration exception. |
| SampleBankingApp/Services/AuthService.cs | 48 | `(decimal)reader["Balance"]` and `(bool)reader["IsActive"]` throw on `DBNull`. | Use `reader.IsDBNull(i) ? default : reader.GetDecimal(i)`. |
| SampleBankingApp/Services/AuthService.cs | 45 | `(string)reader["Email"]` throws `InvalidCastException` if the column is nullable and null. | Use `reader["Email"] as string ?? string.Empty`. |
| SampleBankingApp/Services/EmailService.cs | 22 | `new SmtpClient(_config["Email:SmtpHost"])` throws `ArgumentNullException` when `SmtpHost` is missing. | Validate the section with `IOptions` + `ValidateOnStart`. |
| SampleBankingApp/Services/EmailService.cs | 24 | `int.Parse(_config["Email:SmtpPort"] ?? "25")` throws `FormatException` on a non-numeric or whitespace value. | Use `int.TryParse` with a validated fallback. |
| SampleBankingApp/Services/EmailService.cs | 25 | `new NetworkCredential(_config["Email:Username"], _config["Email:Password"])` passes possibly-null values. | Validate both are present before constructing credentials. |
| SampleBankingApp/Services/EmailService.cs | 65 | `username.ToUpper()` throws if `SendWelcomeEmail` is called with a null username. | Guard with `string.IsNullOrWhiteSpace`. |
| SampleBankingApp/Services/TransactionService.cs | 36 | `Rows[0]` is dereferenced without checking `Rows.Count`, causing `IndexOutOfRangeException` for a missing sender. | Check the row count and return a failure tuple. |
| SampleBankingApp/Services/TransactionService.cs | 53 | `(string)fromUserTable.Rows[0]["Email"]` and the recipient cast throw on `DBNull`. | Use `Convert.ToString(...) ?? string.Empty`. |
| SampleBankingApp/Services/UserService.cs | 115 | `MapRowToUser` casts `(string)row["Username"]`, `(string)row["Email"]` and `(DateTime)row["CreatedAt"]` without `DBNull` checks. | Use `DataRow.Field<string?>()`/`Field<DateTime?>()` with defaults. |
| SampleBankingApp/Services/UserService.cs | 99 | `SearchUsers(string query)` interpolates `query` with no null guard; a null `query` silently becomes an empty `LIKE '%%'`. | Add `ArgumentNullException.ThrowIfNull` or treat null as "no filter" explicitly. |
| SampleBankingApp/Services/UserService.cs | 47 | `UpdateUser` interpolates a possibly-null `email`/`username` straight into SQL. | Null-check the parameters and use `[Required]` on the request model. |
| SampleBankingApp/Controllers/TransactionController.cs | 27 | `int.Parse(userIdClaim!)` throws `ArgumentNullException`/`FormatException` if the claim is absent or malformed. | Use `int.TryParse` and return `Unauthorized()` on failure. |
| SampleBankingApp/Controllers/TransactionController.cs | 41 | `int.Parse(userIdClaim!)` in `Deposit` has the same unguarded claim parsing. | Use `int.TryParse` with a 401 fallback. |
| SampleBankingApp/Controllers/UserController.cs | 43 | `request.Email`/`request.Username` may be null when the JSON body sends explicit nulls, and `UpdateUserRequest` has no validation attributes. | Add `[Required]` and check `ModelState.IsValid`. |
| SampleBankingApp/Helpers/StringHelper.cs | 13 | `email.Length` throws `NullReferenceException` for a null input. | Start with `if (string.IsNullOrEmpty(email)) return false;`. |
| SampleBankingApp/Helpers/StringHelper.cs | 22 | `username.Length` throws for a null input. | Start with `if (string.IsNullOrEmpty(username)) return false;`. |
| SampleBankingApp/Helpers/StringHelper.cs | 45 | `accountNumber.Length` throws for a null account number. | Return early on null/empty. |
| SampleBankingApp/Helpers/StringHelper.cs | 56 | `account[^4..]` throws for a null account or any string shorter than four characters. | Guard length and use `PadLeft`-safe masking. |

---

## 6. Dead Code

**Method inventory (all declarations found):** `AuthController..ctor`, `AuthController.Login`, `TransactionController..ctor`, `TransactionController.Transfer`, `TransactionController.Deposit`, `TransactionController.Refund`, `UserController..ctor`, `UserController.GetUser`, `UserController.GetUsers`, `UserController.UpdateUser`, `UserController.DeleteUser`, `UserController.SearchUsers`, `UserController.GetAuditLog`, `DatabaseHelper..ctor`, `DatabaseHelper.GetOpenConnection`, `DatabaseHelper.ExecuteQuery`, `DatabaseHelper.ExecuteQuerySafe`, `DatabaseHelper.ExecuteNonQuery`, `DatabaseHelper.TableExists`, `DatabaseHelper.ExecuteQueryWithParams`, `StringHelper.IsValidEmail`, `StringHelper.IsValidUsername`, `StringHelper.JoinWithSeparator`, `StringHelper.JoinWithSeparatorFixed`, `StringHelper.MaskAccountNumber`, `StringHelper.ObfuscateAccount`, `StringHelper.ToTitleCase`, `StringHelper.IsBlank`, `AuthService..ctor`, `AuthService.Login`, `AuthService.HashPasswordMd5`, `AuthService.GenerateJwtToken`, `AuthService.HashPasswordSha1`, `AuthService.ValidateToken`, `EmailService..ctor`, `EmailService.SendTransferNotification`, `EmailService.SendWelcomeEmail`, `EmailService.BuildHtmlTemplate`, `EmailService.SendWelcomeEmailHtml`, `TransactionService..ctor`, `TransactionService.Transfer`, `TransactionService.Deposit`, `TransactionService.IsWithinDailyLimit`, `TransactionService.RecordTransaction`, `TransactionService.FormatCurrency`, `TransactionService.RefundTransaction`, `UserService..ctor`, `UserService.GetUserById`, `UserService.UpdateUser`, `UserService.DeleteUser`, `UserService.GetUsersPage`, `UserService.GetAuditReport`, `UserService.SearchUsers`, `UserService.MapRowToUser`.

| File | Line | Issue | Fix |
|---|---|---|---|
| SampleBankingApp/Helpers/StringHelper.cs | 11 | `IsValidEmail` has no caller anywhere in the solution. | Delete it, or wire it into registration/update validation. |
| SampleBankingApp/Helpers/StringHelper.cs | 20 | `IsValidUsername` has no caller anywhere in the solution. | Delete it, or use it in `UserService.UpdateUser`. |
| SampleBankingApp/Helpers/StringHelper.cs | 29 | `JoinWithSeparator` has no caller (and is the broken O(n²) variant). | Delete it; keep only the `string.Join` version. |
| SampleBankingApp/Helpers/StringHelper.cs | 38 | `JoinWithSeparatorFixed` has no caller either, so the "fixed" duplicate is also unreachable. | Delete it unless a caller is added. |
| SampleBankingApp/Helpers/StringHelper.cs | 43 | `MaskAccountNumber` has no caller. | Delete it, or use it when returning account data. |
| SampleBankingApp/Helpers/StringHelper.cs | 54 | `ObfuscateAccount` has no caller and duplicates `MaskAccountNumber`. | Delete one of the two masking helpers. |
| SampleBankingApp/Helpers/StringHelper.cs | 59 | `ToTitleCase` has no caller. | Delete it. |
| SampleBankingApp/Helpers/StringHelper.cs | 65 | `IsBlank` has no caller. | Delete it and use `string.IsNullOrWhiteSpace` at the call site. |
| SampleBankingApp/Data/DatabaseHelper.cs | 59 | `TableExists` has no caller. | Delete it. |
| SampleBankingApp/Data/DatabaseHelper.cs | 68 | `ExecuteQueryWithParams` is marked `[Obsolete]` yet still ships, and has no caller. | Delete the obsolete method. |
| SampleBankingApp/Services/AuthService.cs | 98 | `ValidateToken` has no caller; it is dead because JWT bearer middleware validates instead. | Delete it. |
| SampleBankingApp/Services/AuthService.cs | 91 | `HashPasswordSha1` is a private method with no caller. | Delete it. |
| SampleBankingApp/Services/EmailService.cs | 63 | `SendWelcomeEmail` has no caller. | Delete it, or call it from registration. |
| SampleBankingApp/Services/EmailService.cs | 86 | `SendWelcomeEmailHtml` has no caller. | Delete it, or call it from registration. |
| SampleBankingApp/Services/TransactionService.cs | 77 | `IsWithinDailyLimit` has no caller, which also means the daily limit feature is entirely inert. | Call it from `Transfer`/`Deposit`, or delete it and `MaxTransactionsPerDay`. |
| SampleBankingApp/Services/TransactionService.cs | 94 | `FormatCurrency` has no caller. | Delete it, or use it in notification bodies. |
| SampleBankingApp/Services/AuthService.cs | 103 | `ValidateToken` returns `true` unconditionally, making lines 105–107 unreachable dead code. | Delete the unreachable block and the method. |
| SampleBankingApp/Services/TransactionService.cs | 102 | `RefundTransaction` throws `NotImplementedException` in shipped product code reachable from `POST /api/transaction/refund/{id}`. | Implement the refund or remove the endpoint until it is ready. |
| SampleBankingApp/Models/User.cs | 13 | `LastLoginAt` is never written by any code path, so the property is dead data. | Populate it in `AuthService.Login` or remove it. |

---

## 7. Magic Strings and Numbers

| File | Line | Issue | Fix |
|---|---|---|---|
| SampleBankingApp/Services/TransactionService.cs | 11 | `TransactionFeeRate = 0.015m` is a hardcoded fee rate that belongs in configuration. | Read from `appsettings` via `IOptions<BankingOptions>`. |
| SampleBankingApp/Services/TransactionService.cs | 12 | `MaxTransactionsPerDay = 10` is a hardcoded limit (and unused). | Move to configuration once enforced. |
| SampleBankingApp/Services/TransactionService.cs | 68 | The literal `0.05m` deposit bonus rate is inlined with no constant. | Replace with a named, configurable constant — or delete the bonus. |
| SampleBankingApp/Services/TransactionService.cs | 68 | The `* 1` multiplier is a meaningless literal that obscures the intended calculation. | Remove it. |
| SampleBankingApp/Services/TransactionService.cs | 65 | The deposit cap `1000000` is an inline literal. | Extract `MaxDepositAmount` into configuration with a currency-aware type. |
| SampleBankingApp/Services/TransactionService.cs | 50 | The transaction type `"Transfer"` is a repeated string literal. | Use a `TransactionType` enum or const class. |
| SampleBankingApp/Services/TransactionService.cs | 73 | The transaction type `"Deposit"` is a repeated string literal. | Use the same enum/const. |
| SampleBankingApp/Services/TransactionService.cs | 90 | The status `'Completed'` is an inline literal in SQL. | Use a `TransactionStatus` enum/const. |
| SampleBankingApp/Services/UserService.cs | 22 | The id bound `1000000` appears inline here. | Extract a shared `MaxUserId` constant. |
| SampleBankingApp/Services/UserService.cs | 42 | The same `1000000` id bound is duplicated in `UpdateUser`. | Use the shared constant. |
| SampleBankingApp/Services/UserService.cs | 56 | The same `1000000` id bound is duplicated in `DeleteUser`. | Use the shared constant. |
| SampleBankingApp/Services/UserService.cs | 70 | The page-size cap `50` is an inline literal. | Extract `MaxPageSize` to configuration/constants. |
| SampleBankingApp/Controllers/UserController.cs | 32 | The default page size `20` is an inline literal in the action signature. | Reference a shared `DefaultPageSize` constant. |
| SampleBankingApp/Services/AuthService.cs | 17 | `"SuperAdmin2024"` is a hardcoded credential string. | Remove (see Security). |
| SampleBankingApp/Services/AuthService.cs | 53 | The role/username literals `"admin"` and `"SuperAdmin"` are inline strings. | Use a `Roles`/`Usernames` constant class or claims policy. |
| SampleBankingApp/Services/AuthService.cs | 84 | `AddDays(30)` is an inline token lifetime. | Read `Jwt:TokenLifetimeMinutes` from configuration. |
| SampleBankingApp/Services/EmailService.cs | 40 | `"notifications@company.com"` is a repeated sender literal (also at lines 69 and 89). | Extract a single `FromAddress` constant/configuration value. |
| SampleBankingApp/Services/EmailService.cs | 67 | `"support@company.com"` is embedded in the email body text. | Move the support address into configuration. |
| SampleBankingApp/Services/EmailService.cs | 24 | The fallback port `"25"` is a magic string literal. | Read a validated `SmtpPort` from configuration. |
| SampleBankingApp/Services/EmailService.cs | 13 | `MaxRetries = 3` and `SmtpTimeoutMs = 5000` are correct constants but hardcoded rather than configurable. | Move to an `EmailOptions` section. |
| SampleBankingApp/Services/AuthService.cs | 34 | The config key `"DefaultConnection"` is repeated here and in `DatabaseHelper`. | Use a shared `ConnectionStringNames.Default` constant. |
| SampleBankingApp/Program.cs | 16 | The config keys `"Jwt:SecretKey"`, `"Jwt:Issuer"`, `"Jwt:Audience"` are repeated in `Program` and `AuthService`. | Bind a strongly-typed `JwtOptions` and reference it in both places. |
| SampleBankingApp/Services/EmailService.cs | 22 | The config keys `"Email:SmtpHost"`, `"Email:SmtpPort"`, `"Email:Username"`, `"Email:Password"` are scattered string literals. | Bind a single `EmailOptions` object. |
| SampleBankingApp/Helpers/StringHelper.cs | 13 | The max email length `254` is an inline literal. | Extract `MaxEmailLength`. |
| SampleBankingApp/Helpers/StringHelper.cs | 22 | The username bounds `3` and `20` are inline literals. | Extract `MinUsernameLength`/`MaxUsernameLength`. |
| SampleBankingApp/Data/DatabaseHelper.cs | 63 | `"BASE TABLE"` is a schema-collection magic string. | Extract a named constant. |

---

## 8. Anti-patterns and Code Quality

| File | Line | Issue | Fix |
|---|---|---|---|
| SampleBankingApp/Helpers/StringHelper.cs | 31 | `JoinWithSeparator` concatenates strings inside a loop, an O(n²) allocation pattern. | Use `string.Join(separator, items)`. |
| SampleBankingApp/Helpers/StringHelper.cs | 16 | `new Regex(...)` is compiled on every `IsValidEmail` call. | Hoist to a `static readonly Regex` or use `[GeneratedRegex]`. |
| SampleBankingApp/Helpers/StringHelper.cs | 25 | `new Regex(...)` is compiled on every `IsValidUsername` call. | Hoist to a `static readonly Regex` or use `[GeneratedRegex]`. |
| SampleBankingApp/Services/UserService.cs | 87 | `GetAuditReport` concatenates in a loop, an O(n²) allocation pattern. | Use a `StringBuilder` or `string.Join('\n', _auditLog)`. |
| SampleBankingApp/Services/UserService.cs | 10 | `private static List<string> _auditLog` is shared mutable state with no synchronization and grows unbounded. | Replace with a proper logger/DB audit table or a thread-safe bounded buffer. |
| SampleBankingApp/Services/UserService.cs | 11 | `private static int _requestCount` is a non-interlocked static counter incremented from scoped service instances. | Use `Interlocked.Increment` or a metrics library. |
| SampleBankingApp/Services/UserService.cs | 20 | The `id <= 0` / `id > 1000000` validation block is duplicated in `GetUserById`. | Extract a shared `ValidateUserId(int id)` helper. |
| SampleBankingApp/Services/UserService.cs | 40 | The same validation block is duplicated in `UpdateUser`. | Call the shared `ValidateUserId`. |
| SampleBankingApp/Services/UserService.cs | 54 | The same validation block is duplicated in `DeleteUser`. | Call the shared `ValidateUserId`. |
| SampleBankingApp/Services/UserService.cs | 99 | `SearchUsers` uses the unsafe `ExecuteQuery` even though the safe parameterized helper exists in the same class family. | Switch to `ExecuteQuerySafe`. |
| SampleBankingApp/Services/EmailService.cs | 45 | The retry loop reimplements transient-failure handling without backoff, cancellation or `ILogger`. | Use `Polly` or a shared retry helper. |
| SampleBankingApp/Services/EmailService.cs | 56 | Logging via `Console.WriteLine` instead of the injected `ILogger` used elsewhere. | Inject and use `ILogger<EmailService>`. |
| SampleBankingApp/Helpers/StringHelper.cs | 69 | `IsBlank` reimplements the standard `string.IsNullOrWhiteSpace`. | Delete it and use the BCL method. |
| SampleBankingApp/Program.cs | 14 | `EmailService` is registered `Scoped`, so a new `SmtpClient` (and socket) is constructed per request. | Register a mail abstraction as a singleton or create the client per send. |
| SampleBankingApp/Program.cs | 10 | `DatabaseHelper` is registered as a `Singleton` while `AuthService` creates its own `SqlConnection`, so connection creation is inconsistent across the app. | Centralize connection creation behind a scoped `IDbConnectionFactory`. |
| SampleBankingApp/Services/TransactionService.cs | 23 | `Transfer` mixes validation, balance math, persistence, ledger recording and email notification in one method. | Split into `ValidateTransfer`, `ApplyBalances`, `RecordTransaction` and a queued notification. |
| SampleBankingApp/Services/TransactionService.cs | 63 | `Deposit` mixes validation, bonus calculation, SQL update and ledger recording. | Split into `ValidateDeposit`, `ApplyDeposit` and `RecordTransaction`. |
| SampleBankingApp/Services/UserService.cs | 85 | `GetAuditReport` builds user-facing output, reads shared state and formats text in one place. | Extract formatting into a dedicated `AuditReportFormatter`. |
| SampleBankingApp/Data/DatabaseHelper.cs | 26 | `ExecuteQuery` is an intentionally injection-friendly generic API that invites misuse (and is already misused). | Replace with domain-specific parameterized queries. |
| SampleBankingApp/Controllers/UserController.cs | 21 | Controllers return the persistence `User` entity directly, exposing the `Password` property if it is ever populated. | Return a `UserDto` projection. |
| SampleBankingApp/Controllers/UserController.cs | 39 | `UpdateUser` wraps a single service call in try/catch and translates exceptions to HTTP inline. | Move error translation to a middleware/exception filter. |
| SampleBankingApp/Controllers/TransactionController.cs | 24 | `TransferRequest`/`DepositRequest` have no data annotations, so validation lives only in the service. | Add `[Range]`/`[Required]` and rely on `ModelState`. |

---

## 9. Configuration Issues

| File | Line | Issue | Fix |
|---|---|---|---|
| SampleBankingApp/Program.cs | 34 | `app.UseDeveloperExceptionPage()` is called unconditionally for every environment. | Wrap it in `if (app.Environment.IsDevelopment())`. |
| SampleBankingApp/Program.cs | 24 | `ValidateLifetime = false` disables token expiry validation, so revoked/expired JWTs are accepted forever. | Set `ValidateLifetime = true` and add `ClockSkew`. |
| SampleBankingApp/Program.cs | 36 | `// app.UseHttpsRedirection();` is commented out, so HTTP traffic is served in the clear. | Uncomment and add `app.UseHsts()`. |
| SampleBankingApp/Program.cs | 38 | CORS is configured with `AllowAnyOrigin().AllowAnyMethod().AllowAnyHeader()`, a fully open policy. | Restrict to known origins, verbs and headers from configuration. |
| SampleBankingApp/Program.cs | 38 | `app.UseCors(...)` is called but `builder.Services.AddCors()` is never registered, so CORS resolution fails at runtime. | Add `builder.Services.AddCors()` with a named policy. |
| SampleBankingApp/appsettings.json | 18 | The `Default` log level is `Debug` for production. | Use `Information`/`Warning` and override per environment. |
| SampleBankingApp/appsettings.json | 19 | `Microsoft` is logged at `Debug`, producing high-volume framework noise in production. | Set `Warning` (or `Information` for targeted categories). |
| SampleBankingApp/appsettings.json | 20 | `System` is logged at `Debug` in production. | Set `Warning`. |
| SampleBankingApp/appsettings.json | 1 | There is no `appsettings.Production.json` (or `Development`), so no environment-specific overrides exist. | Add per-environment configuration files and `ASPNETCORE_ENVIRONMENT` handling. |
| SampleBankingApp/SampleBankingApp.csproj | 13 | `Microsoft.AspNetCore.Authentication.JwtBearer` is pinned to `8.0.0`, missing later 8.0.x security patches. | Update to the latest 8.0.x patch release. |
| SampleBankingApp/SampleBankingApp.csproj | 15 | `Newtonsoft.Json` `12.0.3` is outdated and affected by known high-severity advisories (e.g. CVE-2024-21907). | Upgrade to 13.0.3+ or remove it in favour of `System.Text.Json`. |
| SampleBankingApp/SampleBankingApp.csproj | 14 | `System.Data.SqlClient` `4.8.6` is the deprecated package that no longer receives fixes. | Migrate to `Microsoft.Data.SqlClient`. |
| SampleBankingApp/SampleBankingApp.csproj | 7 | `TreatWarningsAsErrors` is `false`, allowing nullable and security warnings to accumulate silently. | Enable it (at least for CI builds). |
| SampleBankingApp/SampleBankingApp.csproj | 9 | `<DebugType>full</DebugType>` is applied to Release, shipping PDBs with source paths. | Make it `Condition`-based on `'$(Configuration)'=='Debug'`. |

---

## 10. Missing Unit Tests

No test project (`*.Tests.csproj`, xUnit/NUnit/MSTest) exists in the solution, so nothing below is covered.

| File | Line | Issue | Fix |
|---|---|---|---|
| SampleBankingApp/Services/TransactionService.cs | 23 | `Transfer` has no test for the fee-vs-balance boundary (`fromBalance == amount` must fail because of the fee). | Add a test asserting a fee-inclusive balance check. |
| SampleBankingApp/Services/TransactionService.cs | 23 | `Transfer` has no test for self-transfer (`fromUserId == toUserId`). | Add a test asserting rejection and no balance change. |
| SampleBankingApp/Services/TransactionService.cs | 23 | `Transfer` has no test for `amount == 0`, `amount < 0` or a non-existent sender/recipient. | Add boundary/negative/missing-user tests. |
| SampleBankingApp/Services/TransactionService.cs | 23 | `Transfer` atomicity (partial DB failure) is untested, so a half-applied transfer would not be caught. | Add a test that fails the second update and asserts rollback. |
| SampleBankingApp/Services/TransactionService.cs | 63 | `Deposit` has no tests for `0`, negative, `1000000`, `1000000.01` or the 5% bonus calculation. | Add boundary tests around the cap and the bonus formula. |
| SampleBankingApp/Services/TransactionService.cs | 63 | `Deposit` ledger/balance consistency (recorded amount vs credited amount) is untested. | Assert the stored `Transactions.Amount` equals the credited amount. |
| SampleBankingApp/Services/AuthService.cs | 28 | `Login` has no tests for SQL-injection-shaped usernames, the backdoor path, or inactive users. | Add tests including a quote-bearing username and an `IsActive = 0` user. |
| SampleBankingApp/Services/AuthService.cs | 61 | `HashPasswordMd5` has no test pinning expected output (and no test asserting salts differ). | Add hash determinism/salt tests once the algorithm is replaced. |
| SampleBankingApp/Services/AuthService.cs | 68 | `GenerateJwtToken` has no test for claims content, issuer/audience or expiry. | Assert `NameIdentifier`, `Role`, `iss`, `aud` and `exp`. |
| SampleBankingApp/Services/UserService.cs | 68 | `GetUsersPage` pagination math (`page=1` must return the first page) is untested and currently wrong. | Add tests for pages 1, 2 and the last partial page. |
| SampleBankingApp/Services/UserService.cs | 68 | `GetUsersPage` clamping of `pageSize > 50`, `pageSize = 0` and `page = 0` is untested. | Add invalid-input pagination tests. |
| SampleBankingApp/Services/UserService.cs | 18 | `GetUserById`/`UpdateUser`/`DeleteUser` id boundaries (`0`, `1`, `1000000`, `1000001`) are untested. | Add `ArgumentException` boundary tests for all three methods. |
| SampleBankingApp/Services/UserService.cs | 95 | `SearchUsers` has no test for wildcard injection (`%`, `_`) or for the swallowed-exception path. | Add injection-escaping and DB-failure tests. |
| SampleBankingApp/Helpers/StringHelper.cs | 11 | `IsValidEmail` has no tests for null, empty, `254`/`255`-char inputs or malformed addresses. | Add boundary and null tests. |
| SampleBankingApp/Helpers/StringHelper.cs | 20 | `IsValidUsername` has no tests for length 2/3/20/21 or illegal characters. | Add boundary and character-set tests. |
| SampleBankingApp/Helpers/StringHelper.cs | 43 | `MaskAccountNumber`/`ObfuscateAccount` have no tests for null, empty and sub-4-character inputs (the latter currently throws). | Add null/short-input tests. |
| SampleBankingApp/Controllers/UserController.cs | 38 | No authorization test proves a non-owner cannot `PUT`/`DELETE` another user. | Add integration tests asserting `403` for cross-user access. |
| SampleBankingApp/Controllers/TransactionController.cs | 48 | No test covers `Refund` returning 500 due to `NotImplementedException` or missing ownership checks. | Add endpoint tests once refund is implemented. |
| SampleBankingApp/Controllers/AuthController.cs | 19 | No test covers failed-login responses, logging or rate limiting. | Add auth-flow integration tests including repeated failures. |
| SampleBankingApp/Services/EmailService.cs | 34 | Retry behaviour (`MaxRetries`, final rethrow) and the `SmtpClient` lifetime are untested. | Abstract the SMTP sender and test retry counting with a fake. |