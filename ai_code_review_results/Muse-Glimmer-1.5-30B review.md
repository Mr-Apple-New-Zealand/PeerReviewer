## 1. Security Vulnerabilities
| File | Line | Issue | Fix |
|---|---|---|---|
| SampleBankingApp/Services/AuthService.cs | 32 | Login builds a SELECT statement by interpolating username and hashedPassword directly into the SQL string. | Use a parameterized SqlCommand with AddWithValue for username and password hash. |
| SampleBankingApp/Data/DatabaseHelper.cs | 29 | ExecuteQuery interpolates tableName and whereClause directly into a SELECT statement. | Remove ExecuteQuery and require parameterized queries with validated identifiers. |
| SampleBankingApp/Data/DatabaseHelper.cs | 50 | ExecuteNonQuery accepts a raw sql string and executes it without parameterization. | Replace ExecuteNonQuery with a parameterized overload that takes parameters. |
| SampleBankingApp/Data/DatabaseHelper.cs | 68 | ExecuteQueryWithParams accepts a raw sql string and executes it without validation. | Remove this obsolete helper and use ExecuteQuerySafe with parameters. |
| SampleBankingApp/Services/TransactionService.cs | 47 | Transfer builds an UPDATE statement by interpolating newFromBalance and fromUserId directly into SQL. | Use a parameterized UPDATE with Balance and Id parameters. |
| SampleBankingApp/Services/TransactionService.cs | 48 | Transfer builds an UPDATE statement by interpolating newToBalance and toUserId directly into SQL. | Use a parameterized UPDATE with Balance and Id parameters. |
| SampleBankingApp/Services/TransactionService.cs | 71 | Deposit builds an UPDATE statement by interpolating amount plus interestBonus and userId directly into SQL. | Use a parameterized UPDATE with the computed amount and Id parameters. |
| SampleBankingApp/Services/TransactionService.cs | 90 | RecordTransaction builds an INSERT statement by interpolating fromId, toId, amount, type and description directly into SQL. | Use a parameterized INSERT with parameters for every value including description. |
| SampleBankingApp/Services/UserService.cs | 47 | UpdateUser builds an UPDATE statement by interpolating email, username and id directly into SQL. | Use a parameterized UPDATE with Email, Username and Id parameters. |
| SampleBankingApp/Services/UserService.cs | 61 | DeleteUser builds a DELETE statement by interpolating id directly into SQL. | Use a parameterized DELETE with an Id parameter. |
| SampleBankingApp/Services/UserService.cs | 99 | SearchUsers passes a LIKE clause built by interpolating query into ExecuteQuery. | Use ExecuteQuerySafe with a parameterized LIKE pattern and escape wildcard characters. |
| SampleBankingApp/Data/DatabaseHelper.cs | 16 | The constructor falls back to a hardcoded connection string containing User Id sa and Password Admin1234. | Remove the hardcoded fallback and fail fast when DefaultConnection is missing. |
| SampleBankingApp/appsettings.json | 3 | The production DefaultConnection contains a plaintext sa password committed to source control. | Move the connection string to secure secret storage and rotate the exposed password. |
| SampleBankingApp/appsettings.json | 6 | The Jwt SecretKey is the weak short value mysecretkey committed to source control. | Generate a long random secret and store it in secure secret storage. |
| SampleBankingApp/appsettings.json | 14 | The Email Password EmailPass99 is committed in plaintext to source control. | Move the SMTP password to secure secret storage and rotate the exposed password. |
| SampleBankingApp/Services/AuthService.cs | 17 | AdminBypassPassword hardcodes the backdoor password SuperAdmin2024 in source code. | Remove the hardcoded bypass password and authenticate only through the database. |
| SampleBankingApp/Services/AuthService.cs | 53 | Login returns a SuperAdmin user for username admin with the bypass password without checking IsActive in the database. | Remove the admin bypass branch entirely. |
| SampleBankingApp/Services/AuthService.cs | 61 | HashPasswordMd5 hashes passwords with unsalted MD5 which is broken and fast. | Use PBKDF2 or bcrypt with a per-user salt and sufficient iterations. |
| SampleBankingApp/Services/AuthService.cs | 91 | HashPasswordSha1 hashes passwords with unsalted SHA1 which is broken and fast. | Remove HashPasswordSha1 and use a salted password hashing algorithm. |
| SampleBankingApp/Program.cs | 24 | TokenValidationParameters sets ValidateLifetime to false so expired JWTs are accepted. | Set ValidateLifetime to true. |
| SampleBankingApp/Program.cs | 28 | IssuerSigningKey is built from the weak mysecretkey secret in configuration. | Require a long random signing secret from secure storage and validate its length at startup. |
| SampleBankingApp/Services/AuthService.cs | 70 | GenerateJwtToken signs tokens with the weak Jwt SecretKey from configuration. | Use a long random secret from secure storage and validate its length before signing. |
| SampleBankingApp/Services/AuthService.cs | 84 | GenerateJwtToken issues tokens expiring after 30 days which is excessively long lived. | Reduce token lifetime to a short period and use refresh tokens if needed. |
| SampleBankingApp/Program.cs | 34 | UseDeveloperExceptionPage is called unconditionally and leaks stack traces in production. | Call UseDeveloperExceptionPage only when the environment is Development. |
| SampleBankingApp/Program.cs | 36 | UseHttpsRedirection is commented out so HTTPS is disabled. | Uncomment UseHttpsRedirection and enforce HTTPS. |
| SampleBankingApp/Program.cs | 38 | CORS policy allows any origin, any method and any header. | Restrict CORS to explicit trusted origins, methods and headers. |
| SampleBankingApp/SampleBankingApp.csproj | 8 | DebugSymbols is set to true for all builds including release. | Set DebugSymbols to false for Release builds. |
| SampleBankingApp/SampleBankingApp.csproj | 9 | DebugType is set to full for all builds including release. | Use portable or none DebugType for Release builds. |
| SampleBankingApp/Controllers/UserController.cs | 21 | GetUser requires only authentication and has no ownership or role check for the requested id. | Require the caller to own the resource or hold an admin role. |
| SampleBankingApp/Controllers/UserController.cs | 31 | GetUsers allows any authenticated user to list all users. | Restrict GetUsers to an admin role. |
| SampleBankingApp/Controllers/UserController.cs | 38 | UpdateUser allows any authenticated user to update any user id without an ownership check. | Verify the caller id matches the target id or holds an admin role. |
| SampleBankingApp/Controllers/UserController.cs | 56 | DeleteUser allows any authenticated user to delete any user id without an ownership check. | Verify the caller id matches the target id or holds an admin role. |
| SampleBankingApp/Controllers/UserController.cs | 71 | SearchUsers allows any authenticated user to search all users. | Restrict SearchUsers to an admin role. |
| SampleBankingApp/Controllers/UserController.cs | 78 | GetAuditLog allows any authenticated user to view the audit report. | Restrict GetAuditLog to an admin role. |
| SampleBankingApp/Controllers/TransactionController.cs | 48 | Refund allows any authenticated user to refund any transactionId without an ownership check. | Verify the caller owns the transaction or holds an admin role. |
| SampleBankingApp/Controllers/UserController.cs | 28 | GetUser returns the full User model which includes the Password property. | Return a DTO that excludes Password and other sensitive fields. |
| SampleBankingApp/Controllers/UserController.cs | 35 | GetUsers returns List of User which includes the Password property for every user. | Return a list of DTOs that exclude Password and other sensitive fields. |
| SampleBankingApp/Controllers/UserController.cs | 75 | SearchUsers returns List of User which includes the Password property for every result. | Return a list of DTOs that exclude Password and other sensitive fields. |
| SampleBankingApp/Services/EmailService.cs | 29 | EnableSsl is set to false so SMTP credentials are sent in plaintext. | Enable SSL and use a secure SMTP port. |
| SampleBankingApp/appsettings.json | 3 | TrustServerCertificate is set to True which disables server certificate validation. | Remove TrustServerCertificate and validate the database server certificate. |
| SampleBankingApp/Controllers/UserController.cs | 9 | The class level Authorize attribute has no Roles restriction for admin only operations. | Add Authorize with Roles for admin only actions. |
| SampleBankingApp/Controllers/TransactionController.cs | 11 | The class level Authorize attribute has no Roles restriction for sensitive operations. | Add role and ownership checks on sensitive actions. |

## 2. Logic Errors
| File | Line | Issue | Fix |
|---|---|---|---|
| SampleBankingApp/Services/TransactionService.cs | 25 | Transfer rejects only amount less than 0 so a zero amount transfer is allowed. | Reject amount less than or equal to 0. |
| SampleBankingApp/Services/TransactionService.cs | 42 | Transfer checks fromBalance against amount only and ignores the fee in totalDebit. | Check fromBalance against totalDebit before debiting. |
| SampleBankingApp/Services/TransactionService.cs | 23 | Transfer has no check that fromUserId differs from toUserId. | Reject transfers where fromUserId equals toUserId. |
| SampleBankingApp/Services/TransactionService.cs | 47 | On a self transfer the second UPDATE overwrites the first UPDATE and loses the debit. | Reject self transfers before any balance update. |
| SampleBankingApp/Services/TransactionService.cs | 77 | IsWithinDailyLimit is never called so MaxTransactionsPerDay is never enforced. | Call IsWithinDailyLimit in Transfer and reject when the limit is reached. |
| SampleBankingApp/Services/TransactionService.cs | 36 | Transfer accesses fromUserTable Rows index 0 without checking that the user exists. | Check Rows Count and return Insufficient funds or user not found when empty. |
| SampleBankingApp/Services/TransactionService.cs | 37 | Transfer accesses toUserTable Rows index 0 without checking that the recipient exists. | Check Rows Count and return an error when the recipient is missing. |
| SampleBankingApp/Services/TransactionService.cs | 68 | Deposit applies an interestBonus of 5 percent multiplied by 1 on every deposit. | Apply the intended 1 percent rate or remove the instant bonus and record it separately. |
| SampleBankingApp/Services/TransactionService.cs | 73 | Deposit records amount in RecordTransaction while the balance is increased by amount plus interestBonus. | Record the same total credited to the balance or record the bonus as a separate transaction. |
| SampleBankingApp/Services/TransactionService.cs | 63 | Deposit does not check that the user exists or is active before crediting the balance. | Load the user first and reject when missing or inactive. |
| SampleBankingApp/Services/UserService.cs | 72 | GetUsersPage calculates skip as page multiplied by pageSize instead of page minus 1 multiplied by pageSize. | Calculate skip as page minus 1 multiplied by pageSize. |
| SampleBankingApp/Services/UserService.cs | 68 | GetUsersPage does not validate page less than 1 or pageSize less than 1. | Reject or normalize page and pageSize values below 1. |
| SampleBankingApp/Services/UserService.cs | 70 | GetUsersPage caps pageSize at 50 but has no lower bound check. | Clamp pageSize to a minimum of 1 and a maximum of 50. |
| SampleBankingApp/Services/AuthService.cs | 103 | ValidateToken returns true for any non empty token before any validation runs. | Remove the early return and validate signature, issuer, audience and lifetime. |
| SampleBankingApp/Helpers/StringHelper.cs | 33 | JoinWithSeparator appends the separator after every item including the last item. | Use string Join or append the separator only between items. |
| SampleBankingApp/Helpers/StringHelper.cs | 56 | ObfuscateAccount uses account index from the end by 4 without checking length so short values throw. | Return the input unchanged or mask safely when length is less than or equal to 4. |
| SampleBankingApp/Helpers/StringHelper.cs | 45 | MaskAccountNumber returns short account numbers unmasked when length is less than or equal to 4. | Mask all characters for short account numbers. |
| SampleBankingApp/Services/UserService.cs | 48 | UpdateUser returns true even when ExecuteNonQuery updates zero rows. | Check the rows affected count and return false when no row was updated. |
| SampleBankingApp/Services/UserService.cs | 62 | DeleteUser returns true even when ExecuteNonQuery deletes zero rows. | Check the rows affected count and return false when no row was deleted. |
| SampleBankingApp/Services/TransactionService.cs | 70 | Deposit returns success even when the UPDATE affects zero rows. | Check the rows affected count and return failure when no row was updated. |
| SampleBankingApp/Services/AuthService.cs | 55 | The admin bypass returns Id 0 which does not correspond to a real database user. | Remove the bypass and return only database authenticated users. |
| SampleBankingApp/Services/TransactionService.cs | 23 | Transfer does not validate that fromUserId and toUserId are positive. | Reject non positive user ids before querying. |
| SampleBankingApp/Services/UserService.cs | 99 | SearchUsers treats percent and underscore characters in query as LIKE wildcards. | Escape LIKE wildcards in query before building the pattern. |
| SampleBankingApp/Services/TransactionService.cs | 25 | Transfer uses amount less than 0 while Deposit uses amount less than or equal to 0 for the same concept. | Use a consistent amount less than or equal to 0 check in both methods. |
| SampleBankingApp/Services/UserService.cs | 22 | GetUserById rejects ids greater than 1000000 which may reject valid users. | Remove the arbitrary upper bound or move it to configuration with justification. |
| SampleBankingApp/Services/TransactionService.cs | 90 | RecordTransaction interpolates a null description as an empty string in SQL. | Pass description as a parameter and preserve null values. |

## 3. Error Handling
| File | Line | Issue | Fix |
|---|---|---|---|
| SampleBankingApp/Services/UserService.cs | 105 | SearchUsers catches broad Exception and returns an empty list so callers cannot distinguish no results from an error. | Log the exception and rethrow or return a result type that distinguishes error from empty. |
| SampleBankingApp/Services/EmailService.cs | 75 | SendWelcomeEmail catches broad Exception and only writes to Console so callers believe the email was sent. | Log with ILogger and propagate or return a success flag. |
| SampleBankingApp/Services/TransactionService.cs | 52 | Transfer sends email after database writes so an email failure throws after balances and the transaction record are committed. | Send email after commit in a separate step or queue it and do not fail the transfer on email failure. |
| SampleBankingApp/Services/TransactionService.cs | 47 | Transfer performs two UPDATE statements and an INSERT without a database transaction. | Wrap the balance updates and transaction record in a single SqlTransaction. |
| SampleBankingApp/Services/TransactionService.cs | 70 | Deposit performs an UPDATE and an INSERT without a database transaction. | Wrap the balance update and transaction record in a single SqlTransaction. |
| SampleBankingApp/Data/DatabaseHelper.cs | 28 | ExecuteQuery has no try finally block so an exception during Fill leaves the connection open. | Use using declarations and dispose the connection, command and adapter. |
| SampleBankingApp/Data/DatabaseHelper.cs | 54 | ExecuteNonQuery calls Close only on the success path so an exception skips Close. | Use using declarations or a finally block to close and dispose the connection. |
| SampleBankingApp/Services/AuthService.cs | 34 | Login has no try catch around opening the connection and executing the reader. | Wrap database access in try catch, log the failure and return null or throw a controlled exception. |
| SampleBankingApp/Controllers/UserController.cs | 52 | UpdateUser returns StatusCode 500 with raw ex Message to the HTTP client. | Log the exception and return a generic error message. |
| SampleBankingApp/Controllers/UserController.cs | 48 | UpdateUser returns BadRequest with raw ex Message from ArgumentException. | Return a fixed validation message without internal exception details. |
| SampleBankingApp/Controllers/TransactionController.cs | 56 | Refund catches only NotImplementedException and returns 500 for an unimplemented feature without logging. | Implement RefundTransaction and log unexpected exceptions. |
| SampleBankingApp/Controllers/AuthController.cs | 20 | Login has no try catch so a database or configuration failure becomes an unhandled 500. | Wrap the service call in try catch and return a controlled error response. |
| SampleBankingApp/Controllers/TransactionController.cs | 27 | Transfer calls int Parse on a possibly missing claim without try catch. | Guard the claim for null and return Unauthorized when missing or invalid. |
| SampleBankingApp/Controllers/TransactionController.cs | 41 | Deposit calls int Parse on a possibly missing claim without try catch. | Guard the claim for null and return Unauthorized when missing or invalid. |
| SampleBankingApp/Controllers/UserController.cs | 22 | GetUser does not catch ArgumentException thrown by GetUserById for invalid ids. | Catch ArgumentException and return BadRequest. |
| SampleBankingApp/Controllers/UserController.cs | 32 | GetUsers does not catch exceptions from GetUsersPage for invalid paging values. | Validate paging inputs and catch service exceptions with a controlled response. |
| SampleBankingApp/Services/EmailService.cs | 91 | SendWelcomeEmailHtml calls Send without try catch so SMTP failures become unhandled exceptions. | Wrap Send in try catch and log or propagate a controlled error. |
| SampleBankingApp/Services/EmailService.cs | 24 | The constructor calls int Parse on SmtpPort without handling malformed configuration. | Parse with TryParse and fail fast with a clear configuration error. |
| SampleBankingApp/Services/AuthService.cs | 70 | GenerateJwtToken throws an unhandled exception when Jwt SecretKey is null. | Validate the secret at startup and throw a clear configuration exception. |
| SampleBankingApp/Controllers/AuthController.cs | 19 | Login has no rate limiting or account lockout so brute force attacks are possible. | Add rate limiting and failed attempt lockout for login. |
| SampleBankingApp/Services/AuthService.cs | 28 | Login does not track failed attempts or lock accounts after repeated failures. | Track failed attempts and lock the account after a threshold. |
| SampleBankingApp/Services/TransactionService.cs | 36 | Transfer lets Rows index 0 exceptions propagate as 500 instead of returning a false result. | Check Rows Count and return a false result with a user friendly message. |
| SampleBankingApp/Services/TransactionService.cs | 102 | RefundTransaction throws NotImplementedException in production code. | Implement the refund logic or remove the endpoint until implemented. |
| SampleBankingApp/Program.cs | 34 | UseDeveloperExceptionPage exposes stack traces to clients on unhandled exceptions. | Enable developer exception pages only in Development. |
| SampleBankingApp/Services/EmailService.cs | 56 | SendTransferNotification logs failures with Console WriteLine instead of a logger. | Use ILogger for retry failure logging. |

## 4. Resource Leaks
| File | Line | Issue | Fix |
|---|---|---|---|
| SampleBankingApp/Data/DatabaseHelper.cs | 19 | GetOpenConnection returns an opened SqlConnection and leaves ownership to the caller with no disposal contract. | Return the connection with a using pattern or make callers use using var. |
| SampleBankingApp/Data/DatabaseHelper.cs | 28 | ExecuteQuery creates a connection, command and adapter without using or disposing any of them. | Use using var for connection, command and adapter. |
| SampleBankingApp/Data/DatabaseHelper.cs | 52 | ExecuteNonQuery creates a command without disposing it and closes the connection only on success. | Use using var for connection and command. |
| SampleBankingApp/Services/AuthService.cs | 34 | Login creates a SqlConnection without using or disposing it on any path. | Use using var for the SqlConnection. |
| SampleBankingApp/Services/AuthService.cs | 37 | Login creates a SqlCommand without using or disposing it. | Use using var for the SqlCommand. |
| SampleBankingApp/Services/AuthService.cs | 38 | Login creates a SqlDataReader without using or disposing it. | Use using var for the SqlDataReader. |
| SampleBankingApp/Services/EmailService.cs | 16 | The SmtpClient instance field is never disposed and has no Dispose method on EmailService. | Create SmtpClient per send inside using or implement IDisposable for EmailService. |
| SampleBankingApp/Services/EmailService.cs | 39 | SendTransferNotification creates a MailMessage without disposing it. | Wrap MailMessage in using. |
| SampleBankingApp/Services/EmailService.cs | 69 | SendWelcomeEmail creates a MailMessage without disposing it. | Wrap MailMessage in using. |
| SampleBankingApp/Services/EmailService.cs | 89 | SendWelcomeEmailHtml creates a MailMessage without disposing it. | Wrap MailMessage in using. |
| SampleBankingApp/Data/DatabaseHelper.cs | 44 | ExecuteQuerySafe creates a SqlDataAdapter without disposing it. | Use using var for the SqlDataAdapter. |
| SampleBankingApp/Data/DatabaseHelper.cs | 74 | ExecuteQueryWithParams creates a SqlDataAdapter without disposing it. | Use using var for the SqlDataAdapter. |
| SampleBankingApp/Data/DatabaseHelper.cs | 30 | ExecuteQuery creates a SqlDataAdapter without disposing it. | Use using var for the SqlDataAdapter. |

## 5. Null Reference Risks
| File | Line | Issue | Fix |
|---|---|---|---|
| SampleBankingApp/Program.cs | 28 | Encoding UTF8 GetBytes is called on jwtSecret with a null forgiving operator so a missing config value throws. | Validate jwtSecret for null and length before building TokenValidationParameters. |
| SampleBankingApp/Program.cs | 26 | ValidIssuer is assigned from configuration without a null check. | Validate Jwt Issuer at startup and fail fast when missing. |
| SampleBankingApp/Program.cs | 27 | ValidAudience is assigned from configuration without a null check. | Validate Jwt Audience at startup and fail fast when missing. |
| SampleBankingApp/Services/AuthService.cs | 70 | Encoding UTF8 GetBytes is called on _config Jwt SecretKey with a null forgiving operator. | Validate the secret for null and length before signing. |
| SampleBankingApp/Services/AuthService.cs | 81 | The JwtSecurityToken issuer is assigned from _config Jwt Issuer without a null check. | Validate Jwt Issuer before creating the token. |
| SampleBankingApp/Services/AuthService.cs | 82 | The JwtSecurityToken audience is assigned from _config Jwt Audience without a null check. | Validate Jwt Audience before creating the token. |
| SampleBankingApp/Services/AuthService.cs | 34 | A SqlConnection is created from GetConnectionString without checking for null. | Validate the connection string for null before creating SqlConnection. |
| SampleBankingApp/Services/AuthService.cs | 64 | HashPasswordMd5 calls Encoding UTF8 GetBytes on password without a null check. | Guard password for null and empty before hashing. |
| SampleBankingApp/Services/AuthService.cs | 94 | HashPasswordSha1 calls Encoding UTF8 GetBytes on password without a null check. | Guard password for null and empty before hashing. |
| SampleBankingApp/Controllers/TransactionController.cs | 27 | int Parse is called on userIdClaim with a null forgiving operator when the claim may be missing. | Check the claim for null and return Unauthorized when missing. |
| SampleBankingApp/Controllers/TransactionController.cs | 41 | int Parse is called on userIdClaim with a null forgiving operator when the claim may be missing. | Check the claim for null and return Unauthorized when missing. |
| SampleBankingApp/Services/TransactionService.cs | 36 | fromUserTable Rows index 0 is accessed without checking Rows Count. | Check Rows Count greater than 0 before accessing Rows index 0. |
| SampleBankingApp/Services/TransactionService.cs | 37 | toUserTable Rows index 0 is accessed without checking Rows Count. | Check Rows Count greater than 0 before accessing Rows index 0. |
| SampleBankingApp/Services/TransactionService.cs | 53 | fromUserTable Rows index 0 Email is accessed without checking Rows Count. | Check Rows Count greater than 0 before accessing Email. |
| SampleBankingApp/Services/TransactionService.cs | 55 | toUserTable Rows index 0 Username is accessed without checking Rows Count. | Check Rows Count greater than 0 before accessing Username. |
| SampleBankingApp/Services/TransactionService.cs | 83 | IsWithinDailyLimit accesses table Rows index 0 without checking Rows Count. | Check Rows Count greater than 0 before accessing TxCount. |
| SampleBankingApp/Services/EmailService.cs | 22 | A SmtpClient is created from _config Email SmtpHost without a null check. | Validate SmtpHost at startup and fail fast when missing. |
| SampleBankingApp/Services/EmailService.cs | 26 | NetworkCredential is created from _config Email Username and Password without null checks. | Validate Email Username and Password at startup. |
| SampleBankingApp/Helpers/StringHelper.cs | 13 | IsValidEmail accesses email Length without a null check. | Guard email with IsNullOrEmpty before accessing Length. |
| SampleBankingApp/Helpers/StringHelper.cs | 22 | IsValidUsername accesses username Length without a null check. | Guard username with IsNullOrEmpty before accessing Length. |
| SampleBankingApp/Helpers/StringHelper.cs | 45 | MaskAccountNumber accesses accountNumber Length without a null check. | Guard accountNumber for null before accessing Length. |
| SampleBankingApp/Helpers/StringHelper.cs | 56 | ObfuscateAccount indexes account from the end by 4 without null or length checks. | Guard account for null and length less than 4 before indexing. |
| SampleBankingApp/Helpers/StringHelper.cs | 32 | JoinWithSeparator iterates items without checking items for null. | Guard items for null before iterating. |
| SampleBankingApp/Helpers/StringHelper.cs | 40 | JoinWithSeparatorFixed calls string Join on items without checking items for null. | Guard items for null before calling string Join. |
| SampleBankingApp/Controllers/AuthController.cs | 22 | Login accesses request Username and Password without checking request for null. | Return BadRequest when request is null. |
| SampleBankingApp/Controllers/TransactionController.cs | 29 | Transfer accesses request ToUserId, Amount and Description without checking request for null. | Return BadRequest when request is null. |
| SampleBankingApp/Controllers/TransactionController.cs | 43 | Deposit accesses request Amount without checking request for null. | Return BadRequest when request is null. |
| SampleBankingApp/Controllers/UserController.cs | 43 | UpdateUser accesses request Email and Username without checking request for null. | Return BadRequest when request is null. |
| SampleBankingApp/Services/EmailService.cs | 65 | SendWelcomeEmail calls username ToUpper without a null check. | Guard username for null before calling ToUpper. |
| SampleBankingApp/Data/DatabaseHelper.cs | 41 | ExecuteQuerySafe iterates parameters without checking parameters for null. | Guard parameters for null before iterating. |
| SampleBankingApp/Data/DatabaseHelper.cs | 73 | ExecuteQueryWithParams calls AddRange on parameters without checking parameters for null. | Guard parameters for null before calling AddRange. |
| SampleBankingApp/Services/AuthService.cs | 44 | Login casts reader Username, Email, Role and Balance without checking for DBNull values. | Use GetString and IsDBNull checks when mapping reader values. |
| SampleBankingApp/Services/UserService.cs | 115 | MapRowToUser casts row values to string, decimal and DateTime without checking for DBNull values. | Check IsNull for each column before casting. |
| SampleBankingApp/Services/AuthService.cs | 75 | GenerateJwtToken accesses user Id and Username without checking user for null. | Guard user for null before building claims. |

## 6. Dead Code
| File | Line | Issue | Fix |
|---|---|---|---|
| SampleBankingApp/Data/DatabaseHelper.cs | 59 | TableExists is defined but has no caller in any source file. | Remove TableExists or add a caller that uses it. |
| SampleBankingApp/Data/DatabaseHelper.cs | 68 | ExecuteQueryWithParams is marked Obsolete and has no caller in any source file. | Remove ExecuteQueryWithParams. |
| SampleBankingApp/Helpers/StringHelper.cs | 11 | IsValidEmail is defined but has no caller in any source file. | Remove IsValidEmail or call it from validation logic. |
| SampleBankingApp/Helpers/StringHelper.cs | 20 | IsValidUsername is defined but has no caller in any source file. | Remove IsValidUsername or call it from validation logic. |
| SampleBankingApp/Helpers/StringHelper.cs | 29 | JoinWithSeparator is defined but has no caller in any source file. | Remove JoinWithSeparator. |
| SampleBankingApp/Helpers/StringHelper.cs | 38 | JoinWithSeparatorFixed is defined but has no caller in any source file. | Remove JoinWithSeparatorFixed or use it instead of the broken version. |
| SampleBankingApp/Helpers/StringHelper.cs | 43 | MaskAccountNumber is defined but has no caller in any source file. | Remove MaskAccountNumber or call it when masking account numbers. |
| SampleBankingApp/Helpers/StringHelper.cs | 54 | ObfuscateAccount is defined but has no caller in any source file. | Remove ObfuscateAccount or call it when masking account numbers. |
| SampleBankingApp/Helpers/StringHelper.cs | 59 | ToTitleCase is defined but has no caller in any source file. | Remove ToTitleCase or call it from presentation logic. |
| SampleBankingApp/Helpers/StringHelper.cs | 65 | IsBlank is defined but has no caller in any source file. | Remove IsBlank or replace its uses with IsNullOrWhiteSpace. |
| SampleBankingApp/Services/AuthService.cs | 91 | HashPasswordSha1 is defined but has no caller in any source file. | Remove HashPasswordSha1. |
| SampleBankingApp/Services/AuthService.cs | 98 | ValidateToken is defined but has no caller in any source file. | Remove ValidateToken or call it from authentication logic. |
| SampleBankingApp/Services/EmailService.cs | 63 | SendWelcomeEmail is defined but has no caller in any source file. | Remove SendWelcomeEmail or call it on user registration. |
| SampleBankingApp/Services/EmailService.cs | 86 | SendWelcomeEmailHtml is defined but has no caller in any source file. | Remove SendWelcomeEmailHtml or call it on user registration. |
| SampleBankingApp/Services/TransactionService.cs | 77 | IsWithinDailyLimit is defined but has no caller in any source file. | Call IsWithinDailyLimit from Transfer or remove it. |
| SampleBankingApp/Services/TransactionService.cs | 94 | FormatCurrency is defined but has no caller in any source file. | Remove FormatCurrency or call it when formatting amounts. |
| SampleBankingApp/Services/EmailService.cs | 81 | BuildHtmlTemplate is only called by the dead SendWelcomeEmailHtml so it is effectively unreachable. | Remove BuildHtmlTemplate together with SendWelcomeEmailHtml. |
| SampleBankingApp/Services/AuthService.cs | 105 | ValidateToken contains unreachable code after the unconditional return true on line 103. | Remove the unreachable validation code or remove the early return. |
| SampleBankingApp/Helpers/StringHelper.cs | 29 | JoinWithSeparator and JoinWithSeparatorFixed duplicate the same join operation with one broken and one fixed version. | Keep only JoinWithSeparatorFixed and delete the broken version. |
| SampleBankingApp/Helpers/StringHelper.cs | 43 | MaskAccountNumber and ObfuscateAccount duplicate account masking with different safety behavior. | Keep one masking method and delete the duplicate. |
| SampleBankingApp/Services/AuthService.cs | 61 | HashPasswordMd5 and HashPasswordSha1 duplicate password hashing with different weak algorithms. | Keep one salted hashing method and delete the duplicates. |
| SampleBankingApp/Services/EmailService.cs | 63 | SendWelcomeEmail and SendWelcomeEmailHtml duplicate welcome email sending. | Keep one welcome email method and delete the duplicate. |
| SampleBankingApp/Data/DatabaseHelper.cs | 26 | ExecuteQuery, ExecuteQuerySafe and ExecuteQueryWithParams duplicate query execution logic. | Keep only ExecuteQuerySafe and delete the other two helpers. |
| SampleBankingApp/Services/TransactionService.cs | 102 | RefundTransaction throws NotImplementedException in non stub production code. | Implement RefundTransaction or remove the Refund endpoint. |
| SampleBankingApp/Data/DatabaseHelper.cs | 67 | ExecuteQueryWithParams is marked Obsolete but is still present in the codebase. | Remove the obsolete method. |

## 7. Magic Strings and Numbers
| File | Line | Issue | Fix |
|---|---|---|---|
| SampleBankingApp/Services/TransactionService.cs | 65 | Deposit hardcodes the deposit cap 1000000 inline. | Define a named constant or configuration value for the deposit cap. |
| SampleBankingApp/Services/TransactionService.cs | 68 | Deposit hardcodes the interest rate 0.05m and multiplier 1 inline. | Define a named constant for the interest rate and move it to configuration. |
| SampleBankingApp/Services/TransactionService.cs | 39 | Transfer hardcodes rounding to 2 decimal places inline. | Define a named constant for currency decimal places. |
| SampleBankingApp/Controllers/UserController.cs | 32 | GetUsers hardcodes default page 1 and default pageSize 20 inline. | Define named constants for default page and page size. |
| SampleBankingApp/Services/UserService.cs | 70 | GetUsersPage hardcodes the pageSize cap 50 inline. | Define a named constant for the maximum page size. |
| SampleBankingApp/Services/UserService.cs | 22 | GetUserById hardcodes the id upper bound 1000000 inline. | Define a named constant for the maximum user id. |
| SampleBankingApp/Services/UserService.cs | 42 | UpdateUser hardcodes the id upper bound 1000000 inline. | Use the shared maximum user id constant. |
| SampleBankingApp/Services/UserService.cs | 56 | DeleteUser hardcodes the id upper bound 1000000 inline. | Use the shared maximum user id constant. |
| SampleBankingApp/Helpers/StringHelper.cs | 13 | IsValidEmail hardcodes the maximum email length 254 inline. | Define a named constant for maximum email length. |
| SampleBankingApp/Helpers/StringHelper.cs | 22 | IsValidUsername hardcodes minimum length 3 and maximum length 20 inline. | Define named constants for username length limits. |
| SampleBankingApp/Helpers/StringHelper.cs | 45 | MaskAccountNumber hardcodes 4 visible characters inline. | Define a named constant for visible characters. |
| SampleBankingApp/Helpers/StringHelper.cs | 56 | ObfuscateAccount hardcodes the mask **** and 4 visible characters inline. | Use the shared visible characters constant and mask string. |
| SampleBankingApp/Services/AuthService.cs | 84 | GenerateJwtToken hardcodes token lifetime AddDays 30 inline. | Define a named constant or configuration value for token lifetime. |
| SampleBankingApp/Services/AuthService.cs | 32 | Login hardcodes IsActive equal to 1 inline. | Use a named constant or boolean parameter for active status. |
| SampleBankingApp/Services/EmailService.cs | 24 | The constructor hardcodes the fallback SMTP port 25 as a string inline. | Define a named constant for the default SMTP port. |
| SampleBankingApp/Services/EmailService.cs | 40 | SendTransferNotification hardcodes the from address notifications@company.com inline. | Define a named constant for the sender address. |
| SampleBankingApp/Services/EmailService.cs | 69 | SendWelcomeEmail hardcodes the from address notifications@company.com inline. | Use the shared sender address constant. |
| SampleBankingApp/Services/EmailService.cs | 89 | SendWelcomeEmailHtml hardcodes the from address notifications@company.com inline. | Use the shared sender address constant. |
| SampleBankingApp/Services/EmailService.cs | 67 | SendWelcomeEmail hardcodes the support address support@company.com inline. | Define a named constant for the support address. |
| SampleBankingApp/Data/DatabaseHelper.cs | 15 | DatabaseHelper hardcodes the config key DefaultConnection inline. | Define a named constant for the connection string key. |
| SampleBankingApp/Services/AuthService.cs | 34 | AuthService hardcodes the config key DefaultConnection inline. | Use the shared connection string key constant. |
| SampleBankingApp/Services/AuthService.cs | 70 | GenerateJwtToken hardcodes the config key Jwt SecretKey inline. | Define named constants for JWT configuration keys. |
| SampleBankingApp/Program.cs | 16 | Program hardcodes the config key Jwt SecretKey inline. | Use the shared JWT secret key constant. |
| SampleBankingApp/Program.cs | 26 | Program hardcodes the config key Jwt Issuer inline. | Use the shared JWT issuer key constant. |
| SampleBankingApp/Services/AuthService.cs | 81 | GenerateJwtToken hardcodes the config key Jwt Issuer inline. | Use the shared JWT issuer key constant. |
| SampleBankingApp/Program.cs | 27 | Program hardcodes the config key Jwt Audience inline. | Use the shared JWT audience key constant. |
| SampleBankingApp/Services/AuthService.cs | 82 | GenerateJwtToken hardcodes the config key Jwt Audience inline. | Use the shared JWT audience key constant. |
| SampleBankingApp/Services/EmailService.cs | 22 | The constructor hardcodes the config key Email SmtpHost inline. | Define named constants for email configuration keys. |
| SampleBankingApp/Services/EmailService.cs | 24 | The constructor hardcodes the config key Email SmtpPort inline. | Use the shared email port key constant. |
| SampleBankingApp/Services/EmailService.cs | 26 | The constructor hardcodes the config key Email Username inline. | Use the shared email username key constant. |
| SampleBankingApp/Services/EmailService.cs | 27 | The constructor hardcodes the config key Email Password inline. | Use the shared email password key constant. |
| SampleBankingApp/Services/TransactionService.cs | 90 | RecordTransaction hardcodes the status Completed inline. | Define a named constant for transaction status. |
| SampleBankingApp/Services/TransactionService.cs | 50 | Transfer hardcodes the type literal Transfer inline. | Define a named constant for the transfer type. |
| SampleBankingApp/Services/TransactionService.cs | 73 | Deposit hardcodes the type literal Deposit inline. | Define a named constant for the deposit type. |
| SampleBankingApp/Services/TransactionService.cs | 73 | Deposit hardcodes FromUserId 0 as a sentinel for deposits inline. | Define a named constant for the system user id. |
| SampleBankingApp/Services/AuthService.cs | 53 | Login hardcodes the admin username admin inline. | Remove the hardcoded admin username with the bypass. |
| SampleBankingApp/Services/AuthService.cs | 55 | Login hardcodes the role SuperAdmin inline. | Define a named constant for role names. |
| SampleBankingApp/Services/AuthService.cs | 55 | Login hardcodes Id 0 for the admin bypass user inline. | Remove the hardcoded admin id with the bypass. |
| SampleBankingApp/Services/EmailService.cs | 29 | EnableSsl is hardcoded to false instead of being configurable. | Read EnableSsl from configuration. |
| SampleBankingApp/Data/DatabaseHelper.cs | 16 | The fallback connection string is hardcoded instead of being configuration only. | Remove the hardcoded fallback connection string. |
| SampleBankingApp/Helpers/StringHelper.cs | 16 | IsValidEmail hardcodes the email regex pattern inline. | Define a static readonly Regex for the email pattern. |
| SampleBankingApp/Helpers/StringHelper.cs | 25 | IsValidUsername hardcodes the username regex pattern inline. | Define a static readonly Regex for the username pattern. |

## 8. Anti-patterns and Code Quality
| File | Line | Issue | Fix |
|---|---|---|---|
| SampleBankingApp/Helpers/StringHelper.cs | 31 | JoinWithSeparator concatenates strings inside a loop which is O of n squared. | Use string Join or a StringBuilder. |
| SampleBankingApp/Services/UserService.cs | 87 | GetAuditReport concatenates strings inside a loop which is O of n squared. | Use a StringBuilder or string Join. |
| SampleBankingApp/Helpers/StringHelper.cs | 16 | IsValidEmail creates a new Regex on every call. | Define a static readonly Regex for the email pattern. |
| SampleBankingApp/Helpers/StringHelper.cs | 25 | IsValidUsername creates a new Regex on every call. | Define a static readonly Regex for the username pattern. |
| SampleBankingApp/Services/UserService.cs | 10 | The static List _auditLog is shared mutable state accessed without synchronization. | Use a concurrent collection or instance state with locking. |
| SampleBankingApp/Services/UserService.cs | 11 | The static int _requestCount is shared mutable state incremented without synchronization. | Remove the counter or protect increments with locking or Interlocked. |
| SampleBankingApp/Services/UserService.cs | 45 | UpdateUser adds to the static _auditLog without synchronization. | Protect _auditLog access with a lock or use a concurrent collection. |
| SampleBankingApp/Services/UserService.cs | 64 | DeleteUser adds to the static _auditLog without synchronization. | Protect _auditLog access with a lock or use a concurrent collection. |
| SampleBankingApp/Services/UserService.cs | 25 | GetUserById increments the static _requestCount without synchronization. | Protect _requestCount with Interlocked or remove it. |
| SampleBankingApp/Services/UserService.cs | 59 | DeleteUser increments the static _requestCount without synchronization. | Protect _requestCount with Interlocked or remove it. |
| SampleBankingApp/Helpers/StringHelper.cs | 65 | IsBlank reimplements string IsNullOrWhiteSpace with manual null and Trim checks. | Use string IsNullOrWhiteSpace. |
| SampleBankingApp/Data/DatabaseHelper.cs | 19 | GetOpenConnection leaks resource ownership to callers with no documented disposal contract. | Return connections only through using patterns or remove the helper. |
| SampleBankingApp/Services/UserService.cs | 20 | GetUserById repeats the id less than or equal to 0 and id greater than 1000000 validation block. | Extract a shared ValidateUserId helper and call it from all three methods. |
| SampleBankingApp/Services/UserService.cs | 40 | UpdateUser repeats the id less than or equal to 0 and id greater than 1000000 validation block. | Extract a shared ValidateUserId helper and call it from all three methods. |
| SampleBankingApp/Services/UserService.cs | 54 | DeleteUser repeats the id less than or equal to 0 and id greater than 1000000 validation block. | Extract a shared ValidateUserId helper and call it from all three methods. |
| SampleBankingApp/Services/TransactionService.cs | 28 | Transfer duplicates the same ExecuteQuerySafe call for from user and to user. | Extract a GetUserById helper that returns a typed user. |
| SampleBankingApp/Services/EmailService.cs | 39 | SendTransferNotification duplicates MailMessage creation and Send logic used by other email methods. | Extract a shared SendMail helper. |
| SampleBankingApp/Services/EmailService.cs | 69 | SendWelcomeEmail duplicates MailMessage creation and Send logic used by other email methods. | Extract a shared SendMail helper. |
| SampleBankingApp/Services/EmailService.cs | 89 | SendWelcomeEmailHtml duplicates MailMessage creation and Send logic used by other email methods. | Extract a shared SendMail helper. |
| SampleBankingApp/Services/AuthService.cs | 42 | Login duplicates row to User mapping that already exists in UserService MapRowToUser. | Use a shared user mapper instead of duplicating the mapping. |
| SampleBankingApp/Services/AuthService.cs | 28 | Login carries hashing, SQL building, database access, row mapping and admin bypass responsibilities. | Split Login into HashPassword, QueryUser, MapUser and bypass removal helpers. |
| SampleBankingApp/Services/TransactionService.cs | 23 | Transfer carries validation, fetching users, fee calculation, balance updates, recording and email responsibilities. | Split Transfer into Validate, FetchUsers, CalculateFee, UpdateBalances, Record and Notify helpers. |
| SampleBankingApp/Services/TransactionService.cs | 63 | Deposit carries validation, interest calculation, balance update and recording responsibilities. | Split Deposit into Validate, CalculateInterest, UpdateBalance and Record helpers. |
| SampleBankingApp/Services/AuthService.cs | 68 | GenerateJwtToken carries key creation, claim building and token creation responsibilities. | Split GenerateJwtToken into CreateSigningCredentials, BuildClaims and CreateToken helpers. |
| SampleBankingApp/Services/EmailService.cs | 34 | SendTransferNotification carries body building, message creation and retry loop responsibilities. | Split SendTransferNotification into BuildBody, CreateMessage and SendWithRetry helpers. |
| SampleBankingApp/Services/UserService.cs | 11 | The static _requestCount is incremented but never read anywhere. | Remove _requestCount or use it for a real purpose. |
| SampleBankingApp/Services/EmailService.cs | 56 | SendTransferNotification logs with Console WriteLine instead of ILogger. | Inject ILogger and log retry failures. |
| SampleBankingApp/Services/EmailService.cs | 77 | SendWelcomeEmail logs with Console WriteLine instead of ILogger. | Inject ILogger and log welcome email failures. |
| SampleBankingApp/Services/EmailService.cs | 16 | The shared SmtpClient instance field is not thread safe for concurrent sends. | Create a new SmtpClient per send inside using. |
| SampleBankingApp/Data/DatabaseHelper.cs | 42 | ExecuteQuerySafe uses AddWithValue which infers types and can cause implicit conversion issues. | Use explicit SqlParameter with SqlDbType. |
| SampleBankingApp/Helpers/StringHelper.cs | 62 | ToTitleCase depends on CurrentCulture which makes results culture dependent. | Use an invariant culture or a specified culture. |

## 9. Configuration Issues
| File | Line | Issue | Fix |
|---|---|---|---|
| SampleBankingApp/Program.cs | 34 | UseDeveloperExceptionPage is called unconditionally instead of only in Development. | Guard UseDeveloperExceptionPage with IsDevelopment. |
| SampleBankingApp/Program.cs | 24 | ValidateLifetime is set to false on JWT validation. | Set ValidateLifetime to true. |
| SampleBankingApp/Program.cs | 36 | UseHttpsRedirection is commented out. | Uncomment UseHttpsRedirection. |
| SampleBankingApp/Program.cs | 38 | CORS allows any origin, any method and any header. | Restrict CORS to explicit trusted origins and methods. |
| SampleBankingApp/appsettings.json | 18 | Logging Default level is set to Debug for production. | Set Default logging to Warning or Information for production. |
| SampleBankingApp/appsettings.json | 19 | Logging Microsoft level is set to Debug for production. | Set Microsoft logging to Warning for production. |
| SampleBankingApp/appsettings.json | 20 | Logging System level is set to Debug for production. | Set System logging to Warning for production. |
| SampleBankingApp/SampleBankingApp.csproj | 14 | System Data SqlClient version 4.8.6 is deprecated and outdated. | Migrate to Microsoft Data SqlClient. |
| SampleBankingApp/SampleBankingApp.csproj | 15 | Newtonsoft Json version 12.0.3 is outdated and vulnerable. | Upgrade to 13.0.3 or migrate to System Text Json. |
| SampleBankingApp/SampleBankingApp.csproj | 16 | System IdentityModel Tokens Jwt version 7.0.0 is outdated for net8.0. | Upgrade to the 8.x version matching net8.0. |
| SampleBankingApp/SampleBankingApp.csproj | 8 | DebugSymbols is true for all configurations including Release. | Disable DebugSymbols for Release. |
| SampleBankingApp/SampleBankingApp.csproj | 7 | TreatWarningsAsErrors is false so warnings can ship unnoticed. | Set TreatWarningsAsErrors to true. |
| SampleBankingApp/appsettings.json | 23 | AllowedHosts is set to star which allows any host. | Restrict AllowedHosts to explicit production hosts. |
| SampleBankingApp/appsettings.json | 3 | TrustServerCertificate is True in production configuration. | Remove TrustServerCertificate and validate certificates. |
| SampleBankingApp/appsettings.json | 1 | No appsettings Production json exists in the file list and production secrets and Debug logging are in the shared appsettings json. | Add appsettings Production json and move secrets to secure storage. |
| SampleBankingApp/Program.cs | 16 | The JWT secret is read without validating presence or minimum length at startup. | Validate the secret length at startup and fail fast when invalid. |
| SampleBankingApp/Data/DatabaseHelper.cs | 16 | A hardcoded fallback connection string bypasses environment configuration. | Remove the fallback and require configuration. |
| SampleBankingApp/Services/EmailService.cs | 29 | EnableSsl is hardcoded to false instead of being environment configurable. | Read EnableSsl from configuration. |

## 10. Missing Unit Tests
| File | Line | Issue | Fix |
|---|---|---|---|
| SampleBankingApp/Services/AuthService.cs | 28 | No test project exists and Login valid and invalid credential flows are untested. | Add tests for valid login, wrong password, inactive user and missing user. |
| SampleBankingApp/Services/AuthService.cs | 32 | Login SQL injection via username is untested. | Add a test with a malicious username containing quote and OR clauses. |
| SampleBankingApp/Services/AuthService.cs | 53 | The admin bypass behavior is untested and should be removed. | Add a test proving admin bypass credentials do not authenticate. |
| SampleBankingApp/Services/AuthService.cs | 68 | GenerateJwtToken claims and expiry are untested. | Add tests verifying NameIdentifier, Name, Role claims and expiry. |
| SampleBankingApp/Services/AuthService.cs | 98 | ValidateToken accepting any non empty token is untested. | Add tests for valid, expired, malformed and empty tokens. |
| SampleBankingApp/Services/TransactionService.cs | 23 | Transfer with amount zero and negative amounts is untested. | Add boundary tests for amount zero, negative and positive values. |
| SampleBankingApp/Services/TransactionService.cs | 42 | Transfer when balance covers amount but not amount plus fee is untested. | Add a test where balance is between amount and totalDebit and expect failure. |
| SampleBankingApp/Services/TransactionService.cs | 23 | Transfer to self is untested. | Add a test where fromUserId equals toUserId and expect rejection. |
| SampleBankingApp/Services/TransactionService.cs | 39 | Transfer fee calculation and rounding at 1.5 percent is untested. | Add tests for fee rounding on amounts that produce fractional cents. |
| SampleBankingApp/Services/TransactionService.cs | 36 | Transfer with a non existent from or to user is untested. | Add tests for missing from user and missing to user. |
| SampleBankingApp/Services/TransactionService.cs | 77 | IsWithinDailyLimit boundary at 9, 10 and 11 transactions is untested. | Add tests for counts below, at and above MaxTransactionsPerDay. |
| SampleBankingApp/Services/TransactionService.cs | 63 | Deposit boundary amounts zero, negative, 1000000 and above 1000000 are untested. | Add boundary tests for deposit amounts. |
| SampleBankingApp/Services/TransactionService.cs | 68 | Deposit interest bonus calculation is untested. | Add a test verifying the credited amount matches the intended interest rate. |
| SampleBankingApp/Services/TransactionService.cs | 99 | RefundTransaction throwing NotImplementedException is untested. | Add tests for the expected refund behavior once implemented. |
| SampleBankingApp/Services/UserService.cs | 68 | GetUsersPage page 1 skip calculation is untested. | Add a test proving page 1 returns the first pageSize rows. |
| SampleBankingApp/Services/UserService.cs | 68 | GetUsersPage with page zero, negative page and pageSize zero or above 50 is untested. | Add boundary tests for page and pageSize values. |
| SampleBankingApp/Services/UserService.cs | 18 | GetUserById with id zero, negative, 1000000 and above 1000000 is untested. | Add boundary tests for user id validation. |
| SampleBankingApp/Services/UserService.cs | 38 | UpdateUser with SQL injection in email and username is untested. | Add tests with malicious email and username values. |
| SampleBankingApp/Services/UserService.cs | 52 | DeleteUser with a non existent id returning true is untested. | Add a test proving deletion of a missing user reports failure. |
| SampleBankingApp/Services/UserService.cs | 95 | SearchUsers distinguishing no results from database errors is untested. | Add tests for empty results, wildcard input and database failure. |
| SampleBankingApp/Helpers/StringHelper.cs | 11 | IsValidEmail with null, empty, 254 and 255 length values is untested. | Add boundary tests for email length and format. |
| SampleBankingApp/Helpers/StringHelper.cs | 20 | IsValidUsername with null, length 2, 3, 20 and 21 is untested. | Add boundary tests for username length and characters. |
| SampleBankingApp/Helpers/StringHelper.cs | 29 | JoinWithSeparator trailing separator behavior is untested. | Add tests for empty, single and multiple items. |
| SampleBankingApp/Helpers/StringHelper.cs | 54 | ObfuscateAccount with length less than 4 is untested. | Add tests for short, length 4 and longer account numbers. |
| SampleBankingApp/Controllers/AuthController.cs | 20 | Login with a null request body is untested. | Add a controller test for null LoginRequest. |
| SampleBankingApp/Controllers/TransactionController.cs | 27 | Transfer with a missing NameIdentifier claim is untested. | Add a controller test for a missing claim. |
| SampleBankingApp/Controllers/UserController.cs | 38 | UpdateUser ownership enforcement is untested. | Add tests proving a non owner cannot update another user. |
| SampleBankingApp/Services/EmailService.cs | 34 | SendTransferNotification retry behavior up to 3 attempts is untested. | Add tests for success, transient SmtpException and persistent failure. |