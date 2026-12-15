import sqlite3
import argparse
import json

def read_records(connection):
    rows = connection.execute("SELECT id, name, amount_cents FROM records").fetchall()
    result = {}
    for key, name, amount in rows:
        if key in result:
            raise ValueError(f"Duplicate ID: {key}")
        result[key] = (name, amount)
    return result

def compare(source, target):
    return {
        "missing": sorted(source.keys() - target.keys()),
        "unexpected": sorted(target.keys() - source.keys()),
        "changed": sorted(k for k in source.keys() & target.keys() if source[k] != target[k])
    }

def demo():
    with sqlite3.connect(":memory:") as source, sqlite3.connect(":memory:") as target:
        for db in (source, target):
            db.execute("CREATE TABLE records (id INTEGER PRIMARY KEY, name TEXT, amount_cents INTEGER)")
        source.executemany("INSERT INTO records VALUES (?, ?, ?)", [(1,"Alpha",100),(2,"Beta",200),(3,"Gamma",300)])
        target.executemany("INSERT INTO records VALUES (?, ?, ?)", [(1,"Alpha",100),(2,"Beta",250),(4,"Delta",400)])
        return compare(read_records(source), read_records(target))

if __name__ == "__main__":
    print(json.dumps(demo(), indent=2))
