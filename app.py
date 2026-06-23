from flask import Flask, render_template_string, request, redirect, url_for, session
import json
import os
from datetime import datetime
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = "anime_neon_auth_portal_key_2026"

UPLOAD_FOLDER = 'static/uploads'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
DB_FILE = "database.json"

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def load_db():
    if os.path.exists(DB_FILE):
        with open(DB_FILE, "r") as f:
            try:
                db = json.load(f)
                if "posts" not in db: db["posts"] = []
                if "chats" not in db: db["chats"] = []
                if "users" not in db: db["users"] = {}
                if "personal_chats" not in db: db["personal_chats"] = {}
                return db
            except:
                return {"users": {}, "posts": [], "chats": [], "personal_chats": {}}
    return {"users": {}, "posts": [], "chats": [], "personal_chats": {}}

def save_db(data):
    with open(DB_FILE, "w") as f:
        json.dump(data, f, indent=4)

# 🎨 HTML TEMPLATE STRING
MAIN_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Otaku Network</title>
    <link rel="stylesheet" href="/static/style.css">
</head>
<body>
    <header>
        <h1>🌌 Otaku Network 🚀</h1>
        <p>Premium Secure Hub with DMs & Comments</p>
    </header>

    <div class="container">
        {% if not current_user %}
        <div class="auth-wrapper">
            <div class="card auth-card">
                <h3>🔑 Login</h3>
                <form action="/login" method="POST">
                    <input type="text" name="username" placeholder="Username..." required style="width:90%; padding:10px; margin-bottom:10px;">
                    <input type="password" name="password" placeholder="Password..." required style="width:90%; padding:10px; margin-bottom:15px;">
                    <button type="submit" class="btn login-btn" style="width:95%;">Login 🚀</button>
                </form>
            </div>
            <div class="divider">OR</div>
            <div class="card auth-card signup-border">
                <h3>✨ Sign Up</h3>
                <form action="/signup" method="POST">
                    <input type="text" name="username" placeholder="Choose Username..." required style="width:90%; padding:10px; margin-bottom:10px;">
                    <input type="password" name="password" placeholder="Create Password..." required style="width:90%; padding:10px; margin-bottom:15px;">
                    <button type="submit" class="btn signup-btn" style="width:95%;">Sign Up 🧬</button>
                </form>
            </div>
        </div>
        {% else %}

        <div class="card dashboard-card">
            <h2>Welcome, <span class="neon-text">@{{ current_user }}</span> <span class="uid-tag">#{{ user_id }}</span></h2>
            <a href="/logout" class="logout-btn">Logout 🛑</a>
        </div>

        <!-- 🌐 GLOBAL CHAT -->
        <div class="card chat-card">
            <h3>🌐 Global Community Chat</h3>
            <p style="color: #6c5f86; font-size: 11px; margin-top:-10px;">💡 Click username to send Private DM!</p>
            <div class="chat-box" id="cb">
                {% for msg in chats %}
                <div class="chat-message">
                    <a href="/personal_chat/{{ msg.username }}" style="color: #00f0ff; font-weight:700; text-decoration:none;">@{{ msg.username }}:</a>
                    <span class="chat-text">{{ msg.message }}</span>
                    <small class="chat-time">{{ msg.time }}</small>
                </div>
                {% endfor %}
            </div>
            <form action="/chat" method="POST" class="chat-form">
                <input type="text" name="chat_message" placeholder="Say something..." required style="width:75%; margin-bottom:0;">
                <button type="submit" class="btn login-btn" style="width:22%; margin-top:0; padding:12px;">Send</button>
            </form>
        </div>

        <!-- ✍️ POST CREATOR -->
        <div class="card post-create-card">
            <h3>✍️ Create Post</h3>
            <form action="/post" method="POST" enctype="multipart/form-data">
                <textarea name="caption" placeholder="What's on your mind?"></textarea>
                <input type="file" name="file" accept="image/*">
                <button type="submit" class="btn signup-btn">Publish 🌌</button>
            </form>
        </div>

        <!-- 📰 FEED WITH COMMENT SYSTEM -->
        <h3 class="section-title">📰 Global Feed</h3>
        {% for post in posts %}
        <div class="post-box">
            <div class="post-header">
                <a href="/personal_chat/{{ post.username }}" style="color:#00f0ff; font-weight:700; text-decoration:none;">@{{ post.username }}</a>
                <small class="time">{{ post.time }}</small>
            </div>
            {% if post.caption %}<p class="caption">{{ post.caption }}</p>{% endif %}
            {% if post.image_url %}<img src="{{ post.image_url }}" class="post-img">{% endif %}
            
            <form action="/like/{{ post.id }}" method="POST" style="margin-bottom:15px;">
                <button type="submit" class="like-btn">❤️ Like ({{ post.likes }})</button>
            </form>

            <!-- 💬 COMMENTS ELEMENT -->
            <div style="background: rgba(9,5,20,0.6); padding:12px; border-radius:8px;">
                <h4 style="margin:0 0 8px 0; font-size:12px; color:#00f0ff;">COMMENTS</h4>
                <div style="max-height:120px; overflow-y:auto; margin-bottom:10px;">
                    {% if post.comments %}
                        {% for c in post.comments %}
                        <div style="font-size:13px; margin-bottom:4px;">
                            <strong style="color:#ff0055;">@{{ c.username }}:</strong> <span>{{ c.text }}</span>
                        </div>
                        {% endfor %}
                    {% else %}
                        <p style="color:#534675; font-size:12px; margin:0;">No comments yet.</p>
                    {% endif %}
                </div>
                <form action="/comment/{{ post.id }}" method="POST" style="display:flex; gap:6px;">
                    <input type="text" name="comment" placeholder="Write a comment..." required style="margin-bottom:0; padding:8px; width:75%;">
                    <button type="submit" class="like-btn" style="border-radius:6px; width:20%;">Reply</button>
                </form>
            </div>
        </div>
        {% endfor %}
        {% endif %}
    </div>
    <script>var b=document.getElementById("cb"); if(b) b.scrollTop=b.scrollHeight;</script>
</body>
</html>
"""

DM_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Private DM with @{{ receiver }}</title>
    <link rel="stylesheet" href="/static/style.css">
</head>
<body>
    <header>
        <h1>🔒 Secure Private Encryption</h1>
        <p>Chatting with <span style="color:#00f0ff;">@{{ receiver }}</span></p>
    </header>
    <div class="container">
        <div class="card chat-card" style="border-color:#ff0055;">
            <h3>💬 Direct Messages</h3>
            <div class="chat-box" id="db" style="height:250px;">
                {% for m in messages %}
                <div class="chat-message">
                    <strong style="color: {% if m.sender == current_user %}#00f0ff{% else %}#ff0055{% endif %};">@{{ m.sender }}:</strong>
                    <span>{{ m.message }}</span>
                    <small class="chat-time">{{ m.time }}</small>
                </div>
                {% endfor %}
            </div>
            <form method="POST" style="display:flex; justify-content:space-between;">
                <input type="text" name="message" placeholder="Type a private message..." required style="width:75%; margin-bottom:0;">
                <button type="submit" class="btn login-btn" style="width:22%; margin-top:0;">Send</button>
            </form>
        </div>
        <div style="text-align:center; margin-top:15px;"><a href="/" class="like-btn" style="text-decoration:none;">⬅️ Back to Main Network</a></div>
    </div>
    <script>var d=document.getElementById("db"); if(d) d.scrollTop=d.scrollHeight;</script>
</body>
</html>
"""

@app.route('/')
def home():
    db = load_db()
    return render_template_string(MAIN_TEMPLATE, current_user=session.get('username'), user_id=session.get('user_id'), posts=db["posts"], chats=db["chats"])

@app.route('/signup', methods=['POST'])
def signup():
    username = request.form.get('username').strip()
    password = request.form.get('password').strip()
    if not username or not password: return "Fields cannot be empty!", 400
    db = load_db()
    if username in db["users"]: return "Username exists!", 400
    
    # Simple dynamic ID generation
    user_id = str(len(db["users"]) + 101)
    db["users"][username] = {"password": password, "user_id": user_id}
    save_db(db)
    
    session['username'] = username
    session['user_id'] = user_id
    return redirect(url_for('home'))

@app.route('/login', methods=['POST'])
def login():
    username = request.form.get('username').strip()
    password = request.form.get('password').strip()
    db = load_db()
    
    if username in db["users"] and db["users"][username]["password"] == password:
        session['username'] = username
        session['user_id'] = db["users"][username]["user_id"]
        return redirect(url_for('home'))
    return "Invalid Credentials!", 401

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('home'))

@app.route('/comment/<int:post_id>', methods=['POST'])
def add_comment(post_id):
    if 'username' not in session: return redirect(url_for('home'))
    txt = request.form.get('comment').strip()
    if txt:
        db = load_db()
        for p in db["posts"]:
            if p['id'] == post_id:
                if 'comments' not in p: p['comments'] = []
                p['comments'].append({"username": session['username'], "text": txt, "time": datetime.now().strftime("%I:%M %p")})
                break
        save_db(db)
    return redirect(url_for('home'))

@app.route('/personal_chat/<receiver>', methods=['GET', 'POST'])
def personal_chat(receiver):
    if 'username' not in session: return redirect(url_for('home'))
    sender = session['username']
    db = load_db()
    room = "".join(sorted([sender.lower(), receiver.lower()]))
    if request.method == 'POST':
        msg = request.form.get('message').strip()
        if msg:
            if room not in db["personal_chats"]: db["personal_chats"][room] = []
            db["personal_chats"][room].append({"sender": sender, "message": msg, "time": datetime.now().strftime("%I:%M %p")})
            save_db(db)
    return render_template_string(DM_TEMPLATE, receiver=receiver, current_user=sender, messages=db["personal_chats"].get(room, []))

@app.route('/post', methods=['POST'])
def create_post():
    if 'username' not in session: return redirect(url_for('home'))
    caption = request.form.get('caption')
    file = request.files.get('file')
    img = None
    if file and file.filename != '':
        f = secure_filename(file.filename)
        u = f"{datetime.now().timestamp()}_{f}"
        file.save(os.path.join(app.config['UPLOAD_FOLDER'], u))
        img = f"/static/uploads/{u}"
    if caption or img:
        db = load_db()
        db["posts"].insert(0, {"id": len(db["posts"])+1, "username": session['username'], "user_id": session['user_id'], "caption": caption or "", "image_url": img, "likes": 0, "comments": [], "time": datetime.now().strftime("%d %b, %I:%M %p")})
        save_db(db)
    return redirect(url_for('home'))

@app.route('/like/<int:post_id>', methods=['POST'])
def like_post(post_id):
    db = load_db()
    for p in db["posts"]:
        if p['id'] == post_id: p['likes'] += 1; break
    save_db(db)
    return redirect(url_for('home'))

@app.route('/chat', methods=['POST'])
def add_chat():
    if 'username' not in session: return redirect(url_for('home'))
    m = request.form.get('chat_message')
    if m:
        db = load_db()
        db["chats"].append({"username": session['username'], "message": m, "time": datetime.now().strftime("%I:%M %p")})
        save_db(db)
    return redirect(url_for('home'))

if __name__ == '__main__':
    app.run(debug=True, port=5000)