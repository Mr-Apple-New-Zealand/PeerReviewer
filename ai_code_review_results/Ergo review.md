## 1. Security Vulnerabilities

| File | Line | Issue | Fix |
|---|---:|---|---|
| SampleBankingApp/appsettings.json | 3 | The production connection string authenticates as `sa` and commits its password. | Rotate the credential, remove it from source, and inject a least-privilege connection string from a secret store. |
| SampleBankingApp/appsettings.json | 3 | `TrustServerCertificate=True` bypasses proper SQL Server certificate validation. | Remove the setting and use encryption with a correctly trusted server certificate. |
| SampleBankingApp/appsettings.json | 6 | The HS256 signing key is a committed, guessable 10-character secret. | Use a randomly generated key of at least 32 bytes stored outside source control and rotate the exposed key. |
| SampleBankingApp/appsettings.json | 14 | The SMTP password is committed to source control. | Rotate the password and inject it through environment variables or a secret store. |
| SampleBankingApp/Data/DatabaseHelper.cs | 16 | The fallback connection string contains hardcoded `sa` credentials. | Remove the fallback and fail fast when `DefaultConnection` is not configured. |
| SampleBankingApp/Services/AuthService.cs | 17 | `AdminBypassPassword` is a hardcoded administrative credential. | Remove the credential and its associated bypass path entirely. |
| SampleBankingApp/Services/AuthService.cs | 53-55 | `Login` contains a backdoor that returns a `SuperAdmin` user without database authentication. | Delete the username/password bypass and require all administrators to authenticate through the normal credential path. |
| SampleBankingApp/Services/AuthService.cs | 32 | `Login` interpolates the username and password hash directly into SQL, allowing authentication bypass through the username. | Use a parameterized query with separate username and password-hash parameters. |
| SampleBankingApp/Services/AuthService.cs | 61-66 | `HashPasswordMd5` uses fast, unsalted MD5 for password storage. | Migrate to ASP.NET Core Identity, PBKDF2, bcrypt, or Argon2 with a unique salt per password. |
| SampleBankingApp/Services/AuthService.cs | 91-96 | `HashPasswordSha1` retains another fast, unsalted password-hashing implementation. | Remove the method rather than leaving an unsafe alternative available. |
| SampleBankingApp/Services/AuthService.cs | 98-107 | `ValidateToken` returns true for every nonempty token and never validates its signature, issuer, audience, or expiry. | Implement full `TokenValidationParameters` validation or remove the misleading method. |
| SampleBankingApp/Program.cs | 24 | `ValidateLifetime = false` allows expired JWTs to remain accepted indefinitely. | Set `ValidateLifetime` to true and configure an appropriate clock skew. |
| SampleBankingApp/Services/AuthService.cs | 84 | `GenerateJwtToken` issues tokens valid for 30 days, which is especially dangerous while lifetime validation is disabled. | Use short-lived access tokens and a separately secured refresh-token flow. |
| SampleBankingApp/Program.cs | 34 | `UseDeveloperExceptionPage` is unconditional and can expose stack traces and implementation details in production. | Enable it only in development and use a generic production exception handler. |
| SampleBankingApp/Program.cs | 36 | HTTPS redirection is commented out, leaving no HTTP-to-HTTPS enforcement or HSTS. | Enable HTTPS redirection and HSTS outside development. |
| SampleBankingApp/Program.cs | 38 | The CORS policy allows every origin, method, and header. | Restrict CORS to known origins, required methods, and required headers. |
| SampleBankingApp/Services/TransactionService.cs | 47 | `Transfer` builds the sender balance `UPDATE` by string interpolation. | Execute a parameterized update with typed balance and user-ID parameters. |
| SampleBankingApp/Services/TransactionService.cs | 48 | `Transfer` builds the recipient balance `UPDATE` by string interpolation. | Execute a parameterized update with typed balance and user-ID parameters. |
| SampleBankingApp/Services/TransactionService.cs | 71 | `Deposit` builds its balance `UPDATE` by string interpolation. | Execute a parameterized update with typed amount and user-ID parameters. |
| SampleBankingApp/Services/TransactionService.cs | 89-90 | `RecordTransaction` interpolates the user-controlled description and other values into an `INSERT`. | Parameterize every inserted value, especially `description` and `type`. |
| SampleBankingApp/Services/UserService.cs | 47 | `UpdateUser` interpolates email and username into an `UPDATE`, permitting SQL injection. | Use parameterized `Email`, `Username`, and `Id` values. |
| SampleBankingApp/Services/UserService.cs | 61 | `DeleteUser` constructs its `DELETE` through string interpolation. | Use a parameterized delete with a typed user-ID parameter. |
| SampleBankingApp/Services/UserService.cs | 99 | `SearchUsers` interpolates the search text into a `LIKE` predicate, permitting SQL injection. | Use `LIKE @Query` with a parameter and escape wildcard characters when literal matching is intended. |
| SampleBankingApp/Data/DatabaseHelper.cs | 29 | `ExecuteQuery` accepts raw table names and `WHERE` fragments and concatenates them into SQL. | Remove the helper or replace it with fixed queries, whitelisted identifiers, and parameters. |
| SampleBankingApp/Data/DatabaseHelper.cs | 50 | `ExecuteNonQuery` accepts arbitrary raw SQL, encouraging the injection flaws in its callers. | Replace it with a parameterized command API that accepts typed parameters. |
| SampleBankingApp/Controllers/UserController.cs | 38-43 | `UpdateUser` has no ownership or administrator check, so any authenticated user can modify any account. | Require the caller to own `id` or satisfy an explicit administrator policy. |
| SampleBankingApp/Controllers/UserController.cs | 56-61 | `DeleteUser` has no ownership or administrator check, so any authenticated user can delete any account. | Require the caller to own `id` or satisfy an explicit administrator policy. |
| SampleBankingApp/Controllers/UserController.cs | 21-28 | `GetUser` lets any authenticated user read another user's profile by changing `id`. | Enforce ownership or administrator authorization before returning the profile. |
| SampleBankingApp/Controllers/UserController.cs | 31-35 | `GetUsers` exposes the complete user directory to every authenticated user. | Restrict the endpoint to authorized staff or return a deliberately public, minimal directory DTO. |
| SampleBankingApp/Controllers/UserController.cs | 71-75 | `SearchUsers` lets every authenticated user search and retrieve other users' records. | Restrict the endpoint and apply an explicit data-access policy. |
| SampleBankingApp/Controllers/UserController.cs | 78-81 | `GetAuditLog` exposes audit data, including email addresses, to every authenticated user. | Restrict the endpoint to an audited administrator role and minimize exposed PII. |
| SampleBankingApp/Controllers/TransactionController.cs | 48-53 | `Refund` has no ownership or administrator authorization design for the transaction being refunded. | Require an administrator or verified transaction owner before implementing the refund. |
| SampleBankingApp/Controllers/UserController.cs | 28 | `GetUser` serializes the persistence entity, including sensitive email/balance data and an unnecessary `Password` member. | Return a purpose-built DTO that excludes credentials and unnecessary sensitive fields. |
| SampleBankingApp/Controllers/UserController.cs | 35 | `GetUsers` serializes persistence entities with sensitive profile data and a `Password` member. | Return minimal user DTOs and mark credential properties as non-serializable as defense in depth. |
| SampleBankingApp/Controllers/UserController.cs | 75 | `SearchUsers` returns the same overexposed persistence model as the other user endpoints. | Return a minimal search-result DTO without credential or unnecessary financial fields. |
| SampleBankingApp/Controllers/AuthController.cs | 19-22 | `Login` has no rate limiting, account lockout, or throttling after repeated failures. | Add IP/account-based rate limiting and a secure lockout or progressive-delay policy. |
| SampleBankingApp/Services/EmailService.cs | 29 | `EnableSsl = false` sends SMTP credentials and message content without transport encryption. | Enable TLS and use a validated certificate and an appropriate secure SMTP port. |
| SampleBankingApp/Services/EmailService.cs | 81-89 | `BuildHtmlTemplate` inserts the title and body without HTML encoding, and `SendWelcomeEmailHtml` passes a username into that HTML. | HTML-encode all dynamic values before constructing the message body. |
| SampleBankingApp/SampleBankingApp.csproj | 8-9 | Full debug symbols are enabled unconditionally and may be produced or deployed with release builds. | Restrict symbol generation to debug builds or use an approved private symbol-publishing process. |
| SampleBankingApp/appsettings.json | 23 | `AllowedHosts` is `*`, disabling host-header filtering. | Restrict allowed hosts to the application's actual deployment hostnames. |
| SampleBankingApp/Services/UserService.cs | 45 | `_auditLog` stores user email addresses in an unbounded static in-memory collection. | Minimize logged PII and use a protected, bounded audit store with a retention policy. |

## 2. Logic Errors

| File | Line | Issue | Fix |
|---|---:|---|---|
| SampleBankingApp/Services/TransactionService.cs | 25 | `Transfer` checks `amount < 0`, so a zero-value transfer is accepted and still creates a transaction and notification. | Require `amount > 0` before performing any reads or writes. |
| SampleBankingApp/Services/TransactionService.cs | 23 | `Transfer` has no self-transfer check, and its second balance update overwrites the first so a self-transfer can credit the account without the intended debit. | Reject `fromUserId == toUserId` before reading or updating balances. |
| SampleBankingApp/Services/TransactionService.cs | 42 | The balance check uses `amount` while the debit uses `amount + fee`, allowing the sender's balance to become negative. | Check `fromBalance >= totalDebit` and enforce that condition atomically in the update. |
| SampleBankingApp/Services/TransactionService.cs | 28-48 | `Transfer` reads and overwrites balances without a transaction, lock, or conditional update, so concurrent transfers can lose updates and overspend. | Use an appropriate transaction isolation level or atomic conditional updates with concurrency control. |
| SampleBankingApp/Services/TransactionService.cs | 23-77 | `Transfer` never calls `IsWithinDailyLimit`, so `MaxTransactionsPerDay` is not enforced. | Enforce the limit inside the transfer transaction or remove the unused limit code. |
| SampleBankingApp/Services/TransactionService.cs | 23 | Repeated identical transfer requests create independent transfers because there is no idempotency mechanism. | Require an idempotency key and enforce its uniqueness in persistent storage. |
| SampleBankingApp/Services/TransactionService.cs | 28-37 | `Transfer` does not verify that either the sender or recipient account is active. | Reject transfers involving inactive accounts before calculating or writing balances. |
| SampleBankingApp/Services/TransactionService.cs | 39 | `Math.Round` uses banker's rounding by default, which may not match the required financial rounding rule. | Specify the required `MidpointRounding` mode and test exact midpoint cases. |
| SampleBankingApp/Services/TransactionService.cs | 23 | `Transfer` accepts amounts with arbitrary decimal precision, allowing stored balances and the rounded fee to diverge. | Validate the amount's scale, normally to two decimal places, before calculating balances. |
| SampleBankingApp/Services/TransactionService.cs | 50 | `RecordTransaction` stores only `amount`, so the fee and total debit are absent from the transaction history. | Persist fee and total-debit fields or create separate balanced ledger entries. |
| SampleBankingApp/Services/TransactionService.cs | 68 | `Deposit` applies an unexplained 5% bonus and multiplies it by a no-op factor of `1`. | Confirm the intended business rate, remove the no-op, and move the approved rate into named configuration. |
| SampleBankingApp/Services/TransactionService.cs | 70-74 | `Deposit` ignores the affected-row count and returns success even when no user was updated. | Check account existence and active status and verify that exactly one balance row was updated. |
| SampleBankingApp/Services/TransactionService.cs | 73 | The balance is credited with `amount + interestBonus`, but `RecordTransaction` records only `amount`. | Record the actual credit and bonus components so the ledger reconciles with the balance. |
| SampleBankingApp/Services/TransactionService.cs | 73 | `Deposit` uses `FromUserId = 0` as a system sentinel without ensuring that such an account exists. | Use a nullable source or a configured system account with defined referential behavior. |
| SampleBankingApp/Services/UserService.cs | 72 | `GetUsersPage` calculates `skip = page * pageSize`, so the default page 1 skips the first page. | Use `(page - 1) * pageSize` for one-based pagination. |
| SampleBankingApp/Services/UserService.cs | 68-70 | `GetUsersPage` caps only the upper page size and accepts negative pages or nonpositive page sizes that cause empty results or SQL errors. | Require `page >= 1` and `pageSize >= 1` before calculating the offset. |
| SampleBankingApp/Services/UserService.cs | 38-49 | `UpdateUser` performs no email or username validation even though validation helpers exist. | Validate normalized email and username values before auditing or writing them. |
| SampleBankingApp/Services/UserService.cs | 47-49 | `UpdateUser` ignores the affected-row count and returns true when the target user does not exist. | Return success only when exactly one row was updated. |
| SampleBankingApp/Services/UserService.cs | 61-65 | `DeleteUser` ignores the affected-row count and returns true when no user was deleted. | Return a not-found result when the affected-row count is zero. |
| SampleBankingApp/Services/UserService.cs | 95-99 | `SearchUsers` does not reject null, empty, or whitespace queries, which become a match-all `LIKE` pattern. | Require a meaningful minimum query length before executing the search. |
| SampleBankingApp/Services/UserService.cs | 99 | User-supplied `%` and `_` wildcards are not escaped, so searches can match far more records than the literal input suggests. | Escape wildcard characters or explicitly document and constrain wildcard search semantics. |
| SampleBankingApp/Helpers/StringHelper.cs | 29-35 | `JoinWithSeparator` appends a trailing separator and produces incorrect output for nonempty input. | Use `string.Join(separator, items)` as the single implementation. |
| SampleBankingApp/Helpers/StringHelper.cs | 43-46 | `MaskAccountNumber` returns account numbers of four characters or fewer completely unmasked. | Define a safe short-value policy that masks the value or rejects it without revealing it. |
| SampleBankingApp/Helpers/StringHelper.cs | 54-57 | `ObfuscateAccount` throws for values shorter than four characters and behaves inconsistently with `MaskAccountNumber`. | Guard the length and consolidate both masking helpers into one well-defined implementation. |
| SampleBankingApp/Services/AuthService.cs | 28-59 | `Login` never updates `User.LastLoginAt`, leaving the model's login-audit field stale. | Update the timestamp on successful authentication or remove the unused property. |
| SampleBankingApp/Services/UserService.cs | 52-65 | `DeleteUser` permanently deletes an account holder without checking related financial records, risking lost audit history or foreign-key failures. | Prefer deactivation or soft deletion and define explicit referential behavior for financial records. |
| SampleBankingApp/Controllers/AuthController.cs | 20-22 | `Login` accepts empty usernames and passwords and sends them directly to the authentication query. | Require nonempty, length-bounded credentials before calling `AuthService.Login`. |
| SampleBankingApp/Services/UserService.cs | 38-49 | `UpdateUser` has no username or email uniqueness handling, allowing duplicates or raw database uniqueness failures. | Enforce normalized unique constraints and translate violations into a safe validation response. |

## 3. Error Handling

| File | Line | Issue | Fix |
|---|---:|---|---|
| SampleBankingApp/Services/TransactionService.cs | 47-50 | `Transfer` performs two balance updates and a transaction insert without a database transaction, so a later failure leaves partial writes committed. | Execute all writes atomically in one transaction and roll back on any failure. |
| SampleBankingApp/Services/TransactionService.cs | 70-73 | `Deposit` updates the balance and inserts the transaction record without an atomic transaction. | Wrap both writes in one transaction and commit only after both succeed. |
| SampleBankingApp/Services/TransactionService.cs | 52-57 | `Transfer` sends email after the database writes, so an SMTP failure can report failure after the transfer has already committed. | Commit first and dispatch a durable queued notification, or explicitly handle and reconcile notification failures. |
| SampleBankingApp/Services/UserService.cs | 105-108 | `SearchUsers` catches every exception and returns an empty list, making database failures indistinguishable from no matches. | Log and propagate a typed failure or return a result type that explicitly represents an error. |
| SampleBankingApp/Services/EmailService.cs | 75-78 | `SendWelcomeEmail` catches every exception and only writes to the console, so callers cannot detect failure. | Use structured logging and return a failure result or rethrow according to a documented contract. |
| SampleBankingApp/Controllers/UserController.cs | 48 | `UpdateUser` returns `ArgumentException.Message` directly to the client. | Return stable validation problem details rather than exposing exception text. |
| SampleBankingApp/Controllers/UserController.cs | 52 | `UpdateUser` returns arbitrary `Exception.Message` values that can disclose SQL, connection, or implementation details. | Log the exception and return a generic server-error response. |
| SampleBankingApp/Controllers/UserController.cs | 64-67 | `DeleteUser` catches all exceptions, including invalid-ID `ArgumentException`, and converts them into a 500 response. | Handle argument and not-found failures separately as 400 or 404 responses. |
| SampleBankingApp/Controllers/UserController.cs | 24 | `GetUser` does not handle `ArgumentException` from `GetUserById`, so an invalid ID becomes a 500 instead of a 400. | Validate the route value or map the argument failure to `BadRequest`. |
| SampleBankingApp/Controllers/UserController.cs | 34 | `GetUsers` does not handle invalid pagination values, allowing database exceptions to become 500 responses. | Validate page and page size before calling the service. |
| SampleBankingApp/Services/EmailService.cs | 56 | `SendTransferNotification` logs retry failures with `Console.WriteLine` instead of the application's logging pipeline. | Inject `ILogger<EmailService>` and log structured retry information without sensitive content. |
| SampleBankingApp/Services/EmailService.cs | 77 | `SendWelcomeEmail` writes failures with `Console.WriteLine`, bypassing structured logging and monitoring. | Inject `ILogger<EmailService>` and record the failure with appropriate context. |
| SampleBankingApp/Services/EmailService.cs | 53-59 | `SendTransferNotification` retries only `SmtpException` and retries immediately without delay or jitter. | Use a bounded retry policy for transient failures with exponential backoff and jitter. |
| SampleBankingApp/Services/EmailService.cs | 24 | A malformed `Email:SmtpPort` value causes `int.Parse` to throw during service construction. | Bind and validate SMTP options at startup using `TryParse` and options validation. |
| SampleBankingApp/Services/UserService.cs | 45 | `UpdateUser` writes its audit entry before the database operation, so failed attempts are indistinguishable from successful updates. | Record the operation outcome after the write or include an explicit success/failure status. |
| SampleBankingApp/Controllers/AuthController.cs | 19-22 | The authentication endpoint has no application-level rate limiter or account-lockout integration. | Register rate limiting and lockout services and apply them to the login endpoint. |

## 4. Resource Leaks

| File | Line | Issue | Fix |
|---|---:|---|---|
| SampleBankingApp/Data/DatabaseHelper.cs | 21-23 | `GetOpenConnection` does not dispose the connection if `Open` throws. | Dispose the connection in a catch/failure path before rethrowing. |
| SampleBankingApp/Data/DatabaseHelper.cs | 28 | `ExecuteQuery` never closes or disposes the connection returned by `GetOpenConnection`. | Wrap the connection in a `using` declaration. |
| SampleBankingApp/Data/DatabaseHelper.cs | 29 | `ExecuteQuery` never disposes its `SqlCommand`. | Create the command with a `using` declaration. |
| SampleBankingApp/Data/DatabaseHelper.cs | 30 | `ExecuteQuery` never disposes its `SqlDataAdapter`. | Create the adapter with a `using` declaration. |
| SampleBankingApp/Data/DatabaseHelper.cs | 44 | `ExecuteQuerySafe` never disposes its `SqlDataAdapter`. | Create the adapter with a `using` declaration. |
| SampleBankingApp/Data/DatabaseHelper.cs | 52 | `ExecuteNonQuery` skips `Close` when command execution throws and never explicitly disposes the connection. | Use a `using` declaration so cleanup occurs on success and failure paths. |
| SampleBankingApp/Data/DatabaseHelper.cs | 53 | `ExecuteNonQuery` never disposes its `SqlCommand`. | Create the command with a `using` declaration. |
| SampleBankingApp/Data/DatabaseHelper.cs | 63 | `TableExists` does not dispose the `DataTable` returned by `GetSchema`. | Wrap the schema result in a `using` declaration. |
| SampleBankingApp/Data/DatabaseHelper.cs | 74 | `ExecuteQueryWithParams` never disposes its `SqlDataAdapter`. | Create the adapter with a `using` declaration or remove the obsolete method. |
| SampleBankingApp/Services/AuthService.cs | 34 | `Login` opens a `SqlConnection` without disposing it, including on the early successful return. | Use a `using` declaration for the connection. |
| SampleBankingApp/Services/AuthService.cs | 37 | `Login` creates a `SqlCommand` without disposing it. | Use a `using` declaration for the command. |
| SampleBankingApp/Services/AuthService.cs | 38 | `Login` creates a `SqlDataReader` without closing or disposing it. | Use a `using` declaration for the reader. |
| SampleBankingApp/Services/EmailService.cs | 16-22 | `EmailService` holds an `IDisposable`, non-thread-safe `SmtpClient` for the whole scope and never disposes it. | Create clients per operation with `using` or implement `IDisposable` and dispose the field. |
| SampleBankingApp/Services/EmailService.cs | 39 | `SendTransferNotification` never disposes its `MailMessage`, including retry and exception paths. | Wrap the message in a `using` declaration. |
| SampleBankingApp/Services/EmailService.cs | 69 | `SendWelcomeEmail` never disposes its `MailMessage`. | Wrap the message in a `using` declaration. |
| SampleBankingApp/Services/EmailService.cs | 89 | `SendWelcomeEmailHtml` never disposes its `MailMessage`. | Wrap the message in a `using` declaration. |
| SampleBankingApp/Services/TransactionService.cs | 28 | `Transfer` does not dispose the sender `DataTable` returned by `ExecuteQuerySafe`. | Dispose the table or replace the helper with DTO-returning data access. |
| SampleBankingApp/Services/TransactionService.cs | 32 | `Transfer` does not dispose the recipient `DataTable` returned by `ExecuteQuerySafe`. | Dispose the table or replace the helper with DTO-returning data access. |
| SampleBankingApp/Services/TransactionService.cs | 79 | `IsWithinDailyLimit` does not dispose its result `DataTable`. | Dispose the table or replace the helper with a scalar query returning a DTO or integer. |
| SampleBankingApp/Services/UserService.cs | 27 | `GetUserById` does not dispose its result `DataTable`. | Dispose the table or replace the helper with DTO-returning data access. |
| SampleBankingApp/Services/UserService.cs | 74 | `GetUsersPage` does not dispose its result `DataTable`. | Dispose the table or replace the helper with DTO-returning data access. |
| SampleBankingApp/Services/UserService.cs | 99 | `SearchUsers` does not dispose the `DataTable` returned by `ExecuteQuery`. | Dispose the table on both success and exception paths or return DTOs directly. |

## 5. Null Reference Risks

| File | Line | Issue | Fix |
|---|---:|---|---|
| SampleBankingApp/Program.cs | 28 | `jwtSecret!` is passed to `Encoding.UTF8.GetBytes` without a null guard, so missing configuration crashes startup. | Validate the JWT secret during startup and fail with a clear configuration error. |
| SampleBankingApp/Services/AuthService.cs | 70 | `GenerateJwtToken` passes `_config["Jwt:SecretKey"]!` to `Encoding.UTF8.GetBytes` without a null guard. | Inject validated JWT options and reject missing or weak keys before token generation. |
| SampleBankingApp/Controllers/AuthController.cs | 22 | `Login` dereferences `request.Username` before checking whether `request` is null. | Guard the request or enforce a non-null validated body contract. |
| SampleBankingApp/Controllers/TransactionController.cs | 27 | `Transfer` calls `int.Parse(userIdClaim!)` when the claim may be null or nonnumeric. | Use `int.TryParse` and return an authentication or bad-request response on failure. |
| SampleBankingApp/Controllers/TransactionController.cs | 29 | `Transfer` dereferences `request.ToUserId` without checking whether `request` is null. | Guard the request or enforce a non-null validated body contract. |
| SampleBankingApp/Controllers/TransactionController.cs | 41 | `Deposit` calls `int.Parse(userIdClaim!)` when the claim may be null or nonnumeric. | Use `int.TryParse` and return an authentication or bad-request response on failure. |
| SampleBankingApp/Controllers/TransactionController.cs | 43 | `Deposit` dereferences `request.Amount` without checking whether `request` is null. | Guard the request or enforce a non-null validated body contract. |
| SampleBankingApp/Controllers/UserController.cs | 43 | `UpdateUser` dereferences `request.Email` and `request.Username` without checking whether `request` is null. | Guard the request or enforce a non-null validated body contract. |
| SampleBankingApp/Services/TransactionService.cs | 36 | `Transfer` accesses `fromUserTable.Rows[0]` without checking `Rows.Count`, so an unknown sender throws. | Check for an empty result and return a controlled sender-not-found failure. |
| SampleBankingApp/Services/TransactionService.cs | 37 | `Transfer` accesses `toUserTable.Rows[0]` without checking `Rows.Count`, so an unknown recipient throws. | Check for an empty result and return a controlled recipient-not-found failure. |
| SampleBankingApp/Helpers/StringHelper.cs | 13 | `IsValidEmail` dereferences `email.Length` before any null check. | Return false for null or use a nullable-aware guard before checking length. |
| SampleBankingApp/Helpers/StringHelper.cs | 22 | `IsValidUsername` dereferences `username.Length` before any null check. | Return false for null or use a nullable-aware guard before checking length. |
| SampleBankingApp/Helpers/StringHelper.cs | 32 | `JoinWithSeparator` enumerates `items` without checking whether the collection is null. | Guard `items` or define and document an empty-result behavior for null input. |
| SampleBankingApp/Helpers/StringHelper.cs | 45 | `MaskAccountNumber` dereferences `accountNumber.Length` before any null check. | Guard the input and define a safe null-masking policy. |
| SampleBankingApp/Helpers/StringHelper.cs | 56 | `ObfuscateAccount` dereferences `account` and uses a range that throws for values shorter than four characters. | Guard both null and minimum length before slicing. |
| SampleBankingApp/Services/EmailService.cs | 65 | `SendWelcomeEmail` calls `username.ToUpper()` without a null guard. | Validate the username and use a culture-appropriate or invariant conversion after the guard. |
| SampleBankingApp/Services/AuthService.cs | 30 | `Login` passes `password` to `Encoding.UTF8.GetBytes` without a null guard. | Reject null credentials before hashing. |
| SampleBankingApp/Services/AuthService.cs | 68 | `GenerateJwtToken` dereferences `user.Id` and other members without checking whether `user` is null. | Guard the parameter or enforce a non-null contract at the caller boundary. |
| SampleBankingApp/Services/EmailService.cs | 39 | `SendTransferNotification` passes an unvalidated `toEmail` value into `MailMessage`. | Validate the recipient address before constructing the message. |
| SampleBankingApp/Services/EmailService.cs | 69 | `SendWelcomeEmail` passes an unvalidated `toEmail` value into `MailMessage`. | Validate the recipient address before constructing the message. |
| SampleBankingApp/Services/EmailService.cs | 89 | `SendWelcomeEmailHtml` passes an unvalidated `toEmail` value into `MailMessage`. | Validate the recipient address before constructing the message. |
| SampleBankingApp/Data/DatabaseHelper.cs | 41 | `ExecuteQuerySafe` enumerates `parameters` without checking whether the dictionary is null. | Guard the dictionary or provide a non-null empty-parameter default. |

## 6. Dead Code

All 54 methods were enumerated and cross-referenced, with constructors treated as dependency-injection entry points and controller actions treated as HTTP entry points; every method whose name appears only at its own definition is listed below.

| File | Line | Issue | Fix |
|---|---:|---|---|
| SampleBankingApp/Data/DatabaseHelper.cs | 59 | `TableExists` has no caller. | Remove it or add a real caller with a defined purpose. |
| SampleBankingApp/Data/DatabaseHelper.cs | 68 | `ExecuteQueryWithParams` has no caller. | Remove it rather than retaining an unused data-access path. |
| SampleBankingApp/Data/DatabaseHelper.cs | 67 | `ExecuteQueryWithParams` is marked `[Obsolete]` but remains present and publicly callable. | Delete the obsolete method after confirming there are no external consumers. |
| SampleBankingApp/Helpers/StringHelper.cs | 11 | `IsValidEmail` has no caller. | Use it in request validation or remove it. |
| SampleBankingApp/Helpers/StringHelper.cs | 20 | `IsValidUsername` has no caller. | Use it in request validation or remove it. |
| SampleBankingApp/Helpers/StringHelper.cs | 29 | `JoinWithSeparator` has no caller. | Remove the broken implementation in favor of the `string.Join` version. |
| SampleBankingApp/Helpers/StringHelper.cs | 38 | `JoinWithSeparatorFixed` has no caller and is the unused fixed duplicate of `JoinWithSeparator`. | Keep this behavior as the single `JoinWithSeparator` implementation and delete the broken duplicate. |
| SampleBankingApp/Helpers/StringHelper.cs | 43 | `MaskAccountNumber` has no caller. | Remove it or consolidate it with the other masking helper before use. |
| SampleBankingApp/Helpers/StringHelper.cs | 54 | `ObfuscateAccount` has no caller. | Remove it or consolidate it with the other masking helper before use. |
| SampleBankingApp/Helpers/StringHelper.cs | 59 | `ToTitleCase` has no caller. | Remove it or add a real caller. |
| SampleBankingApp/Helpers/StringHelper.cs | 65 | `IsBlank` has no caller. | Remove it and use `string.IsNullOrWhiteSpace` directly where needed. |
| SampleBankingApp/Services/AuthService.cs | 91 | `HashPasswordSha1` has no caller. | Remove the unused weak hashing implementation. |
| SampleBankingApp/Services/AuthService.cs | 98 | `ValidateToken` has no caller. | Remove it or replace it with real validation and integrate it with authentication. |
| SampleBankingApp/Services/AuthService.cs | 103-107 | `ValidateToken` contains unreachable token-parsing code after an unconditional `return true`. | Remove the unreachable code and implement validation before any return. |
| SampleBankingApp/Services/EmailService.cs | 63 | `SendWelcomeEmail` has no caller. | Wire it to a real workflow or remove it. |
| SampleBankingApp/Services/EmailService.cs | 86 | `SendWelcomeEmailHtml` has no caller. | Wire it to a real workflow or remove it. |
| SampleBankingApp/Services/EmailService.cs | 81 | `BuildHtmlTemplate` is transitively dead because its only caller is the unused `SendWelcomeEmailHtml`. | Remove it with the unused HTML-email workflow or put that workflow into use. |
| SampleBankingApp/Services/TransactionService.cs | 77 | `IsWithinDailyLimit` has no caller. | Enforce it from `Transfer` or remove it. |
| SampleBankingApp/Services/TransactionService.cs | 94 | `FormatCurrency` has no caller. | Use it in notification formatting or remove it. |
| SampleBankingApp/Services/TransactionService.cs | 99-102 | `RefundTransaction` is a non-stub public operation that only throws `NotImplementedException`. | Implement and test the refund or remove the endpoint and service method until it is supported. |
| SampleBankingApp/Services/AuthService.cs | 14-21 | The injected `_db` field is never used because `Login` creates its own connection. | Remove the field and constructor dependency or use the injected data-access abstraction. |
| SampleBankingApp/Controllers/TransactionController.cs | 15-19 | The injected `_logger` field is never used. | Remove the field and constructor parameter or add meaningful logging. |
| SampleBankingApp/Services/UserService.cs | 11 | `_requestCount` is written but never read. | Remove it or expose it through a correctly implemented metrics mechanism. |
| SampleBankingApp/Services/UserService.cs | 25-59 | `_requestCount` is incremented only in `GetUserById` and `DeleteUser`, so even its writes do not represent a coherent request metric. | Remove the increments or define and implement consistent counting semantics. |
| SampleBankingApp/Services/TransactionService.cs | 12 | `MaxTransactionsPerDay` is effectively dead because its only consumer is the unused `IsWithinDailyLimit`. | Enforce the limit or remove the constant and helper together. |
| SampleBankingApp/Models/Transaction.cs | 3 | The `Transaction` model has no source usage because transaction records are handled only through raw SQL. | Use the model in a repository/ledger implementation or remove it. |
| SampleBankingApp/Models/User.cs | 13 | `LastLoginAt` is never mapped, updated, or read. | Implement login timestamp handling or remove the property. |
| SampleBankingApp/SampleBankingApp.csproj | 15 | The `Newtonsoft.Json` package has no source usage and is not registered with MVC. | Remove the unused package reference. |
| SampleBankingApp/Services/EmailService.cs | 11 | `WelcomeSubject` is used only by the two unused welcome-email methods. | Remove it with those methods or put the welcome-email workflow into use. |

## 7. Magic Strings and Numbers

| File | Line | Issue | Fix |
|---|---:|---|---|
| SampleBankingApp/Services/AuthService.cs | 17 | `AdminBypassPassword` embeds a privileged credential as a source literal. | Remove the bypass rather than moving the credential to another hardcoded location. |
| SampleBankingApp/Services/AuthService.cs | 53 | The privileged username `"admin"` is hardcoded. | Remove the bypass or use a validated administrative identity configuration. |
| SampleBankingApp/Services/AuthService.cs | 55 | The role name `"SuperAdmin"` is hardcoded. | Define role names in a shared authorization constants or policy location. |
| SampleBankingApp/Services/AuthService.cs | 84 | The JWT lifetime uses the inline value `30` days. | Move token lifetime to validated configuration. |
| SampleBankingApp/Data/DatabaseHelper.cs | 16 | The fallback server, database, username, and password are embedded in a source connection string. | Remove the fallback and require validated configuration. |
| SampleBankingApp/Services/EmailService.cs | 24 | The fallback SMTP port `"25"` is hardcoded. | Move the port to validated email configuration. |
| SampleBankingApp/Services/EmailService.cs | 40 | The sender address `notifications@company.com` is hardcoded. | Move the sender address to validated email configuration. |
| SampleBankingApp/Services/EmailService.cs | 67 | The support address `support@company.com` is hardcoded. | Move the support address to validated configuration. |
| SampleBankingApp/Services/EmailService.cs | 69 | The sender address `notifications@company.com` is repeated in `SendWelcomeEmail`. | Use the same configured sender value as the other email methods. |
| SampleBankingApp/appsettings.json | 13 | `notifications@company.com` is also embedded as the SMTP username, coupling it to source literals. | Separate SMTP credentials from the configured sender identity where appropriate. |
| SampleBankingApp/Services/EmailService.cs | 36 | The currency symbol `$` is hardcoded in the transfer notification. | Use a configured currency formatter based on the transaction currency. |
| SampleBankingApp/Services/TransactionService.cs | 11 | `TransactionFeeRate` is a named constant but remains a hardcoded business rate in source. | Move the fee rate to validated configuration with an auditable default. |
| SampleBankingApp/Services/TransactionService.cs | 12 | `MaxTransactionsPerDay` is a hardcoded business limit in source. | Move the limit to validated configuration. |
| SampleBankingApp/Services/TransactionService.cs | 39 | The fee-rounding precision uses the inline value `2`. | Define a named money-scale constant or use a currency-aware money type. |
| SampleBankingApp/Services/TransactionService.cs | 65 | The deposit cap uses the inline value `1000000`. | Move the cap to a named validated configuration value. |
| SampleBankingApp/Services/TransactionService.cs | 68 | The deposit bonus rate uses the inline value `0.05m`. | Move the approved rate to named configuration. |
| SampleBankingApp/Services/TransactionService.cs | 68 | The multiplier `* 1` is a meaningless inline literal. | Remove the no-op multiplier. |
| SampleBankingApp/Services/TransactionService.cs | 50 | The transaction type `"Transfer"` is hardcoded. | Use a shared constant or enum for transaction types. |
| SampleBankingApp/Services/TransactionService.cs | 73 | The transaction type `"Deposit"` is hardcoded. | Use a shared constant or enum for transaction types. |
| SampleBankingApp/Services/TransactionService.cs | 90 | The transaction status `'Completed'` is hardcoded in SQL. | Use a shared status constant or enum and pass it as a parameter. |
| SampleBankingApp/Services/TransactionService.cs | 96 | `FormatCurrency` hardcodes the `$` symbol. | Use a configured currency formatter. |
| SampleBankingApp/Services/UserService.cs | 22 | `GetUserById` uses the inline maximum ID `1000000`. | Replace the arbitrary limit with a shared validation constant or remove it. |
| SampleBankingApp/Services/UserService.cs | 42 | `UpdateUser` repeats the inline maximum ID `1000000`. | Use the same shared validation rule as the other user methods. |
| SampleBankingApp/Services/UserService.cs | 56 | `DeleteUser` repeats the inline maximum ID `1000000`. | Use the same shared validation rule as the other user methods. |
| SampleBankingApp/Services/UserService.cs | 70 | `GetUsersPage` uses the inline page-size cap `50`. | Move the cap to named or configured pagination options. |
| SampleBankingApp/Controllers/UserController.cs | 32 | `GetUsers` uses the inline default page size `20`. | Move the default to named or configured pagination options. |
| SampleBankingApp/Helpers/StringHelper.cs | 13 | `IsValidEmail` uses the inline maximum length `254`. | Define a named email-length constant. |
| SampleBankingApp/Helpers/StringHelper.cs | 22 | `IsValidUsername` uses the inline minimum `3` and maximum `20`. | Define named username-length constants shared with request validation. |
| SampleBankingApp/Helpers/StringHelper.cs | 45-50 | `MaskAccountNumber` repeats the inline visible-digit count `4`. | Define a named visible-suffix-length constant. |
| SampleBankingApp/Helpers/StringHelper.cs | 56 | `ObfuscateAccount` repeats the inline suffix length `4`. | Use the same named masking constant as the consolidated masking helper. |
| SampleBankingApp/Controllers/TransactionController.cs | 58 | `Refund` uses the numeric status code `500`. | Use `StatusCodes.Status500InternalServerError`. |
| SampleBankingApp/Controllers/UserController.cs | 52 | `UpdateUser` uses the numeric status code `500`. | Use `StatusCodes.Status500InternalServerError`. |
| SampleBankingApp/Controllers/UserController.cs | 67 | `DeleteUser` uses the numeric status code `500`. | Use `StatusCodes.Status500InternalServerError`. |
| SampleBankingApp/Data/DatabaseHelper.cs | 15 | The configuration key `"DefaultConnection"` is hardcoded. | Centralize configuration keys or bind a strongly typed settings object. |
| SampleBankingApp/Services/AuthService.cs | 34 | The configuration key `"DefaultConnection"` is repeated instead of using the injected `DatabaseHelper`. | Use the injected data-access abstraction and centralized configuration. |
| SampleBankingApp/Program.cs | 16 | The configuration key `"Jwt:SecretKey"` is hardcoded. | Bind a strongly typed JWT options object. |
| SampleBankingApp/Services/AuthService.cs | 70 | The configuration key `"Jwt:SecretKey"` is repeated. | Inject the same validated JWT options used by `Program`. |
| SampleBankingApp/Program.cs | 26 | The configuration key `"Jwt:Issuer"` is hardcoded. | Bind a strongly typed JWT options object. |
| SampleBankingApp/Services/AuthService.cs | 81 | The configuration key `"Jwt:Issuer"` is repeated. | Inject the same validated JWT options used by `Program`. |
| SampleBankingApp/Program.cs | 27 | The configuration key `"Jwt:Audience"` is hardcoded. | Bind a strongly typed JWT options object. |
| SampleBankingApp/Services/AuthService.cs | 82 | The configuration key `"Jwt:Audience"` is repeated. | Inject the same validated JWT options used by `Program`. |
| SampleBankingApp/Services/EmailService.cs | 22 | The configuration key `"Email:SmtpHost"` is hardcoded. | Bind a strongly typed email options object. |
| SampleBankingApp/Services/EmailService.cs | 24 | The configuration key `"Email:SmtpPort"` is hardcoded. | Bind a strongly typed email options object. |
| SampleBankingApp/Services/EmailService.cs | 26 | The configuration key `"Email:Username"` is hardcoded. | Bind a strongly typed email options object. |
| SampleBankingApp/Services/EmailService.cs | 27 | The configuration key `"Email:Password"` is hardcoded. | Bind a strongly typed email options object populated from a secret store. |

## 8. Anti-patterns and Code Quality

| File | Line | Issue | Fix |
|---|---:|---|---|
| SampleBankingApp/Helpers/StringHelper.cs | 31-35 | `JoinWithSeparator` concatenates strings inside a loop, causing quadratic copying and a trailing separator. | Replace the loop with `string.Join`. |
| SampleBankingApp/Services/UserService.cs | 87-91 | `GetAuditReport` concatenates strings inside a loop, causing quadratic copying. | Use `string.Join` or a `StringBuilder` over a stable snapshot. |
| SampleBankingApp/Helpers/StringHelper.cs | 16 | `IsValidEmail` constructs a new `Regex` on every call. | Use a static readonly regex or a source-generated regex. |
| SampleBankingApp/Helpers/StringHelper.cs | 25 | `IsValidUsername` constructs a new `Regex` on every call. | Use a static readonly regex or a source-generated regex. |
| SampleBankingApp/Services/UserService.cs | 10 | `_auditLog` is shared mutable static state backed by a non-thread-safe `List<string>`. | Use a synchronized or concurrent bounded store, preferably outside the scoped service. |
| SampleBankingApp/Services/UserService.cs | 11 | `_requestCount` is shared mutable static state without synchronization. | Remove it or use an appropriate atomic metrics primitive. |
| SampleBankingApp/Services/UserService.cs | 25 | `GetUserById` performs a non-atomic `_requestCount++` on shared static state. | Remove the counter or use `Interlocked.Increment`. |
| SampleBankingApp/Services/UserService.cs | 59 | `DeleteUser` performs a non-atomic `_requestCount++` on shared static state. | Remove the counter or use `Interlocked.Increment`. |
| SampleBankingApp/Services/UserService.cs | 45 | `UpdateUser` calls `_auditLog.Add` without synchronization while other requests may read or write the list. | Use a lock, concurrent collection, or persistent audit store. |
| SampleBankingApp/Services/UserService.cs | 64 | `DeleteUser` calls `_auditLog.Add` without synchronization while other requests may read or write the list. | Use a lock, concurrent collection, or persistent audit store. |
| SampleBankingApp/Services/UserService.cs | 88 | `GetAuditReport` enumerates `_auditLog` while concurrent writes can cause collection-modified exceptions or inconsistent output. | Enumerate a snapshot created under synchronization. |
| SampleBankingApp/Services/UserService.cs | 10 | `_auditLog` grows without bound for the lifetime of the process. | Use bounded retention or persistent storage with an explicit retention policy. |
| SampleBankingApp/Helpers/StringHelper.cs | 65-70 | `IsBlank` reimplements `string.IsNullOrWhiteSpace`. | Replace the method body with `string.IsNullOrWhiteSpace(value)`. |
| SampleBankingApp/Helpers/StringHelper.cs | 29-36 | `JoinWithSeparator` reimplements `string.Join` incorrectly. | Delete it and use the standard library implementation. |
| SampleBankingApp/Helpers/StringHelper.cs | 38-41 | `JoinWithSeparatorFixed` duplicates the intended behavior of `JoinWithSeparator` under a second public name. | Consolidate both names into one standard-library-based helper. |
| SampleBankingApp/Helpers/StringHelper.cs | 43-52 | `MaskAccountNumber` duplicates account-masking behavior with different short-value semantics from `ObfuscateAccount`. | Consolidate both methods into one tested masking helper. |
| SampleBankingApp/Helpers/StringHelper.cs | 54-57 | `ObfuscateAccount` duplicates account-masking behavior and throws where `MaskAccountNumber` returns input unchanged. | Consolidate both methods into one tested masking helper. |
| SampleBankingApp/Data/DatabaseHelper.cs | 19-24 | `GetOpenConnection` transfers ownership of an open disposable connection to callers without a documented contract, and current callers do not dispose it. | Prefer execution helpers that own connections internally or document and enforce `using` at every caller. |
| SampleBankingApp/Data/DatabaseHelper.cs | 42 | `ExecuteQuerySafe` uses `AddWithValue`, which infers parameter types from runtime values and can cause conversion and plan-cache problems. | Use `Add` with explicit `SqlDbType`, size, precision, and scale. |
| SampleBankingApp/Data/DatabaseHelper.cs | 29 | `ExecuteQuery` uses `SELECT *`, overfetching every column including credential data. | Select only the columns required by the caller. |
| SampleBankingApp/Services/AuthService.cs | 32 | `Login` uses `SELECT *` even though it maps only a subset of user columns. | Select an explicit column list. |
| SampleBankingApp/Services/TransactionService.cs | 29 | The sender lookup in `Transfer` uses `SELECT *` and retrieves unnecessary credential and profile columns. | Select only balance, email, username, and active-status columns needed for the operation. |
| SampleBankingApp/Services/TransactionService.cs | 33 | The recipient lookup in `Transfer` uses `SELECT *` and retrieves unnecessary credential and profile columns. | Select only balance, username, and active-status columns needed for the operation. |
| SampleBankingApp/Services/UserService.cs | 28 | `GetUserById` uses `SELECT *` despite mapping a fixed user shape. | Select an explicit column list matching the DTO or mapping method. |
| SampleBankingApp/Services/UserService.cs | 75 | `GetUsersPage` uses `SELECT *` for every row in the page. | Select an explicit column list matching the returned user shape. |
| SampleBankingApp/Services/UserService.cs | 20-23 | `GetUserById` contains the same ID-validation block repeated in two other service methods. | Extract a shared `ValidateUserId` helper. |
| SampleBankingApp/Services/UserService.cs | 40-43 | `UpdateUser` repeats the ID-validation block from `GetUserById` and `DeleteUser`. | Extract a shared `ValidateUserId` helper. |
| SampleBankingApp/Services/UserService.cs | 54-57 | `DeleteUser` repeats the ID-validation block from `GetUserById` and `UpdateUser`. | Extract a shared `ValidateUserId` helper. |
| SampleBankingApp/Controllers/TransactionController.cs | 26-27 | `Transfer` duplicates claim extraction and parsing logic from `Deposit`. | Extract a helper that returns a validated caller ID or an authorization failure. |
| SampleBankingApp/Controllers/TransactionController.cs | 40-41 | `Deposit` duplicates claim extraction and parsing logic from `Transfer`. | Extract a helper that returns a validated caller ID or an authorization failure. |
| SampleBankingApp/Services/AuthService.cs | 42-50 | `Login` manually maps user columns in a way that duplicates `UserService.MapRowToUser`. | Centralize user mapping in one repository or mapper. |
| SampleBankingApp/Services/UserService.cs | 113-122 | `MapRowToUser` duplicates the user-mapping responsibility embedded in `AuthService.Login`. | Centralize user mapping in one repository or mapper. |
| SampleBankingApp/Services/EmailService.cs | 56 | `SendTransferNotification` uses `Console.WriteLine` instead of the application's logging abstraction. | Inject and use `ILogger<EmailService>`. |
| SampleBankingApp/Services/EmailService.cs | 77 | `SendWelcomeEmail` uses `Console.WriteLine` instead of the application's logging abstraction. | Inject and use `ILogger<EmailService>`. |
| SampleBankingApp/Services/EmailService.cs | 39-43 | `SendTransferNotification` repeats sender/message construction used by the other email methods. | Extract a configured `MailMessage` factory. |
| SampleBankingApp/Services/EmailService.cs | 69 | `SendWelcomeEmail` repeats sender/message construction used by the other email methods. | Extract a configured `MailMessage` factory. |
| SampleBankingApp/Services/EmailService.cs | 89-90 | `SendWelcomeEmailHtml` repeats sender/message construction used by the other email methods. | Extract a configured `MailMessage` factory. |
| SampleBankingApp/Services/AuthService.cs | 28-59 | `Login` combines password hashing, SQL construction, connection management, row mapping, and backdoor handling. | Split credential verification, data access, and mapping into named helpers and remove the backdoor. |
| SampleBankingApp/Services/TransactionService.cs | 23-61 | `Transfer` combines validation, account loading, fee calculation, balance persistence, transaction recording, and notification. | Split it into validation, account-loading, calculation, persistence, recording, and notification helpers coordinated by a transaction. |
| SampleBankingApp/Services/TransactionService.cs | 63-75 | `Deposit` combines validation, bonus calculation, balance persistence, and transaction recording. | Split validation, calculation, persistence, and recording into named helpers. |
| SampleBankingApp/Services/UserService.cs | 68-83 | `GetUsersPage` combines pagination normalization, offset calculation, querying, and row mapping. | Split pagination normalization and mapping from the data-access call. |
| SampleBankingApp/Services/UserService.cs | 38-50 | `UpdateUser` combines validation, auditing, SQL construction, and persistence. | Split validation, audit recording, and repository persistence into named helpers. |
| SampleBankingApp/Services/UserService.cs | 52-66 | `DeleteUser` combines validation, request counting, SQL construction, persistence, and auditing. | Split validation, persistence, and audit recording into named helpers and remove the counter. |
| SampleBankingApp/Services/EmailService.cs | 34-61 | `SendTransferNotification` combines body construction, message construction, retry control, SMTP sending, and logging. | Split message creation from a reusable retry/send helper. |
| SampleBankingApp/Services/EmailService.cs | 63-79 | `SendWelcomeEmail` combines body construction, message construction, SMTP sending, and exception handling. | Split message creation, sending, and outcome handling into named helpers. |
| SampleBankingApp/Services/EmailService.cs | 86-92 | `SendWelcomeEmailHtml` combines HTML generation, message construction, and SMTP sending. | Split template rendering, message creation, and sending into named helpers. |
| SampleBankingApp/Services/EmailService.cs | 18-32 | The `EmailService` constructor combines configuration reading, SMTP client creation, credential setup, and transport setup. | Bind validated email options and move client creation into a factory. |
| SampleBankingApp/Services/UserService.cs | 95-109 | `SearchUsers` combines query construction, execution, row mapping, and exception translation. | Split querying and mapping from error handling and let failures propagate explicitly. |

## 9. Configuration Issues

| File | Line | Issue | Fix |
|---|---:|---|---|
| SampleBankingApp/Program.cs | 34 | `UseDeveloperExceptionPage` is enabled unconditionally rather than only for development. | Use `if (app.Environment.IsDevelopment())` and configure a generic production handler. |
| SampleBankingApp/Program.cs | 24 | JWT lifetime validation is disabled in configuration. | Set `ValidateLifetime` to true and configure token lifetime and clock skew explicitly. |
| SampleBankingApp/Program.cs | 36 | HTTPS redirection is commented out and no HSTS policy is configured. | Enable HTTPS redirection and HSTS for non-development environments. |
| SampleBankingApp/Program.cs | 38 | CORS is configured as an unrestricted inline policy. | Define a named environment-specific policy with explicit trusted origins, methods, and headers. |
| SampleBankingApp/Program.cs | 26-28 | JWT issuer, audience, and signing key are not validated at startup. | Bind and validate a JWT options object, failing fast on missing, weak, or inconsistent values. |
| SampleBankingApp/Program.cs | 9-14 | No rate-limiting services or policies are registered for authentication or other endpoints. | Register and apply rate limiting appropriate to login and financial operations. |
| SampleBankingApp/appsettings.json | 18 | The default production log level is `Debug`. | Use `Information` or higher by default and enable debug logging only in targeted environments. |
| SampleBankingApp/appsettings.json | 19 | Microsoft framework namespaces are logged at `Debug`, creating excessive and potentially sensitive production logs. | Raise framework logging to `Warning` or `Information` in production. |
| SampleBankingApp/appsettings.json | 20 | System namespaces are logged at `Debug`, creating excessive and potentially sensitive production logs. | Raise system logging to `Warning` or `Information` in production. |
| SampleBankingApp/appsettings.json | 3 | Production database credentials and the privileged `sa` account are committed in configuration. | Remove and rotate the credentials and inject a least-privilege connection string from a secret store. |
| SampleBankingApp/appsettings.json | 3 | `TrustServerCertificate=True` weakens SQL transport security. | Remove the setting and configure a trusted certificate with encryption. |
| SampleBankingApp/appsettings.json | 6 | The committed JWT secret is weak and may be too short for reliable HS256 use. | Generate a cryptographically random key of at least 32 bytes and store it outside source control. |
| SampleBankingApp/appsettings.json | 14 | The SMTP password is committed in configuration. | Remove and rotate the password and inject it from a secret store. |
| SampleBankingApp/appsettings.json | 23 | `AllowedHosts` is set to `*`. | Restrict it to known deployment hostnames. |
| SampleBankingApp/SampleBankingApp.csproj | 4 | `net8.0` is out of support as of December 2026. | Upgrade to a supported .NET LTS target and matching package versions. |
| SampleBankingApp/SampleBankingApp.csproj | 8 | `DebugSymbols` is unconditionally true. | Make symbol settings configuration-specific and control release symbol handling explicitly. |
| SampleBankingApp/SampleBankingApp.csproj | 9 | `DebugType` is unconditionally set to `full`. | Avoid full debug information in release artifacts unless it is securely managed. |
| SampleBankingApp/SampleBankingApp.csproj | 13 | `Microsoft.AspNetCore.Authentication.JwtBearer` is pinned to the old 8.0.0 release. | Upgrade to a supported framework version with current servicing fixes. |
| SampleBankingApp/SampleBankingApp.csproj | 15 | `Newtonsoft.Json` 12.0.3 is unused and affected by known denial-of-service issues fixed in later releases. | Remove the package or upgrade to a current patched release if it becomes necessary. |
| SampleBankingApp/SampleBankingApp.csproj | 16 | `System.IdentityModel.Tokens.Jwt` is pinned to the old 7.0.0 release. | Upgrade to a supported version compatible with the target framework and current JWT bearer package. |
| SampleBankingApp/SampleBankingApp.csproj | 14 | The application uses the legacy `System.Data.SqlClient` provider pinned to 4.8.6. | Evaluate the supported `Microsoft.Data.SqlClient` provider and keep the selected provider fully patched. |
| SampleBankingApp/SampleBankingApp.csproj | 7 | `TreatWarningsAsErrors` is false, allowing warnings such as unreachable code to pass unnoticed. | Enable warnings-as-errors at least for release and CI builds after addressing existing warnings. |
| SampleBankingApp/Services/EmailService.cs | 29 | SMTP transport security is hardcoded off instead of being environment-configurable and secure by default. | Enable TLS through validated configuration and reject insecure production settings. |
| SampleBankingApp/Services/EmailService.cs | 24 | The SMTP port falls back to hardcoded port 25. | Require a validated configured port appropriate for the selected TLS mode. |
| SampleBankingApp/Services/EmailService.cs | 22-27 | SMTP host, port, username, and password are read without options validation. | Bind and validate an email options object at startup. |
| SampleBankingApp/Data/DatabaseHelper.cs | 16 | A production-like credentialed connection string is embedded as a configuration fallback. | Remove the fallback and require validated environment-specific configuration. |
| SampleBankingApp/Services/AuthService.cs | 17 | An administrative bypass credential is embedded in source instead of being rejected by configuration validation. | Remove the backdoor and enforce normal identity configuration. |
| SampleBankingApp/Services/AuthService.cs | 70-82 | Token generation independently consumes unvalidated JWT configuration rather than the validated settings used by authentication. | Inject one validated JWT options object into both authentication setup and token generation. |
| SampleBankingApp | N/A | No `appsettings.Production.json` or equivalent environment-specific override file is present. | Add production overrides for logging and nonsecret settings while keeping secrets in a secret store. |

## 10. Missing Unit Tests

No test project or test source files are present in the supplied source tree.

| File | Line | Issue | Fix |
|---|---:|---|---|
| SampleBankingApp/Services/AuthService.cs | 28-59 | `Login` needs tests for valid credentials, invalid credentials, inactive users, empty input, SQL-injection payloads, and removal of the admin bypass. | Add integration tests against a controlled test database and assert that only legitimate active users authenticate. |
| SampleBankingApp/Services/AuthService.cs | 61-66 | Password hashing needs tests proving unique salts, non-MD5 storage, and successful verification after migration. | Add tests around the replacement password hasher and any legacy-hash migration path. |
| SampleBankingApp/Services/AuthService.cs | 68-89 | `GenerateJwtToken` needs tests for claims, issuer, audience, signing key, and expiration. | Decode generated tokens in tests and assert every security-relevant property. |
| SampleBankingApp/Program.cs | 20-29 | JWT validation needs tests for expired, tampered, wrong-issuer, wrong-audience, and wrongly signed tokens. | Add authentication integration tests and require expired or invalid tokens to be rejected. |
| SampleBankingApp/Controllers/AuthController.cs | 19-31 | Login needs tests for null or empty requests, generic failure responses, throttling, and lockout behavior. | Add controller integration tests covering both successful and repeated failed authentication attempts. |
| SampleBankingApp/Controllers/TransactionController.cs | 23-46 | `Transfer` and `Deposit` need tests for missing or malformed name-identifier claims and null request bodies. | Assert controlled 400 or 401 responses rather than exceptions. |
| SampleBankingApp/Services/TransactionService.cs | 23-61 | `Transfer` needs boundary tests for zero, negative, self-transfer, and excessively precise amounts. | Assert rejection before any balance, transaction, or email side effect occurs. |
| SampleBankingApp/Services/TransactionService.cs | 39-45 | Fee calculation needs tests where balance equals amount, equals amount plus fee, and falls between those boundaries. | Assert exact fee rounding and verify that no successful transfer can produce a negative balance. |
| SampleBankingApp/Services/TransactionService.cs | 28-37 | `Transfer` needs tests for nonexistent and inactive sender or recipient accounts. | Assert controlled failures and no writes or notifications. |
| SampleBankingApp/Services/TransactionService.cs | 47-50 | `Transfer` needs rollback tests for failure of the second balance update and failure of `RecordTransaction`. | Use a transactional test database and assert that all balances and records remain unchanged after rollback. |
| SampleBankingApp/Services/TransactionService.cs | 52-57 | `Transfer` needs a test where SMTP fails after the database commit. | Assert a documented outcome that does not falsely report the committed transfer as rolled back. |
| SampleBankingApp/Services/TransactionService.cs | 23-84 | `Transfer` needs concurrency, daily-limit, and duplicate-request tests. | Simulate concurrent and repeated requests and assert no overspending, limit bypass, or duplicate transfer. |
| SampleBankingApp/Services/TransactionService.cs | 87-92 | `RecordTransaction` needs tests with quotes and SQL-injection payloads in the description. | Assert that the description is stored literally and cannot alter the SQL statement. |
| SampleBankingApp/Services/TransactionService.cs | 63-75 | `Deposit` needs tests at zero, negative values, exactly 1,000,000, above the cap, and with the intended bonus rate. | Assert boundary acceptance or rejection and reconcile the recorded transaction with the credited balance. |
| SampleBankingApp/Services/TransactionService.cs | 70-74 | `Deposit` needs tests for nonexistent or inactive users and failure of the transaction insert. | Assert no false success and no balance change without the corresponding ledger record. |
| SampleBankingApp/Services/UserService.cs | 68-83 | `GetUsersPage` needs tests for page 1, page 2, the last page, page zero, negative pages, zero or negative page sizes, and sizes above 50. | Assert one-based offsets, correct capping, controlled validation failures, and no skipped first page. |
| SampleBankingApp/Services/UserService.cs | 38-65 | `UpdateUser` and `DeleteUser` need tests for invalid IDs, nonexistent IDs, invalid email or username, uniqueness conflicts, and SQL-injection payloads. | Assert correct affected-row handling, validation, parameterization, and no unintended writes. |
| SampleBankingApp/Controllers/UserController.cs | 21-81 | Every user endpoint needs ownership and administrator authorization tests. | Assert that one user cannot read, modify, delete, search, or audit another user's protected data without the required policy. |
| SampleBankingApp/Controllers/UserController.cs | 28-75 | User responses need serialization tests proving credential and unnecessary sensitive fields are absent. | Assert the exact DTO schema rather than serializing the `User` persistence model. |
| SampleBankingApp/Controllers/TransactionController.cs | 48-60 | `Refund` needs tests for its current not-implemented response and future owner/admin authorization. | Assert a controlled unsupported response now and add refund-specific authorization and accounting tests with the implementation. |
| SampleBankingApp/Services/UserService.cs | 95-109 | `SearchUsers` needs tests for empty queries, wildcard input, SQL-injection payloads, and database failures. | Assert literal parameterized matching and an explicit error result instead of an empty success list. |
| SampleBankingApp/Data/DatabaseHelper.cs | 26-57 | Database helpers need tests proving parameters remain data and connections, commands, readers, and adapters are cleaned up on success and failure. | Add integration tests with fault-injecting commands and resource-tracking fakes where practical. |
| SampleBankingApp/Helpers/StringHelper.cs | 11-71 | String helpers need null, empty, whitespace, length-boundary, short-account, and multi-item separator tests. | Assert no null exceptions, correct masking, no trailing separator, and standard-library-equivalent blank handling. |
| SampleBankingApp/Services/EmailService.cs | 18-92 | Email tests need missing configuration, TLS settings, transient SMTP failures, retry exhaustion, and disposal coverage. | Use an SMTP abstraction or test double and assert bounded retries, correct outcomes, and deterministic cleanup. |
| SampleBankingApp/Services/UserService.cs | 10-92 | Static audit and request-count state needs concurrent read/write tests. | Run parallel operations and assert no collection-modified exceptions, lost updates, or cross-request data leakage. |