"""Reproduce real exceptions from fixed, local fixtures. Never execute user input."""
import csv
import io
import json
import sqlite3
import tempfile
from datetime import datetime
from pathlib import Path

def capture():
    examples = {}

    def record(code, f):
        try:
            f()
        except (sqlite3.Error, ValueError, TypeError, KeyError, ZeroDivisionError) as exc:
            examples[code] = type(exc).__name__ + ': ' + str(exc)
        else:
            raise AssertionError('Expected failure ' + code)

    with tempfile.TemporaryDirectory() as td:
        path = Path(td) / 'demo.db'
        db = sqlite3.connect(path)
        other = sqlite3.connect(path, timeout=0.02)
        try:
            db.executescript("""
            PRAGMA foreign_keys = ON;
            CREATE TABLE sales(id INTEGER PRIMARY KEY, total INT NOT NULL);
            CREATE TABLE lines(sale INTEGER REFERENCES sales(id));
            INSERT INTO sales VALUES(1,10);
            """)
            record('SQL01', lambda: db.execute('INSERT INTO sales VALUES(1,20)'))
            record('SQL02', lambda: db.execute('INSERT INTO lines VALUES(99)'))
            record('SQL03', lambda: db.execute('INSERT INTO sales VALUES(2,NULL)'))
            record('SQL04', lambda: db.execute('SELECT * FROM archive'))
            record('SQL05', lambda: db.execute('SELECT price FROM sales'))
            db.rollback()
            db.execute('BEGIN IMMEDIATE')
            record('SQL06', lambda: other.execute('INSERT INTO sales VALUES(3,30)'))
            record('SQL07', lambda: db.execute('SELECT * FROM sales WHERE id=?', (1, 2)))
        finally:
            db.close()
            other.close()

    record('PY01', lambda: json.loads("{'status':3}"))
    record('PY02', lambda: bytes([255]).decode('utf-8'))
    record('PY03', lambda: int('2.50'))
    record('PY04', lambda: datetime.strptime('01/12/2026', '%Y-%m-%d'))
    record('PY05', lambda: {}['customer_id'])
    record('PY06', lambda: 1 / 0)
    writer = csv.DictWriter(io.StringIO(), fieldnames=['id'])
    record('PY07', lambda: writer.writerow(dict(id=1,region='East')))
    record('PY08', lambda: 1 + '2')
    return examples

if __name__ == '__main__':
    print(json.dumps(capture(), indent=2))
