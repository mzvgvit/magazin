from flask import Flask, request, jsonify, session, redirect, url_for
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3
import os

app = Flask(__name__)
app.secret_key = 'your-secret-key-here'  # Замените на случайную строку


# Инициализация базы данных
def init_db():
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            email TEXT UNIQUE,
            password_hash TEXT,
            is_admin BOOLEAN DEFAULT FALSE
        )
    ''')
    # Добавляем администратора по умолчанию
    c.execute('SELECT * FROM users WHERE email = ?', ('admin@myshop.ru',))
    if not c.fetchone():
        admin_hash = generate_password_hash('admin')
        c.execute('INSERT INTO users (name, email, password_hash, is_admin) VALUES (?, ?, ?, 1)',
                   ('Администратор', 'admin@myshop.ru', admin_hash))
    conn.commit()
    conn.close()

@app.route('/')
def index():
    return open('index.html').read()

@app.route('/api/login', methods=['POST'])
def login():
    data = request.get_json()
    email = data.get('email')
    password = data.get('password')

    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    c.execute('SELECT * FROM users WHERE email = ?', (email,))
    user = c.fetchone()
    conn.close()

    if user and check_password_hash(user[3], password):
        session['user_id'] = user[0]
        session['is_admin'] = bool(user[4])
        return jsonify({'success': True, 'is_admin': bool(user[4])})
    return jsonify({'success': False, 'error': 'Неверные учётные данные'})

@app.route('/api/register', methods=['POST'])
def register():
    data = request.get_json()
    name = data.get('name')
    email = data.get('email')
    password = data.get('password')
    consent = data.get('consent')

    if not consent:
        return jsonify({'success': False, 'error': 'Необходимо дать согласие на обработку персональных данных'})

    password_hash = generate_password_hash(password)

    try:
        conn = sqlite3.connect('users.db')
        c = conn.cursor()
        c.execute('INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)',
                   (name, email, password_hash))
        conn.commit()
        conn.close()
        return jsonify({'success': True})
    except sqlite3.IntegrityError:
        return jsonify({'success': False, 'error': 'Пользователь с таким email уже существует'})

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('index'))
    return open('dashboard.html').read()

if __name__ == '__main__':
    init_db()
    app.run(debug=True)
