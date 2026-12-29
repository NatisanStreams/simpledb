# simpledb

A small storage library built on `shelve`, using dot paths.

## Install

Add to `requirements.txt`:

    natisan-simpledb>=0.3.0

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
| `append(path, value)` | Adds to a list, creating it if needed | `False` if already in it |
| `remove(path, value)` | Takes a value out of a list | `False` if it wasn't there |
| `keys(path=None)` | Lists the names in a section, or every top-level key | A list |
| `backup(destination)` | Copies the whole database, replacing the destination | `None` |
| `has(path)` | Checks a path exists | `bool` |
| `delete(path)` | Removes a value or section | `True` if it existed |

## Notes

- Changing something returned by `get` does not save it. Use `set`.
- `append` and `remove` raise `TypeError` if the path holds something other than a list.
- The lock covers one running program only, not two sharing a file.
