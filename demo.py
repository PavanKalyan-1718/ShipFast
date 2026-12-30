import json
import sqlite3
import tempfile
from pathlib import Path
from orders import initialize,order
with tempfile.TemporaryDirectory() as root:
    path=Path(root)/'orders.db'
    db=sqlite3.connect(path);initialize(db)
    db.execute('INSERT INTO inventory VALUES (?,?,?)',('demo-book',5,1299));db.commit()
    total=order(db,'demo-request','demo-book',2);db.close()
    db=sqlite3.connect(path)
    replay=order(db,'demo-request','demo-book',2)
    assert total==replay
    stock=db.execute('SELECT stock FROM inventory').fetchone()[0]
    events=db.execute('SELECT COUNT(*) FROM outbox').fetchone()[0]
    assert stock==3 and events==1
    print(json.dumps({'totalCents':total,'retryAfterReopenCents':replay,'remainingStock':stock,'outboxEvents':events,'realPaymentMade':False},indent=2));db.close()
