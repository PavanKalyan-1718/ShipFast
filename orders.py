"""Transactional local order core, using integer cents and a durable outbox."""
import json
import sqlite3
def initialize(db):
    db.executescript('CREATE TABLE IF NOT EXISTS inventory(sku TEXT PRIMARY KEY, stock INTEGER NOT NULL CHECK(stock>=0), price INTEGER NOT NULL CHECK(price>0)); CREATE TABLE IF NOT EXISTS orders(key TEXT PRIMARY KEY, sku TEXT, quantity INTEGER, total INTEGER); CREATE TABLE IF NOT EXISTS outbox(id TEXT PRIMARY KEY, payload TEXT, delivered INTEGER DEFAULT 0);')
def order(db,key,sku,quantity):
    if not isinstance(key,str) or not key.strip() or type(quantity) is not int or quantity<1:raise ValueError('Invalid order')
    # Serialize inventory changes across connections, including duplicate requests.
    db.execute('BEGIN IMMEDIATE')
    try:
        previous=db.execute('SELECT sku,quantity,total FROM orders WHERE key=?',(key,)).fetchone()
        if previous:
            if previous[:2]!=(sku,quantity):raise ValueError('Idempotency conflict')
            db.commit();return previous[2]
        product=db.execute('SELECT stock,price FROM inventory WHERE sku=?',(sku,)).fetchone()
        if not product or product[0]<quantity:raise ValueError('Insufficient stock')
        total=product[1]*quantity
        db.execute('UPDATE inventory SET stock=stock-? WHERE sku=?',(quantity,sku))
        db.execute('INSERT INTO orders VALUES (?,?,?,?)',(key,sku,quantity,total))
        db.execute('INSERT INTO outbox(id,payload) VALUES (?,?)',(key,json.dumps({'type':'order.created','key':key,'sku':sku,'quantity':quantity,'totalCents':total})))
        db.commit();return total
    except Exception:
        db.rollback();raise
