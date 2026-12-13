import unittest
from reference_linker import link, encode


class ReferenceTests(unittest.TestCase):
    def setUp(self):
        self.registry = {"upstream": {"a": [], "b": []},
                         "relations": {"peer": None, "base": "lineage", "parent": "lineage"}}
        self.data = {"a": {"exports": ["x"], "refs": [["x", "peer", "y"]]},
                     "b": {"exports": ["y"], "refs": [["y", "peer", "x"]]}}

    def reject(self, reason):
        with self.assertRaisesRegex(ValueError, reason):
            link(self.registry, self.data)

    def test_mutual_and_self(self):
        self.data["a"]["refs"].append(["x", "peer", "x"])
        table = link(self.registry, self.data)
        self.assertEqual(len(table["refs"]), 3)
        self.assertEqual(table["owners"], {"x": "a", "y": "b"})
        self.data["a"]["refs"].reverse()
        self.assertEqual(encode(table), encode(link(self.registry, dict(reversed(self.data.items())))))

    def test_build_cycle(self):
        self.registry["upstream"] = {"a": ["b"], "b": ["a"]}
        self.reject("GI-01")

    def test_missing_node(self):
        del self.data["b"]
        self.reject("GI-02")

    def test_unknown_upstream(self):
        self.registry["upstream"]["a"] = ["c"]
        self.reject("GI-02")

    def test_duplicate(self):
        self.data["b"]["exports"].append("x")
        self.reject("duplicate")

    def test_missing_target(self):
        self.data["a"]["refs"][0][2] = "z"
        self.reject("missing")

    def test_foreign_source(self):
        self.data["a"]["refs"][0][0] = "y"
        self.reject("invalid source")

    def test_undeclared(self):
        self.data["a"]["refs"][0][1] = "other"
        self.reject("undeclared")

    def test_mixed_lineage(self):
        self.data["a"]["refs"][0][1] = "base"
        link(self.registry, self.data)
        self.data["b"]["refs"][0][1] = "parent"
        self.reject("GI-06")

    def test_self_lineage(self):
        self.data["a"]["refs"] = [["x", "parent", "x"]]
        self.reject("GI-06")
