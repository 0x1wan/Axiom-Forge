"""Two-pass reference linker. Python 3.10+, standard library only."""
import json
import sys
from graphlib import TopologicalSorter, CycleError
from pathlib import Path


def check(condition, code):
    if not condition:
        raise ValueError(code)


def name(value):
    check(isinstance(value, str) and value.strip() == value and value, "invalid identifier")
    return value


def acyclic(graph, code):
    try:
        tuple(TopologicalSorter(graph).static_order())
    except CycleError as exc:
        raise ValueError(code) from exc


def link(registry, artifacts):
    """Registry owns build dependencies and relation policy. Nodes emit data only."""
    build = registry["upstream"]
    policy = registry["relations"]
    check(build.keys() == artifacts.keys(), "GI-02 node mismatch")
    for node, deps in build.items():
        name(node)
        check(isinstance(deps, list) and all(name(d) in build for d in deps),
              "GI-02 unknown upstream")
    acyclic(build, "GI-01 build cycle")
    groups = {}
    for relation, group in policy.items():
        name(relation)
        if group is not None:
            groups[name(group)] = {}
    owners, edges = {}, []
    for node in sorted(artifacts):
        exports = artifacts[node]["exports"]
        check(isinstance(exports, list), "invalid exports")
        for symbol in exports:
            check(name(symbol) not in owners, "GI-04 duplicate " + symbol)
            owners[symbol] = node
    for node in sorted(artifacts):
        refs = artifacts[node]["refs"]
        check(isinstance(refs, list), "invalid refs")
        for ref in refs:
            check(isinstance(ref, list) and len(ref) == 3, "invalid reference")
            source, relation, target = map(name, ref)
            check(owners.get(source) == node, "GI-04 invalid source " + source)
            check(target in owners, "GI-04 missing " + target)
            check(relation in policy, "GI-06 undeclared " + relation)
            group = policy[relation]
            if group is not None:
                groups[group].setdefault(source, set()).add(target)
            edges.append([source, relation, target])
    for group, graph in groups.items():
        acyclic(graph, "GI-06 cycle " + group)
    return {"owners": owners, "refs": sorted(edges)}


def encode(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True,
                       separators=(",", ":"), allow_nan=False) + "\n").encode("utf-8")


def unique(pairs):
    result = {}
    for key, value in pairs:
        check(key not in result, "duplicate JSON key " + key)
        result[key] = value
    return result


if __name__ == "__main__":
    registry, artifacts = [json.loads(Path(p).read_text(encoding="utf-8"),
                                      object_pairs_hook=unique) for p in sys.argv[1:]]
    sys.stdout.buffer.write(encode(link(registry, artifacts)))
