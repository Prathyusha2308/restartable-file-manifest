import hashlib
import sqlite3
from pathlib import Path
from tempfile import TemporaryDirectory
from contextlib import closing

def load(db, delivery):
    digest = hashlib.sha256(delivery).hexdigest()
    with db:
        inserted = db.execute("insert or ignore into manifest values (?)", (digest,))
        if not inserted.rowcount:
            return False
        import csv
        for row in csv.DictReader(delivery.decode().splitlines()):
            db.execute("insert into records values (?,?)", (row["id"], int(row["units"])))
    return True

fixture = b"id,units\nA,2\n"
with TemporaryDirectory() as temp:
    dbfile = Path(temp) / "stage.db"
    with closing(sqlite3.connect(dbfile)) as db:
        db.executescript("create table manifest(hash text primary key); "
                         "create table records(id text primary key, units integer);")
        assert load(db, fixture)
        try:
            load(db, b"id,units\nB,4\nA,7\n")
        except sqlite3.IntegrityError:
            pass
        else:
            raise AssertionError("Expected duplicate ID")
    with closing(sqlite3.connect(dbfile)) as db:
        assert not load(db, fixture)
        assert db.execute("select * from records").fetchall() == [('A',2)]
        assert db.execute("select count(*) from manifest").fetchone() == (1,)
        print("One staged row, one committed delivery, zero partial rows after failure.")
