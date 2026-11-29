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
        return res.status(401).json({ message: 'Authentication required' });
    }
    next();
}
app.get('/profile/:userId', requireAuth, async (req, res) => {
    const id = req.params.userId;
    if (!/^[a-f0-9]{24}$/i.test(id)) return res.sendStatus(400);
    if (id.toLowerCase() !== String(req.session.userId).toLowerCase()) {
        return res.sendStatus(403);
    }
    try {
        const user = await User.findById(req.session.userId)
            .select('_id username email').lean();
        if (!user) return res.sendStatus(404);
        res.set('Cache-Control', 'no-store');
        return res.json({ id: user._id, username: user.username, email: user.email });
    } catch (err) {
        console.error('Profile retrieval failed', err);
        return res.sendStatus(500);
    }
});
```
*Authentication and ownership checks prevent horizontal privilege escalation. ID validation, field allowlisting, generic errors and cache controls reduce additional exposure. This assumes a securely configured, server-managed session*.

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
*Restrict access to owners and explicitly authorized administrators; remove the administrator exception if it is not required. Typed IDs, existence checks and explicit serialization limit errors and disclosure.*



---


## 2.

```
@app.route('/account/<user_id>')
def get_account(user_id):
    user = db.query(User).filter_by(id=user_id).first()
    return jsonify(user.to_dict())
```

## Cryptographic Failures

3.

```
public String hashPassword(String password) throws NoSuchAlgorithmException {
    MessageDigest md = MessageDigest.getInstance("MD5");
    md.update(password.getBytes());
    byte[] digest = md.digest();
    return DatatypeConverter.printHexBinary(digest);
}
```

4.

```
import hashlib
def hash_password(password):
    return hashlib.sha1(password.encode()).hexdigest()
```

## Injection

5.
```
String username = request.getParameter("username");
String query = "SELECT * FROM users WHERE username = '" + username + "'";
Statement stmt = connection.createStatement();
ResultSet rs = stmt.executeQuery(query);
```

6.
```
app.get('/user', (req, res) => {
    // Directly trusting query parameters can lead to NoSQL injection
    db.collection('users').findOne({ username: req.query.username }, (err, user) => {
        if (err) throw err;
        res.json(user);
    });
});
```

## Insecure Design

7.
```
@app.route('/reset-password', methods=['POST'])
def reset_password():
    email = request.form['email']
    new_password = request.form['new_password']
    user = User.query.filter_by(email=email).first()
    user.password = new_password
    db.session.commit()
    return 'Password reset'
```

## Software and Data Integrity Failures

8.
```
<script src="https://cdn.example.com/lib.js"></script>
Server-Side Request Forgery
```

9.
```
url = input("Enter URL: ")
response = requests.get(url)
print(response.text)
```

## Identification and Authentication Failures

10.
```
if (inputPassword.equals(user.getPassword())) { 
    // Login success
}
```



