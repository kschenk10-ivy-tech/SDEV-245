
SDEV-245 | M05

# Module 5: Assignment - OWASP Top 10 Code Fix
*Due: Mon Nov 30, 2026, by: 10:59pm*

### Broken Access Control

## 1.

**Original Code**

```javascript
app.get('/profile/:userId', (req, res) => {
    User.findById(req.params.userId, (err, user) => {
        if (err) return res.status(500).send(err);
        res.json(user);
    });
});
```

> **Security Flaws** 
Missing authentication and object-level authorization (CWE-306, CWE-639) permit unauthorized profile access. Unrestricted serialization and raw errors may disclose sensitive information (CWE-200, CWE-209). Malformed IDs may trigger database errors.


### **Fix**
```javascript
function requireAuth(req, res, next) {
    if (!req.session?.userId) {
        return res.status(401).json({
            message: 'Authentication required'
        });
    }
    next();
}
app.get('/profile/:userId', requireAuth, async (req, res) => {
    res.set('Cache-Control', 'no-store');
    try {
        const requestedId = req.params.userId;
        const authenticatedId = String(req.session.userId);
        if (!/^[a-fA-F0-9]{24}$/.test(requestedId)) {
            return res.status(400).json({
                message: 'Invalid user ID'
            });
        }
        if (authenticatedId !== requestedId.toLowerCase()) {
            return res.status(403).json({
                message: 'Access denied'
            });
        }
        const user = await User.findById(authenticatedId)
            .select('_id username email')
            .lean();
        if (!user) {
            return res.status(404).json({
                message: 'User not found'
            });
        }
        return res.status(200).json({
            id: user._id,
            username: user.username,
            email: user.email
        });
    } catch (err) {
        console.error('Profile retrieval failed:', err.message);
        return res.status(500).json({
            message: 'Internal server error'
        });
    }
});
```

*Authentication and ownership checks prevent horizontal privilege escalation. ID validation, field allowlisting, generic errors and cache controls reduce additional exposure. Assuming a securely configured, server-managed session. Authentication and ownership checks prevent horizontal privilege escalation. ID validation, field allowlisting, generic errors and cache controls reduce additional exposure. Assumes a securely configured, server-managed session.*

### **Why the fix works**

-   Authentication middleware rejects unauthenticated requests.
    
-   Authorization checks ensure users can only access their own profiles.
    
-   Regular expression validation rejects malformed MongoDB identifiers.
    
-   Explicit field selection prevents unnecessary sensitive information from being retrieved and returned.
    
-   Generic error responses prevent internal details from being exposed.
    
-   `Cache-Control: no-store` prevents compliant caches from storing sensitive profile responses.


## 2.

```python
@app.route('/account/<user_id>')
def get_account(user_id):
    user = db.query(User).filter_by(id=user_id).first()
    return jsonify(user.to_dict())
```

> **Security Flaws** 
Missing authentication and ownership checks (CWE-306, CWE-639) allow account enumeration and unauthorized disclosure. Full serialization may expose confidential fields; nonexistent users cause an exception. Predictable IDs facilitate enumeration but are not inherently insecure.

### **Fix**

```python
from flask import jsonify, abort
from flask_login import login_required, current_user

@app.route('/account/<int:user_id>')
@login_required
def get_account(user_id):
    if current_user.id != user_id and not current_user.is_admin:
        abort(403)
    user = db.session.get(User, user_id)
    if user is None:
        abort(404)
    response = jsonify(id=user.id, username=user.username, email=user.email)
    response.headers['Cache-Control'] = 'no-store'
    return response
```
*Restrict access to owners and explicitly authorized administrators; remove the administrator exception if it is not required. Typed IDs, existence checks and explicit serialization limit errors and disclosure. The `int` route converter rejects non-numeric input but still accepts zero and negative integers; the existence check handles those. Assumes the `User` model exposes an `is_admin` attribute.*

### **Why the fix works**

The `@login_required` decorator ensures authentication, while the authorization condition restricts access to account owners and authorized administrators. The integer route converter rejects non-numeric identifiers, the existence check prevents null-reference exceptions, and explicit serialization limits the information returned.

---


## Cryptographic Failures

### 3.

```java
public String hashPassword(String password) throws NoSuchAlgorithmException {
    MessageDigest md = MessageDigest.getInstance("MD5");
    md.update(password.getBytes());
    byte[] digest = md.digest();
    return DatatypeConverter.printHexBinary(digest);
}
```
> **Security Flaws** 

Identical passwords generate identical hashes, facilitating precomputed lookup attacks and revealing password reuse. Calling `getBytes()` without a specified character encoding can produce inconsistent results across environments.

### **Fix**

```java
import java.security.SecureRandom;
import java.security.GeneralSecurityException;
import java.security.spec.KeySpec;
import java.util.HexFormat;
import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;
public class PasswordHasher {
    private static final int ITERATIONS = 600_000;
    private static final int KEY_LENGTH_BITS = 256;
    private static final SecureRandom RANDOM = new SecureRandom();
    public static String hashPassword(String password)
            throws GeneralSecurityException {
        byte[] salt = new byte[16];
        RANDOM.nextBytes(salt);
        byte[] passwordBytes =
password.getBytes(java.nio.charset.StandardCharsets.UTF_8);
        byte[] hash = pbkdf2HmacSha256(
            passwordBytes, salt, ITERATIONS, KEY_LENGTH_BITS / 8);
        HexFormat hex = HexFormat.of();
        return "pbkdf2-sha256:" + ITERATIONS + ":"
            + hex.formatHex(salt) + ":"
            + hex.formatHex(hash);
    }
    private static byte[] pbkdf2HmacSha256(
            byte[] password,
            byte[] salt,
            int iterations,
            int keyLengthBytes) throws GeneralSecurityException {
        Mac mac = Mac.getInstance("HmacSHA256");
        mac.init(new SecretKeySpec(password, "HmacSHA256"));
        int hLen = mac.getMacLength();
        int blocks = (keyLengthBytes + hLen - 1) / hLen;
        byte[] derived = new byte[blocks * hLen];
        for (int i = 1; i <= blocks; i++) {
            mac.update(salt);
            mac.update(new byte[] {
                (byte) (i >>> 24), (byte) (i >>> 16),
                (byte) (i >>> 8),  (byte) i
            });
            byte[] u = mac.doFinal();
            byte[] t = u.clone();
            for (int j = 1; j < iterations; j++) {
                u = mac.doFinal(u);
                for (int k = 0; k < t.length; k++) {
                    t[k] ^= u[k];
                }
            }
            System.arraycopy(t, 0, derived, (i - 1) * hLen, hLen);
        }
        byte[] result = new byte[keyLengthBytes];
        System.arraycopy(derived, 0, result, 0, keyLengthBytes);
        return result;
    }
}
```

### **Why the fix works**

- PBKDF2 is a password-based key derivation function that deliberately increases the computational cost of password guessing. A cryptographically secure, randomly generated 128-bit salt ensures that identical passwords normally produce different hashes.

- The password is processed as UTF-8 bytes rather than `char[]`, avoiding the 8-bit truncation that `PBEKeySpec` applies to non-ASCII input. Storing the algorithm, iteration count, salt, and derived hash together allows the application to upgrade its hashing configuration over time.


4.

```python
import hashlib
def hash_password(password):
    return hashlib.sha1(password.encode()).hexdigest()
```

> **Security Flaws** 

Missing salt (CWE-759): The same password always produces the same hash, regardless of which user owns the password. Unlike encryption, hashing is intended to be a one-way operation. Attackers can still recover weak passwords by hashing potential passwords and comparing the results against stolen hashes. If attackers obtain the password database, they can test password guesses without interacting with the application or encountering its login rate limits. SHA-1 is also fast and vulnerable to GPU-accelerated cracking.


### **Fix**

Use Argon2id through the `argon2-cffi` library.

```bash
pip install argon2-cffi
```

```python
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError, InvalidHashError
ph = PasswordHasher(
    time_cost=2,
    memory_cost=19456,
    parallelism=1,
    hash_len=32,
    salt_len=16
)
def hash_password(password):
    return ph.hash(password)
def verify_password(password, stored_hash):
    try:
        return ph.verify(stored_hash, password)
    except VerifyMismatchError:
        return False
    except InvalidHashError:
        return False
```
### **Why the fix works**

Argon2id is specifically designed for secure password storage. It imposes both computational and memory costs, making large-scale password cracking more expensive.

The library automatically generates a cryptographically secure random salt and includes the algorithm, salt, configuration parameters, and resulting hash in the stored value. Distinguishing `VerifyMismatchError` from `InvalidHashError` allows malformed stored hashes to be logged and investigated without conflating them with ordinary failed logins.



## Injection

### 5.

```java
String username = request.getParameter("username");
String query = "SELECT * FROM users WHERE username = '" + username + "'";
Statement stmt = connection.createStatement();
ResultSet rs = stmt.executeQuery(query);
```
> **Security Flaws** 

Untrusted user input is directly concatenated into an SQL statement. The database may interpret portions of that input as executable SQL syntax rather than ordinary data. Characters such as quotation marks can change the structure and meaning of the SQL statement.


**Fix**
```java
String username = request.getParameter("username");
if (username == null ||
    !username.matches("[a-zA-Z0-9_]{1,50}")) {
    response.sendError(400, "Invalid username");
    return;
}
String query =
    "SELECT id, username FROM users WHERE username = ?";
try (PreparedStatement stmt =
        connection.prepareStatement(query)) {
    stmt.setString(1, username);
    try (ResultSet rs = stmt.executeQuery()) {
        while (rs.next()) {
            int id = rs.getInt("id");
            String name = rs.getString("username");
        }
    }
} catch (SQLException e) {
    logger.error("Database query failed", e);
    response.sendError(500, "Internal server error");
}
```

### **Why the fix works**

- The `PreparedStatement` separates the SQL command from user-supplied data. The database treats the bound username as a parameter instead of executable SQL syntax.

- Input validation provides an additional layer of protection, explicit column selection minimizes data exposure, and try-with-resources automatically closes database resources.

- Parameterized queries are the primary defense against SQL injection. Input validation and manually escaping special characters should not be relied upon as substitutes.



### 6.

```javascript
app.get('/user', (req, res) => {
    db.collection('users').findOne({ username: req.query.username }, (err, user) => {
        if (err) throw err;
        res.json(user);
    });
});
```

**Security Flaws**
- The endpoint does not determine whether the requester is permitted to access the requested user information.Throwing an error inside an asynchronous callback could cause an uncaught exception and potentially terminate the application process.
- Sensitive data exposure: Returning the complete MongoDB document could disclose password hashes, tokens, and confidential attribute


**Fix**
```javascript
app.get('/user', requireAuth, async (req, res) => {
    try {
        const username = req.query.username;
        if (
            typeof username !== 'string' ||
            !/^[a-zA-Z0-9_]{1,50}$/.test(username)
        ) {
            return res.status(400).json({
                message: 'Invalid username'
            });
        }
        const user = await db.collection('users').findOne(
            {
                username: { $eq: username }
            },
            {
                projection: {
                    _id: 1,
                    username: 1
                }
            }
        );

        if (!user) {
            return res.status(404).json({
                message: 'User not found'
            });
        }
        res.set('Cache-Control', 'no-store');
        return res.status(200).json({
            id: user._id,
            username: user.username
        });
    } catch (err) {
        console.error('User lookup failed:', err.message);
        return res.status(500).json({
            message: 'Internal server error'
        });
    }
});
```

### **Why the fix works**

-   The `typeof` check prevents objects and arrays from entering the database query as usernames.
    
-   The regular expression enforces the expected username format.
    
-   The explicitly defined `$eq` operator ensures that the validated string is used for an equality comparison.
    
-   Authentication middleware prevents anonymous access.
    
-   MongoDB projection limits which database fields are retrieved.
    
-   Structured exception handling prevents database errors from being disclosed to clients.



## Insecure Design

### 7.

```python
@app.route('/reset-password', methods=['POST'])
def reset_password():
    email = request.form['email']
    new_password = request.form['new_password']
    user = User.query.filter_by(email=email).first()
    user.password = new_password
    db.session.commit()
    return 'Password reset'
```
> **Security Flaws** 
The application allows password changes based solely on an email address without verifying the requester's identity. Anyone who knows another user's email address could potentially reset that user's password. The application does not generate a secure, unpredictable, time-limited password reset token.

**Fix**

```python
import secrets
import hashlib
from datetime import datetime, timedelta, timezone
from flask import request, jsonify
from sqlalchemy import update
from werkzeug.security import generate_password_hash
def hash_reset_token(token):
    return hashlib.sha256(token.encode("utf-8")).hexdigest()
def utcnow_naive():
    # Match naive UTC datetime columns in the database.
    return datetime.now(timezone.utc).replace(tzinfo=None)
@app.route("/request-password-reset", methods=["POST"])
@limiter.limit("5 per minute")
def request_password_reset():
    email = request.form.get("email", "").strip()
    user = User.query.filter_by(email=email).first()
    if user:
        token = secrets.token_urlsafe(32)
        user.reset_token_hash = hash_reset_token(token)
        user.reset_expires = utcnow_naive() + timedelta(minutes=15)
        db.session.commit()
        send_reset_email(user.email, token)
    return jsonify({
        "message": (
            "If the account exists, a password "
            "reset link will be sent."
        )
    }), 200
@app.route("/reset-password", methods=["POST"])
@limiter.limit("5 per minute")
def reset_password():
    token = request.form.get("token", "")
    new_password = request.form.get("new_password", "")
    if not token or len(token) > 128:
        return jsonify({
            "message": "Invalid reset token"
        }), 400
    if not 15 <= len(new_password) <= 128:
        return jsonify({
            "message": "Password does not meet requirements"
        }), 400
    token_hash = hash_reset_token(token)
    user = (
        User.query
        .filter(
            User.reset_token_hash == token_hash,
            User.reset_expires > utcnow_naive()
        )
        .first()
    )
    if user is None:
        db.session.rollback()
        return jsonify({
            "message": "Invalid or expired reset token"
        }), 400
    user_id = user.id
    db.session.rollback()
    password_hash = generate_password_hash(
        new_password,
        method="scrypt:32768:8:3"
    )
    statement = (
        update(User)
        .where(
            User.id == user_id,
            User.reset_token_hash == token_hash,
            User.reset_expires > utcnow_naive()
        )
        .values(
            password_hash=password_hash,
            reset_token_hash=None,
            reset_expires=None,
            session_version=User.session_version + 1
        )
    )

    result = db.session.execute(statement)
    if result.rowcount != 1:
        db.session.rollback()
        return jsonify({
            "message": "Invalid or expired reset token"
        }), 400
    db.session.commit()
    return jsonify({
        "message": "Password successfully reset"
    }), 200
```

### **Why the fix works**

- The reset token establishes that the requester has access to the registered email account. The token is generated using a cryptographically secure random number generator, expires after 15 minutes, and becomes invalid after successful use.

- Only the token's SHA-256 hash is stored in the database. Unlike human-made passwords, these randomly generated, high-entropy tokens do not require a deliberately slow password hashing algorithm.

- Generic reset-request responses reduce account enumeration, rate limiting helps prevent abuse, and the new password is securely hashed before being stored.



## Software and Data Integrity Failures

### 8.

```html
<script src="https://cdn.example.com/lib.js"></script>
Server-Side Request Forgery
```
> **Security Flaws** 
The browser does not verify that the downloaded JavaScript file matches the expected, trusted version. The application executes externally hosted code without independently validating its contents. If the content delivery network (CDN), dependency publisher, or distribution process is compromised, malicious JavaScript could be distributed to the application's users.


**Fix**

```html
<script
    src="https://cdn.example.com/lib/1.2.3/lib.min.js"
    integrity="sha384-REPLACE_WITH_ACTUAL_BASE64_HASH"
    crossorigin="anonymous">
</script>
```
The actual SHA-384 integrity hash can be generated from a trusted, verified copy of the JavaScript file using OpenSSL:

```bash
printf 'sha384-'
openssl dgst -sha384 -binary lib.min.js | openssl base64 -A
echo
```

### **Why the fix works**
- SRI instructs the browser to calculate the cryptographic hash of the downloaded file and compare it with the expected hash specified by the developer. If the hashes do not match, the browser refuses to execute the script.

- Version pinning helps prevent unexpected dependency changes, while CSP restricts which sources are permitted to deliver executable scripts.


### 9.
```python
url = input("Enter URL: ")
response = requests.get(url)
print(response.text)
```
> **Security Flaws** 
If the URL is controlled by an untrusted user and the code executes on a server, the attacker can influence which network resources the server accesses.

**Fix**
```python
import requests
ALLOWED_ENDPOINTS = {
    'weather': 'https://api.example.com/weather',
    'news': 'https://api.example.com/news'
}
MAX_RESPONSE_SIZE = 1024 * 1024  # 1 MiB
def fetch_resource(resource):
    url = ALLOWED_ENDPOINTS.get(resource)
    if url is None:
        raise ValueError('Resource is not allowed')
    with requests.Session() as session:
        session.trust_env = False
        with session.get(
            url,
            timeout=(3, 5),
            allow_redirects=False,
            stream=True,
            verify=True
        ) as response:
            if 300 <= response.status_code < 400:
                raise ValueError('Redirects are not allowed')
            response.raise_for_status()
            data = bytearray()
            for chunk in response.iter_content(chunk_size=8192):
                if len(data) + len(chunk) > MAX_RESPONSE_SIZE:
                    raise ValueError('Response is too large')
                data.extend(chunk)
            return data.decode('utf-8', errors='replace')
try:
    resource = input('Enter resource (weather or news): ')
    print(fetch_resource(resource))
except (ValueError, requests.RequestException):
    print('Unable to retrieve the requested resource')
```


### **Why the fix works**

-   **Destination allowlisting:** Users cannot supply arbitrary destinations because the application selects URLs from trusted server-side configuration.
    
-   **HTTPS enforcement:** All configured endpoints use HTTPS.
    
-   **Certificate verification:** TLS certificate verification remains enabled.
    
-   **Redirect prevention:** Approved services cannot redirect the application to an unauthorized destination.
    
-   **Connection and read timeouts:** Network operations cannot wait indefinitely for individual connection or read operations.
    
-   **Response size limits:** Streaming and size checks reduce the risk of excessive memory consumption.
    
-   **Safe error handling:** Network failures do not expose unnecessary internal information.


## Identification and Authentication Failures

### 10.

```java
if (inputPassword.equals(user.getPassword())) { 
}
```

> **Security Flaws** 
The code does not use a password hashing algorithm.

**Fix**
```java
import org.springframework.security.crypto.bcrypt.BCryptPasswordEncoder;
import org.springframework.security.crypto.password.PasswordEncoder;
public class AuthenticationService {
    private static final PasswordEncoder ENCODER =
        new BCryptPasswordEncoder(12);
    private static final String DUMMY_HASH =
        ENCODER.encode("dummy-password-not-used-for-login");
    public static String hashPassword(String password) {
        return ENCODER.encode(password);
    }
    public static boolean authenticate(
            String inputPassword,
            User user) {
        if (inputPassword == null) {
            return false;
        }
        if (inputPassword.getBytes(
                java.nio.charset.StandardCharsets.UTF_8
            ).length > 72) {
            return false;
        }
        String storedHash =
            user != null && user.getPasswordHash() != null
                ? user.getPasswordHash()
                : DUMMY_HASH;
        boolean passwordMatches =
            ENCODER.matches(inputPassword, storedHash);
        return user != null
            && user.getPasswordHash() != null
            && passwordMatches;
    }
}
```

### **Why the fix works**

- The bcrypt algorithm automatically generates random salts and introduces an adjustable computational cost. The application stores the resulting password hash instead of the original plaintext password.

- The `matches()` method securely verifies the submitted password against the stored hash without requiring the original password to be retrieved.

- A dummy hash is used when the account does not exist, so the verification work is comparable whether or not the account is registered, reducing timing-based account enumeration. Generic error messages at the caller further reduce enumeration opportunities.