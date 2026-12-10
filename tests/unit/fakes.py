"""A tiny in-memory stand in for Firestore, so unit tests never use the network"""

import itertools

_ids = itertools.count(1)


class FakeSnapshot:
    def __init__(self, doc_id, data):
        self.id = doc_id
        self.exists = data is not None
        self._data = data

    def to_dict(self):
        return dict(self._data)


class FakeDocument:
    def __init__(self, store, path):
        self._store = store
        self._path = path
        self.id = path.rsplit("/", 1)[-1]

    def get(self):
        return FakeSnapshot(self.id, self._store.get(self._path))

    def set(self, data):
        self._store[self._path] = dict(data)

    def update(self, fields):
        self._store[self._path].update(fields)

    def delete(self):
        self._store.pop(self._path, None)

    def collection(self, name):
        return FakeCollection(self._store, f"{self._path}/{name}")


class FakeCollection:
    def __init__(self, store, path):
        self._store = store
        self._path = path

    def document(self, doc_id=None):
        return FakeDocument(self._store, f"{self._path}/{doc_id or f'id{next(_ids)}'}")

    def stream(self):
        prefix = self._path + "/"
        for path, data in list(self._store.items()):
            doc_id = path.removeprefix(prefix)
            if path.startswith(prefix) and "/" not in doc_id:
                yield FakeSnapshot(doc_id, data)


class FakeDB:
    def __init__(self):
        self.store = {}

    def collection(self, name):
        return FakeCollection(self.store, name)
