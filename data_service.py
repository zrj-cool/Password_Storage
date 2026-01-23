import sqlite3
import os
import sys
from typing import List, Dict, Optional
from security_engine import SecurityEngine


def get_app_dir():
    """获取应用程序目录，支持打包后的exe"""
    if getattr(sys, 'frozen', False):
        return os.path.dirname(os.path.abspath(sys.executable))
    else:
        return os.path.dirname(os.path.abspath(__file__))


class DataService:
    def __init__(self, db_path: str = None, security_engine: SecurityEngine = None):
        if db_path is None:
            db_path = os.path.join(get_app_dir(), 'secrets.db')
        self.db_path = db_path
        self.security_engine = security_engine
        self._init_database()

    def _get_connection(self):
        return sqlite3.connect(self.db_path)

    def _init_database(self):
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS categories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL,
                color TEXT DEFAULT '#3b82f6'
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS accounts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                site_name TEXT NOT NULL,
                username TEXT NOT NULL,
                password TEXT NOT NULL,
                notes TEXT,
                category_id INTEGER,
                sort_order INTEGER DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (category_id) REFERENCES categories(id)
            )
        ''')
        
        # 检查是否需要迁移（添加 sort_order 字段）
        cursor.execute("PRAGMA table_info(accounts)")
        columns = [column[1] for column in cursor.fetchall()]
        if 'sort_order' not in columns:
            cursor.execute('ALTER TABLE accounts ADD COLUMN sort_order INTEGER DEFAULT 0')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS master_password (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                hash TEXT NOT NULL
            )
        ''')
        
        conn.commit()
        conn.close()

    def set_master_password(self, password: str):
        import hashlib
        conn = self._get_connection()
        cursor = conn.cursor()
        password_hash = hashlib.sha256(password.encode()).hexdigest()
        cursor.execute('INSERT OR REPLACE INTO master_password (id, hash) VALUES (1, ?)', (password_hash,))
        conn.commit()
        conn.close()

    def verify_master_password(self, password: str) -> bool:
        import hashlib
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT hash FROM master_password WHERE id = 1')
        result = cursor.fetchone()
        conn.close()
        if result is None:
            return False
        password_hash = hashlib.sha256(password.encode()).hexdigest()
        return password_hash == result[0]

    def has_master_password(self) -> bool:
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT COUNT(*) FROM master_password')
        count = cursor.fetchone()[0]
        conn.close()
        return count > 0

    def add_category(self, name: str, color: str = '#3b82f6') -> int:
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute('INSERT INTO categories (name, color) VALUES (?, ?)', (name, color))
        conn.commit()
        category_id = cursor.lastrowid
        conn.close()
        return category_id

    def get_categories(self) -> List[Dict]:
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT id, name, color FROM categories ORDER BY id')
        rows = cursor.fetchall()
        conn.close()
        return [{'id': row[0], 'name': row[1], 'color': row[2]} for row in rows]

    def delete_category(self, category_id: int):
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute('DELETE FROM categories WHERE id = ?', (category_id,))
        cursor.execute('UPDATE accounts SET category_id = NULL WHERE category_id = ?', (category_id,))
        conn.commit()
        conn.close()

    def add_account(self, site_name: str, username: str, password: str, notes: str = '', category_id: int = None) -> int:
        encrypted_password = self.security_engine.encrypt(password)
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO accounts (site_name, username, password, notes, category_id)
            VALUES (?, ?, ?, ?, ?)
        ''', (site_name, username, encrypted_password, notes, category_id))
        conn.commit()
        account_id = cursor.lastrowid
        conn.close()
        return account_id

    def get_accounts(self, category_id: int = None, search: str = '') -> List[Dict]:
        conn = self._get_connection()
        cursor = conn.cursor()
        
        if category_id is not None:
            cursor.execute('''
                SELECT a.id, a.site_name, a.username, a.password, a.notes, a.category_id, c.name, c.color, a.sort_order
                FROM accounts a
                LEFT JOIN categories c ON a.category_id = c.id
                WHERE a.category_id = ?
                ORDER BY a.sort_order ASC, a.id DESC
            ''', (category_id,))
        elif search:
            search_pattern = f'%{search}%'
            cursor.execute('''
                SELECT a.id, a.site_name, a.username, a.password, a.notes, a.category_id, c.name, c.color, a.sort_order
                FROM accounts a
                LEFT JOIN categories c ON a.category_id = c.id
                WHERE a.site_name LIKE ? OR a.username LIKE ? OR a.notes LIKE ?
                ORDER BY a.sort_order ASC, a.id DESC
            ''', (search_pattern, search_pattern, search_pattern))
        else:
            cursor.execute('''
                SELECT a.id, a.site_name, a.username, a.password, a.notes, a.category_id, c.name, c.color, a.sort_order
                FROM accounts a
                LEFT JOIN categories c ON a.category_id = c.id
                ORDER BY a.sort_order ASC, a.id DESC
            ''')
        
        rows = cursor.fetchall()
        conn.close()
        
        return [{
            'id': row[0],
            'site_name': row[1],
            'username': row[2],
            'password': row[3],
            'notes': row[4],
            'category_id': row[5],
            'category_name': row[6],
            'category_color': row[7],
            'sort_order': row[8]
        } for row in rows]

    def update_account_order(self, orders: List[Dict[str, int]]):
        """批量更新账号排序"""
        conn = self._get_connection()
        cursor = conn.cursor()
        for item in orders:
            cursor.execute('UPDATE accounts SET sort_order = ? WHERE id = ?', (item['sort_order'], item['account_id']))
        conn.commit()
        conn.close()

    def get_account(self, account_id: int) -> Optional[Dict]:
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT a.id, a.site_name, a.username, a.password, a.notes, a.category_id, c.name, c.color
            FROM accounts a
            LEFT JOIN categories c ON a.category_id = c.id
            WHERE a.id = ?
        ''', (account_id,))
        row = cursor.fetchone()
        conn.close()
        
        if row is None:
            return None
        
        return {
            'id': row[0],
            'site_name': row[1],
            'username': row[2],
            'password': row[3],
            'notes': row[4],
            'category_id': row[5],
            'category_name': row[6],
            'category_color': row[7]
        }

    def update_account(self, account_id: int, site_name: str = None, username: str = None, 
                      password: str = None, notes: str = None, category_id: int = None):
        updates = []
        values = []
        
        if site_name is not None:
            updates.append('site_name = ?')
            values.append(site_name)
        if username is not None:
            updates.append('username = ?')
            values.append(username)
        if password is not None:
            encrypted_password = self.security_engine.encrypt(password)
            updates.append('password = ?')
            values.append(encrypted_password)
        if notes is not None:
            updates.append('notes = ?')
            values.append(notes)
        if category_id is not None:
            updates.append('category_id = ?')
            values.append(category_id)
        
        if updates:
            values.append(account_id)
            conn = self._get_connection()
            cursor = conn.cursor()
            cursor.execute(f'UPDATE accounts SET {", ".join(updates)} WHERE id = ?', values)
            conn.commit()
            conn.close()

    def delete_account(self, account_id: int):
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute('DELETE FROM accounts WHERE id = ?', (account_id,))
        conn.commit()
        conn.close()
