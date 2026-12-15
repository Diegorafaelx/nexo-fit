"""Adaptador do Firestore. Cada documento fica em uma coleção raiz."""
import json
import os


class Firestore:
    def __init__(self):
        if os.getenv('FIRESTORE_EMULATOR_HOST') in ('localhost:8787','127.0.0.1:8787'):
            from google.cloud import firestore
            from google.auth.credentials import AnonymousCredentials
            self.db = firestore.Client(project='demo-portal-saude', credentials=AnonymousCredentials())
            return
        import firebase_admin
        from firebase_admin import credentials, firestore
        try:
            firebase_admin.get_app()
        except ValueError:
            raw = os.getenv('FIREBASE_CREDENTIALS_JSON')
            cred = credentials.Certificate(json.loads(raw)) if raw else None
            firebase_admin.initialize_app(cred)
        self.db = firestore.client()

    def get(self, name, key):
        return self.db.collection(name).document(key).get().to_dict()

    def find(self, name, **filters):
        from google.cloud.firestore_v1.base_query import FieldFilter
        query = self.db.collection(name)
        for field, value in filters.items():
            query = query.where(filter=FieldFilter(field, '==', value))
        return [snap.to_dict() for snap in query.stream()]

    def save(self, name, key, data):
        ref = self.db.collection(name).document(key)
        if name != 'usuarios' or 'email' not in data:
            ref.set(data, merge=True)
            return
        from google.cloud import firestore
        from google.cloud.firestore_v1.base_query import FieldFilter

        @firestore.transactional
        def write(tx):
            query = self.db.collection(name).where(filter=FieldFilter('email', '==', data['email']))
            if any(doc.id != key for doc in tx.get(query)):
                raise ValueError('Este e-mail já está cadastrado.')
            tx.set(ref, data, merge=True)
        write(self.db.transaction())

