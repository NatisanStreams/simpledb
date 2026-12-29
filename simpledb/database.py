import shelve
import threading
from pathlib import Path

_MISSING = object()


class Database:
    _locks: dict[str, threading.RLock] = {}

    def __init__(self, path: str):
        file = Path(path).resolve()
        file.parent.mkdir(parents=True, exist_ok=True)
        self.path = str(file)
        # every Database pointing at the same file shares one lock
        self.lock = self._locks.setdefault(self.path, threading.RLock())

    def get(self, path: str, default=None):
        first, *rest = self._split(path)

        with self.lock, shelve.open(self.path) as db:
            value = db.get(first, _MISSING)

        for part in rest:
            if not isinstance(value, dict):
                return default
            value = value.get(part, _MISSING)

        return default if value is _MISSING else value

    def has(self, path: str) -> bool:
        return self.get(path, _MISSING) is not _MISSING

    def keys(self, path: str | None = None) -> list[str]:
        """Names inside a section, or every top-level key if no path is given."""
        if path is None:
            with self.lock, shelve.open(self.path) as db:
                return list(db.keys())

        value = self.get(path)
        return list(value) if isinstance(value, dict) else []

    def backup(self, destination: str):
        """Save a copy of the whole database, replacing anything at destination."""
        target = Database(destination)
        if target.path == self.path:
            raise ValueError("A database can't be backed up onto itself")

        # read everything first, so only one lock is ever held at a time
        with self.lock, shelve.open(self.path) as db:
            data = dict(db)

        with target.lock, shelve.open(target.path, "n") as copy:
            copy.update(data)

    def set(self, path: str, value):
        def change(section, key):
            section[key] = value

        self._edit(path, change)

    def add(self, path: str, amount: int = 1) -> int:
        def change(section, key):
            section[key] = section.get(key, 0) + amount
            return section[key]

        return self._edit(path, change)

    def append(self, path: str, value) -> bool:
        """Add to a list, creating it if needed. False if the value is already in it."""
        def change(section, key):
            items = section.setdefault(key, [])
            if not isinstance(items, list):
                raise TypeError(f"'{path}' is not a list")
            if value in items:
                return False
            items.append(value)
            return True

        return self._edit(path, change)

    def remove(self, path: str, value) -> bool:
        """Take a value out of a list. False if it wasn't there."""
        with self.lock:
            items = self.get(path, _MISSING)
            if items is _MISSING:
                return False
            if not isinstance(items, list):
                raise TypeError(f"'{path}' is not a list")
            if value not in items:
                return False

            def change(section, key):
                section[key] = [item for item in section[key] if item != value]

            self._edit(path, change)
            return True

    def delete(self, path: str) -> bool:
        with self.lock:
            if not self.has(path):
                return False

            self._edit(path, lambda section, key: section.pop(key))
            return True

    def _edit(self, path: str, change):
        """Load, change and save in one go, so nothing can get in between."""
        parts = self._split(path)
        first = parts[0]

        with self.lock, shelve.open(self.path) as db:
            root = {first: db[first]} if first in db else {}
            section = root

            for part in parts[:-1]:
                section = section.setdefault(part, {})
                if not isinstance(section, dict):
                    raise TypeError(f"'{part}' in '{path}' is a value, not a section")

            result = change(section, parts[-1])

            if first in root:
                db[first] = root[first]
            else:
                del db[first]

            return result

    @staticmethod
    def _split(path: str) -> list[str]:
        parts = path.split(".")
        if not all(parts):
            raise ValueError(f"Invalid path: '{path}'")
        return parts
