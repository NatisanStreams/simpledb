# simpledb

A small storage library built on `shelve`, using dot paths.

## Install

Add to `requirements.txt` (after tagging a `v0.1.0` release):

    natisan-simpledb==0.1.0

## Use

```python
import simpledb

db = simpledb.Database("databases/users")

db.add(f"{user_id}.stats.misuse")
db.get(f"{user_id}.stats", {})
```

## Functions

| Function | What it does | Returns |
|---|---|---|
| `get(path, default=None)` | Reads a value or section | The value, or `default` |
| `set(path, value)` | Writes, creating missing sections | `None` |
| `add(path, amount=1)` | Adds to a number, starting from 0 | New total |
| `has(path)` | Checks a path exists | `bool` |
| `delete(path)` | Removes a value or section | `True` if it existed |

## Notes

- Changing something returned by `get` does not save it. Use `set`.
- The lock covers one running program only, not two sharing a file.
