from flask import Flask, jsonify, request
from dotenv import load_dotenv
import os
import psycopg2

load_dotenv()

app = Flask(__name__)

PORT = int(os.environ.get('PORT', 3000))

def get_db_connection():
    conn = psycopg2.connect(
        host=os.environ.get('DB_HOST'),
        port=os.environ.get('DB_PORT'),
        dbname=os.environ.get('DB_NAME'),
        user=os.environ.get('DB_USER'),
        password=os.environ.get('DB_PASSWORD')
    )
    return conn

def init_db():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute('''
        CREATE TABLE IF NOT EXISTS notes (
            id SERIAL PRIMARY KEY,
            title VARCHAR(255) NOT NULL,
            content TEXT,
            created_at TIMESTAMP DEFAULT NOW()
        )
    ''')
    conn.commit()
    cur.close()
    conn.close()

@app.route('/health')
def health():
    return jsonify({'status': 'ok'}), 200

@app.route('/ready')
def ready():
    try:
        conn = get_db_connection()
        conn.close()
        return jsonify({'status': 'ready'}), 200
    except Exception as e:
        return jsonify({'status': 'not ready', 'error': str(e)}), 500

@app.route('/notes', methods=['GET'])
def get_notes():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute('SELECT id, title, content, created_at FROM notes ORDER BY created_at DESC')
    rows = cur.fetchall()
    cur.close()
    conn.close()

    notes = []
    for row in rows:
        notes.append({
            'id': row[0],
            'title': row[1],
            'content': row[2],
            'created_at': str(row[3])
        })

    return jsonify({'notes': notes}), 200

@app.route('/notes', methods=['POST'])
def create_note():
    data = request.get_json()
    title = data.get('title')
    content = data.get('content')

    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute(
        'INSERT INTO notes (title, content) VALUES (%s, %s) RETURNING id',
        (title, content)
    )
    new_id = cur.fetchone()[0]
    conn.commit()
    cur.close()
    conn.close()

    return jsonify({'id': new_id, 'title': title, 'content': content}), 201

if __name__ == '__main__':
    init_db()
    app.run(host='0.0.0.0', port=PORT)