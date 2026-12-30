import concurrent.futures
from pathlib import Path
import sqlite3
import tempfile
import unittest
from orders import initialize,order
class ConcurrencyTests(unittest.TestCase):
    def test_last_item_has_one_winner(self):
        with tempfile.TemporaryDirectory() as root:
            path=Path(root)/'test.db';db=sqlite3.connect(path);initialize(db)
            db.execute('INSERT INTO inventory VALUES (?,?,?)',('last',1,100));db.commit();db.close()
            def submit(key):
                connection=sqlite3.connect(path,timeout=10)
                try:
                    order(connection,key,'last',1);return True
                except ValueError:return False
                finally:connection.close()
            with concurrent.futures.ThreadPoolExecutor(2) as executor:
                self.assertEqual(sum(executor.map(submit,['a','b'])),1)
