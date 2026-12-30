import sqlite3
import unittest
from orders import initialize,order
class OrderTests(unittest.TestCase):
    def setUp(self):
        self.db=sqlite3.connect(':memory:');initialize(self.db)
        self.db.execute('INSERT INTO inventory VALUES (?,?,?)',('book',5,1299));self.db.commit()
    def test_retry_no_double_charge_or_decrement(self):
        self.assertEqual(order(self.db,'a','book',2),2598);self.assertEqual(order(self.db,'a','book',2),2598)
        self.assertEqual(self.db.execute('SELECT stock FROM inventory').fetchone()[0],3)
        self.assertEqual(self.db.execute('SELECT COUNT(*) FROM outbox').fetchone()[0],1)
    def test_reject_without_partial_write(self):
        with self.assertRaises(ValueError):order(self.db,'a','book',6)
        self.assertEqual(self.db.execute('SELECT stock FROM inventory').fetchone()[0],5)
        self.assertEqual(self.db.execute('SELECT COUNT(*) FROM orders').fetchone()[0],0)
    def test_conflicting_key(self):
        order(self.db,'a','book',1)
        with self.assertRaises(ValueError):order(self.db,'a','book',2)
