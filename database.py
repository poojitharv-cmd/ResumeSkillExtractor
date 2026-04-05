import sqlite3
import json

def init_db():
    """Initialize the SQLite database with the resumes table."""
    conn = sqlite3.connect('resumes.db')
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS resumes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT,
            phone TEXT,
            skills TEXT,
            experience TEXT,
            education TEXT,
            filename TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

def save_resume(data, filename):
    """Save extracted resume data to the database."""
    conn = sqlite3.connect('resumes.db')
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO resumes (name, email, phone, skills, experience, education, filename)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', (
        data.get('name', ''),
        data.get('email', ''),
        data.get('phone', ''),
        json.dumps(data.get('skills', [])),
        json.dumps(data.get('experience', [])),
        json.dumps(data.get('education', [])),
        filename
    ))
    conn.commit()
    resume_id = cursor.lastrowid
    conn.close()
    return resume_id

def get_all_resumes():
    """Retrieve all resumes from the database."""
    conn = sqlite3.connect('resumes.db')
    cursor = conn.cursor()
    cursor.execute('SELECT id, name, skills, created_at, filename FROM resumes ORDER BY created_at DESC')
    rows = cursor.fetchall()
    conn.close()
    
    resumes = []
    for row in rows:
        resumes.append({
            'id': row[0],
            'name': row[1],
            'skills': json.loads(row[2]) if row[2] else [],
            'created_at': row[3],
            'filename': row[4]
        })
    return resumes

def get_resume_by_id(resume_id):
    """Retrieve a specific resume by ID."""
    conn = sqlite3.connect('resumes.db')
    cursor = conn.cursor()
    cursor.execute('SELECT name, email, phone, skills, experience, education, filename, created_at FROM resumes WHERE id = ?', (resume_id,))
    row = cursor.fetchone()
    conn.close()
    
    if row:
        return {
            'name': row[0],
            'email': row[1],
            'phone': row[2],
            'skills': json.loads(row[3]) if row[3] else [],
            'experience': json.loads(row[4]) if row[4] else [],
            'education': json.loads(row[5]) if row[5] else [],
            'filename': row[6],
            'created_at': row[7]
        }
    return None
