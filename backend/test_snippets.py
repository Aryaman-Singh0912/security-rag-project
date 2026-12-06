SNIPPETS = [
    {"expected": "sql-injection", "code": """
app.get('/user', (req, res) => {
  db.query(`SELECT * FROM users WHERE name = '${req.query.name}'`, (err, rows) => res.json(rows));
});
"""},
    {"expected": "xss", "code": """
@app.route('/greet')
def greet():
    name = request.args.get('name')
    return '<h1>Welcome ' + name + '</h1>'
"""},
    {"expected": "command-injection", "code": """
def lookup(domain):
    os.system('nslookup ' + domain)
"""},
    {"expected": "hardcoded-secrets", "code": """
STRIPE_SECRET = 'my-super-secret-key-12345'
DB_PASSWORD = 'admin123'
conn = connect(host='db.example.com', password=DB_PASSWORD)
"""},
    {"expected": "plaintext-passwords", "code": """
def register(username, password):
    hashed = hashlib.md5(password.encode()).hexdigest()
    db.save_user(username, hashed)
"""},
    {"expected": "path-traversal", "code": """
app.get('/download', (req, res) => {
  res.sendFile(path.join(__dirname, 'files', req.query.file));
});
"""},
    {"expected": "broken-access-control-idor", "code": """
@app.get('/orders/{order_id}')
def get_order(order_id: int, user=Depends(get_current_user)):
    return db.query('SELECT * FROM orders WHERE id = ?', (order_id,))
"""},
    {"expected": "eval-injection", "code": """
expr = request.form['expr']
result = eval(expr)
return str(result)
"""},
    {"expected": "unsafe-deserialization", "code": """
@app.post('/load')
def load_profile():
    return pickle.loads(base64.b64decode(request.form['data']))
"""},
    {"expected": "ssrf", "code": """
url = request.args.get('url')
page = requests.get(url).text
return page
"""},
]