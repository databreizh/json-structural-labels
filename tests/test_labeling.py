import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "experiments" / "read_write"))
import random
import unittest

from additional_schemes import StableNavigation, dde_order
from labeling import JsonTree, SCHEMES, prefix


def paths(node, path=()):
    yield node.uid, path
    for key, child in node.children:
        yield from paths(child, (*path, key))


class LabelingTests(unittest.TestCase):
    def test_edits(self):
        tree = JsonTree({"a/~": [1, {"": False}, 2], "a": None})
        schemes = {scheme.name: scheme for scheme in SCHEMES}
        snapshots = {}
        rng = random.Random(7)
        target = ("a/~",)
        for step in range(110):
            invalid = set()
            count = len(tree.at(target).children)
            if step == 1:
                tree.modify_scalar(("a/~", 0), 42)
            elif 2 <= step < 70:
                tree.insert(target, 1, {"v": step})
            elif step >= 70 and step % 3 == 0:
                tree.delete((*target, rng.randrange(count)))
            elif step >= 70 and step % 3 == 1:
                invalid = tree.move(target, rng.randrange(count), rng.randrange(count))
            elif step >= 70:
                tree.insert(target, rng.randrange(count + 1), None)

            expected = dict(paths(tree.root))
            navigation = StableNavigation(tree)
            for name, scheme in schemes.items():
                old = snapshots.get(name, {})
                labels = scheme.labels(tree, old, invalid)
                self.assertEqual(set(labels), set(expected))
                if name != "stable-path":
                    self.assertEqual(len(set(labels.values())), len(labels))
                for uid, left in expected.items():
                    for other, right in expected.items():
                        actual = (navigation.ancestor(uid, other) if name == "stable-path"
                                  else scheme.ancestor(labels[uid], labels[other]))
                        self.assertEqual(actual,
                                         prefix(left, right), (name, step, left, right))
                if name in {"region", "dynamic-region", "ordpath", "dewey", "qed"}:
                    self.assertEqual(sorted(labels, key=labels.get), list(expected))
                if name == "dde":
                    self.assertEqual(sorted(labels, key=lambda uid: dde_order(labels[uid])), list(expected))
                if name in {"ordpath", "dynamic-region", "dde", "qed"}:
                    for uid in (old.keys() & labels.keys()) - invalid:
                        self.assertEqual(labels[uid], old[uid])
                if name == "stable-path":
                    for uid in old.keys() & labels.keys():
                        self.assertEqual(labels[uid], old[uid])
                    self.assertEqual(sorted(labels, key=navigation.order.get), list(expected))
                snapshots[name] = labels

    def test_stable_path_distinguishes_keys_from_array_steps(self):
        tree = JsonTree({"items": [{"id": 1}, {"id": 2}], "[]": {"id": 3}})
        scheme = next(s for s in SCHEMES if s.name == "stable-path")
        labels = scheme.labels(tree)
        first = tree.at(("items", 0, "id")).uid
        second = tree.at(("items", 1, "id")).uid
        literal = tree.at(("[]", "id")).uid
        self.assertEqual(labels[first], labels[second])
        self.assertNotEqual(labels[first], labels[literal])
        nav = StableNavigation(tree)
        self.assertTrue(nav.before(first, second))
        self.assertFalse(nav.ancestor(tree.at(("items", 0)).uid, second))

    def test_hash_content(self):
        hash_scheme = next(s for s in SCHEMES if s.name == "hash")
        tree = JsonTree([{"b": 1, "a": False}, {"a": False, "b": 1}])
        old = hash_scheme.labels(tree)
        first, second = tree.at((0,)).uid, tree.at((1,)).uid
        self.assertEqual(old[first][1], old[second][1])
        tree.modify_scalar((0, "a"), True)
        new = hash_scheme.labels(tree)
        self.assertEqual(old[second], new[second])
        self.assertNotEqual(old[first][1], new[first][1])
        self.assertNotEqual(old[tree.root.uid][1], new[tree.root.uid][1])


if __name__ == "__main__":
    unittest.main()
