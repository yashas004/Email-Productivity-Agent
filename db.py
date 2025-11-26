import sqlite3
import json
from typing import List, Dict, Any

DB_PATH = "email_agent.db"

def initialize_db(path: str = DB_PATH):
    conn = sqlite3.connect(path)
    cur = conn.cursor()
    cur.execute('''
    CREATE TABLE IF NOT EXISTS emails (
        id TEXT PRIMARY KEY,
        sender TEXT,
        subject TEXT,
        timestamp TEXT,
        body TEXT,
        category TEXT,
        actions_json TEXT,
        draft_json TEXT
    )
    ''')
    cur.execute('''
    CREATE TABLE IF NOT EXISTS prompts (
        name TEXT PRIMARY KEY,
        content TEXT
    )
    ''')
    conn.commit()
    conn.close()

def load_mock_inbox(file_path: str, db_path: str = DB_PATH):
    initialize_db(db_path)
    with open(file_path, 'r', encoding='utf-8') as f:
        emails = json.load(f)
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    for e in emails:
        cur.execute('''INSERT OR REPLACE INTO emails (id, sender, subject, timestamp, body, category, actions_json, draft_json)
                       VALUES (?, ?, ?, ?, ?, ?, ?, ?)''',
                    (e.get('id'), e.get('sender'), e.get('subject'), e.get('timestamp'), e.get('body'), None, None, None))
    conn.commit()
    conn.close()

def save_prompt(name: str, content: str, db_path: str = DB_PATH):
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.execute('INSERT OR REPLACE INTO prompts (name, content) VALUES (?, ?)', (name, content))
    conn.commit()
    conn.close()

def load_prompts(db_path: str = DB_PATH) -> Dict[str, str]:
    initialize_db(db_path)
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.execute('SELECT name, content FROM prompts')
    rows = cur.fetchall()
    conn.close()
    return {r[0]: r[1] for r in rows}

def get_email(email_id: str, db_path: str = DB_PATH) -> Dict[str, Any]:
    """Return a single email by id, with parsed actions and draft."""
    initialize_db(db_path)
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.execute('SELECT id, sender, subject, timestamp, body, category, actions_json, draft_json FROM emails WHERE id = ?', (email_id,))
    r = cur.fetchone()
    conn.close()
    if not r:
        return {}
    return {
        'id': r[0], 'sender': r[1], 'subject': r[2], 'timestamp': r[3], 'body': r[4],
        'category': r[5], 'actions': json.loads(r[6]) if r[6] else [], 'draft': json.loads(r[7]) if r[7] else None
    }

def save_draft(email_id: str, draft: Dict[str, Any], db_path: str = DB_PATH):
    """Save or update the draft_json column for an email."""
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.execute('UPDATE emails SET draft_json = ? WHERE id = ?', (json.dumps(draft), email_id))
    conn.commit()
    conn.close()

def export_drafts(export_path: str = 'drafts_export.json', db_path: str = DB_PATH):
    """Export all emails that have drafts to a JSON file."""
    emails = get_emails(db_path)
    drafts = [ { 'id': e['id'], 'sender': e['sender'], 'subject': e['subject'], 'draft': e.get('draft')} for e in emails if e.get('draft') ]
    with open(export_path, 'w', encoding='utf-8') as f:
        json.dump(drafts, f, indent=2)
    return export_path

def get_emails(db_path: str = DB_PATH) -> List[Dict[str, Any]]:
    initialize_db(db_path)
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.execute('SELECT id, sender, subject, timestamp, body, category, actions_json, draft_json FROM emails ORDER BY timestamp DESC')
    rows = cur.fetchall()
    conn.close()
    result = []
    for r in rows:
        result.append({
            'id': r[0], 'sender': r[1], 'subject': r[2], 'timestamp': r[3], 'body': r[4],
            'category': r[5], 'actions': json.loads(r[6]) if r[6] else [], 'draft': json.loads(r[7]) if r[7] else None
        })
    return result

def save_processed(email_id: str, category: str, actions: List[Dict[str, str]], draft: Dict[str, Any], db_path: str = DB_PATH):
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.execute('UPDATE emails SET category = ?, actions_json = ?, draft_json = ? WHERE id = ?',
                (category, json.dumps(actions), json.dumps(draft), email_id))
    conn.commit()
    conn.close()
