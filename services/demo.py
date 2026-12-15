"""Banco independente para demonstração local e testes sem credenciais."""
import json
import sqlite3
from contextlib import closing


class Demo:
    def __init__(self, path):
        self.path = path
        with closing(sqlite3.connect(path)) as db:
            db.execute('CREATE TABLE IF NOT EXISTS docs (collection TEXT, id TEXT, body TEXT, PRIMARY KEY(collection,id))')
            db.execute("""CREATE UNIQUE INDEX IF NOT EXISTS email ON docs(json_extract(body,'$.email'))
                          WHERE collection='usuarios'""")

    def get(self, name, key):
        with closing(sqlite3.connect(self.path)) as db:
            row = db.execute('SELECT body FROM docs WHERE collection=? AND id=?', (name,key)).fetchone()
            return json.loads(row[0]) if row else None

    def find(self, name, **filters):
        with closing(sqlite3.connect(self.path)) as db:
            rows = db.execute('SELECT body FROM docs WHERE collection=?', (name,))
            return [d for d in (json.loads(r[0]) for r in rows)
                    if all(d.get(k)==v for k,v in filters.items())]

    def save(self, name, key, data):
        with closing(sqlite3.connect(self.path)) as db, db:
            try:
                db.execute("""INSERT INTO docs VALUES (?,?,?) ON CONFLICT(collection,id)
                              DO UPDATE SET body=json_patch(body,excluded.body)""",
                           (name,key,json.dumps(data)))
            except sqlite3.IntegrityError:
                raise ValueError('Este e-mail já está cadastrado.') from None

