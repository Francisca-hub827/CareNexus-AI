import sqlite3,hashlib,secrets,os,time
from contextlib import contextmanager
from app.config import STORAGE
@contextmanager
def db():
 c=sqlite3.connect(STORAGE/'workspace.db');c.row_factory=sqlite3.Row
 try: yield c; c.commit()
 finally: c.close()
def password(p,salt=None):
 salt=salt or secrets.token_hex(16);return salt+':'+hashlib.pbkdf2_hmac('sha256',p.encode(),salt.encode(),240000).hex()
def valid(p,h): return secrets.compare_digest(password(p,h.split(':')[0]),h)
def init():
 with db() as c:
  c.executescript('''CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY,email TEXT UNIQUE,name TEXT,role TEXT,password TEXT);CREATE TABLE IF NOT EXISTS sessions(token TEXT PRIMARY KEY,user_id INTEGER,expires INTEGER);CREATE TABLE IF NOT EXISTS events(id INTEGER PRIMARY KEY,user_id INTEGER,title TEXT,date TEXT,time TEXT,kind TEXT,notes TEXT);CREATE TABLE IF NOT EXISTS chats(id INTEGER PRIMARY KEY,user_id INTEGER,thread TEXT,question TEXT,response TEXT,created TEXT,saved INTEGER DEFAULT 0);CREATE TABLE IF NOT EXISTS tasks(id INTEGER PRIMARY KEY,user_id INTEGER,title TEXT,done INTEGER DEFAULT 0);CREATE TABLE IF NOT EXISTS feedback(id INTEGER PRIMARY KEY,user_id INTEGER,rating INTEGER,comment TEXT);CREATE TABLE IF NOT EXISTS readiness(user_id INTEGER,item TEXT,checked INTEGER,PRIMARY KEY(user_id,item));''')
  if 'scope' not in [x['name'] for x in c.execute('PRAGMA table_info(events)')]:c.execute("ALTER TABLE events ADD COLUMN scope TEXT NOT NULL DEFAULT 'personal'")
  staff_accounts = [
    ('Victoria', 'admin', 'ADMIN_PASSWORD'),
    ('Sylvia', 'operations', 'OPERATIONS_PASSWORD'),
    ('Precious', 'worker', 'HEALTH_WORKER_PASSWORD')
  ]

  for name, role, password_key in staff_accounts:
    staff_password = os.getenv(password_key)

    if not staff_password:
      raise RuntimeError(f'{password_key} is not configured')

    email = role + '@carenexus.demo'

    existing = c.execute(
      'SELECT id, password FROM users WHERE email=?',
      (email,)
    ).fetchone()

    if existing:
      c.execute(
        'UPDATE users SET name=?, role=?, password=? WHERE email=?',
        (name, role, password(staff_password), email)
      )
      c.execute(
        'DELETE FROM sessions WHERE user_id=?',
        (existing['id'],)
      )
    else:
      c.execute(
        'INSERT INTO users(email,name,role,password) VALUES(?,?,?,?)',
        (email, name, role, password(staff_password))
      )

def login(email,p):
 with db() as c:
  u=c.execute('SELECT * FROM users WHERE email=?',(email.lower(),)).fetchone()
  if not u or not valid(p,u['password']): return None
  t=secrets.token_urlsafe(32); c.execute('INSERT INTO sessions VALUES(?,?,?)',(hashlib.sha256(t.encode()).hexdigest(),u['id'],int(time.time())+86400));return t,public(u)
def public(u): return {k:u[k] for k in ['id','email','name','role']}
def session(t):
 if not t:return None
 with db() as c:
  u=c.execute('SELECT users.* FROM sessions JOIN users ON users.id=sessions.user_id WHERE token=? AND expires>?',(hashlib.sha256(t.encode()).hexdigest(),int(time.time()))).fetchone();return public(u) if u else None
def logout(t):
 with db() as c:c.execute('DELETE FROM sessions WHERE token=?',(hashlib.sha256(t.encode()).hexdigest(),))
