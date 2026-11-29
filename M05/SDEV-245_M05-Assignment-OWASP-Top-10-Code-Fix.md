SDEV-245 | M05

# Module 5: Assignment - OWASP Top 10 Code Fix
*Due: Mon Nov 30, 2026, by: 10:59pm*

## Broken Access Control

1.

```
app.get('/profile/:userId', (req, res) => {
    User.findById(req.params.userId, (err, user) => {
        if (err) return res.status(500).send(err);
        res.json(user);
    });
});
```

2.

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



