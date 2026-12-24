"""Is the copied test text in Ditto.db, and is the database sound? Usage: python -I check_db.py <db> <text>"""
import sqlite3
import sys

con = sqlite3.connect(sys.argv[1])
print("integrity_check:", con.execute("PRAGMA integrity_check").fetchone()[0])
assert con.execute("PRAGMA integrity_check").fetchone()[0] == "ok"
rows = con.execute("SELECT m.lID, d.strClipBoardFormat, d.ooData FROM Main m JOIN Data d ON d.lParentID = m.lID").fetchall()
print("stored:", [(i, f, len(b)) for i, f, b in rows])
want = sys.argv[2].encode("utf-16-le")
assert any(want in b for _, _, b in rows), "text not found"
print("the copied text is stored in Ditto.db")
