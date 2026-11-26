import sqlite3
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "experiments" / "read_write"))
from labeling import JsonTree, SCHEMES, preorder
from mixed import edit_delta, key


class PrefixIndexTests(unittest.TestCase):
    def test_dynamic_history_and_indexed_descendants(self):
        for scheme in (s for s in SCHEMES if s.name in ("dewey", "dde", "ordpath")):
            tree = JsonTree({"target": [{"payload": [0]}, {"payload": [1]}]})
            labels = scheme.labels(tree)
            # Repeated interior insertions create fractional DDE prefixes and ORDPATH carets.
            for step in range(20):
                added, changed, removed = edit_delta(tree, scheme, labels, ("target",), 1, True)
                labels.update(added)
                labels.update(changed)
                self.assertEqual(labels, scheme.labels(tree, labels))
            with sqlite3.connect(":memory:") as db:
                db.execute("CREATE TABLE nodes(uid INTEGER PRIMARY KEY,label BLOB)")
                db.execute("CREATE INDEX by_label ON nodes(label)")
                db.executemany("INSERT INTO nodes VALUES (?,?)",
                               [(uid, key(scheme, label)) for uid, label in labels.items()])
                for node in preorder(tree.root):
                    prefix = key(scheme, labels[node.uid])
                    rows = db.execute("SELECT uid FROM nodes WHERE label > ? AND label < ?",
                                      (prefix, prefix[:-1] + b"0"))
                    self.assertEqual({uid for uid, in rows},
                                     {n.uid for n in preorder(node)} - {node.uid})


if __name__ == "__main__":
    unittest.main()
