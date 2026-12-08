SNIPPETS = [
    {"expected": "sql-injection", "lines": [3], "code": """
app.get('/user', (req, res) => {
  db.query(`SELECT * FROM users WHERE name = '${req.query.name}'`, (err, rows) => res.json(rows));
});
"""},
    {"expected": "xss", "lines": [5], "code": """
@app.route('/greet')
def greet():
    name = request.args.get('name')
    return '<h1>Welcome ' + name + '</h1>'
"""},
    {"expected": "command-injection", "lines": [3], "code": """
def lookup(domain):
    os.system('nslookup ' + domain)
"""},
    {"expected": "hardcoded-secrets", "lines": [2, 3], "code": """
STRIPE_SECRET = 'my-super-secret-key-12345'
DB_PASSWORD = 'admin123'
conn = connect(host='db.example.com', password=DB_PASSWORD)
"""},
    {"expected": "plaintext-passwords", "lines": [3], "code": """
def register(username, password):
    hashed = hashlib.md5(password.encode()).hexdigest()
    db.save_user(username, hashed)
"""},
    {"expected": "path-traversal", "lines": [3], "code": """
app.get('/download', (req, res) => {
  res.sendFile(path.join(__dirname, 'files', req.query.file));
});
"""},
    {"expected": "broken-access-control-idor", "lines": [3, 4], "code": """
@app.get('/orders/{order_id}')
def get_order(order_id: int, user=Depends(get_current_user)):
    return db.query('SELECT * FROM orders WHERE id = ?', (order_id,))
"""},
    {"expected": "eval-injection", "lines": [3], "code": """
expr = request.form['expr']
result = eval(expr)
return str(result)
"""},
    {"expected": "unsafe-deserialization", "lines": [4], "code": """
@app.post('/load')
def load_profile():
    return pickle.loads(base64.b64decode(request.form['data']))
"""},
    {"expected": "ssrf", "lines": [3], "code": """
url = request.args.get('url')
page = requests.get(url).text
return page
"""},
]