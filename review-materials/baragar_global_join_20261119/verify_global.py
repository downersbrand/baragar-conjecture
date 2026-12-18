"""Check the arithmetic joins and the bytes in this audit's publication inventory."""
import argparse
import hashlib
import json
from fractions import Fraction
from pathlib import Path

from check_join import ADDENDUM, PARENT, DEFAULT, digest, inspect_inputs, load, missing_prime_bridge, prime, require

ROOT = Path(__file__).resolve().parent
MANIFEST = "GLOBAL_INVENTORY.json"
RECEIPT = "GLOBAL_INVENTORY.sha256"
LANES = ("lane1_lower", "lane2_small", "lane3_analytic", "lane4_upper", "lane5_glue", "lane6_review")


def inspect():
    core = load(ROOT / "CORE_READBACK.json")
    require([(r["sha256"], r["files"], r["bytes"]) for r in core["full_readback"]]
            == [(PARENT,1029,258362775), (ADDENDUM,7913,177805233894)], "readback of the two archives")
    rows = inspect_inputs(DEFAULT)
    bridges = [missing_prime_bridge(rows,200,3177,23), missing_prime_bridge(rows,3177,10**72,359)]
    require(bridges == core["lower_bridges"], "uniform lower certificates")
    lower = load(ROOT / "lane1_lower/RESULT.json")
    require(lower["exact_points"] == sum(lower["point_primality"].values()) == 5314, "legacy point count")
    for filename, fingerprint in lower["sources_sha256"].items():
        if not Path(filename).is_absolute():
            require(digest(ROOT / "lane1_lower" / filename) == fingerprint, filename)
    small = load(ROOT / "lane2_small/base_5_199.json")
    require([p["p"] for p in small["primes"]] == [p for p in range(5,200) if prime(p)], "small-prime list")
    require(all(r["fiber_vertices"] == r["bfs_vertices"] == r["tree_edges"]+1 for r in small["primes"]), "small graphs")
    require(sum(row["bfs_vertices"] for row in small["primes"]) == 564536, "total small vertices")
    middle = load(ROOT / "MIDDLE_REPLAY.json")
    require([r["stdout"] for r in middle] == ["D2 28; U/R 258; omitted candidates 18 + 45; all composite", "12 [10, 10] 10"], "middle replay")
    glue = load(ROOT / "lane5_glue/EVIDENCE.json")
    require(glue["adopted_log10"] == "39736891/250000" and glue["production_gaps_matched_by_id"] == 235, "adopted threshold and types")
    for name, first, last in (("adopted_lower_72", -117, 39), ("adopted_upper_floor", -74, 40)):
        cut = glue["cuts"][name]
        endpoints = cut["pair"]
        require([r["offset"] for r in endpoints] == [first,last] and
                all(int(r["n"]) == int(cut["floor"]) + r["offset"] for r in endpoints), name)
        require(all(r["flint_proven"] and r["ecpp"]["steps"] > 0 and
                    r["TCP"]["shape"][1] == r["TCP"]["K"] - 2 and
                    0 < int(r["TCP"]["det_mod_p"]) < int(r["n"]) for r in endpoints), name)
        require(set(map(int, cut["intervening_composite_witnesses"])) == set(range(first+1,last)), name)
    require(int(glue["cuts"]["adopted_lower_72"]["floor"]) == 10**72 and
            5*10**158 < int(glue["cuts"]["adopted_upper_floor"]["floor"]) < int(glue["middle_integer_upper"]), "overlap with both upper routes")
    require(glue["tiny_graph_component_sizes"]["2"]["3"] == [4] and
            glue["tiny_graph_component_sizes"]["3"] == {"1":[], "3":[8]}, "characteristics 2 and 3")
    xi = glue["safe_Xi_ratio_enclosure"]
    require(0 < xi["lower_numerator"] < xi["upper_numerator"] < 10**xi["decimal_denominator_power"], "analytic endpoint")
    require((xi["lower_numerator"],xi["upper_numerator"],xi["decimal_denominator_power"]) ==
            (99999996271914696387,99999996271914696388,20), "reported analytic enclosure")
    alt = load(ROOT / "UPPER_ALTERNATIVE.json")
    require(alt["strict_gate"] and int(alt["p0"]) == 5*10**158 and
            Fraction(alt["uniform_ratio_from_v6_displayed_proposition"]) < 1, "half-order upper route")
    integrals = load(ROOT / "INTEGRALS.json")
    require(integrals["parent"] == PARENT and integrals["total_cells"] == 914955 and
            all(Fraction(v["positive_margin"]) > 0 for v in integrals["ceiling_tests"].values()),
            "fresh numerical enclosures")
    require(all((ROOT / lane / "REPORT_JA.md").is_file() for lane in LANES), "six audit reports")
    require((ROOT / "GLOBAL_JOIN_JA.txt").is_file() and (ROOT / "UPPER_BRIDGE_JA.txt").is_file(), "proof reports")


def inventory():
    records = {}
    for p in sorted(ROOT.rglob("*")):
        if not p.is_file() or "__pycache__" in p.parts or p.suffix in (".pyc",".pyo"):
            continue
        rel = p.relative_to(ROOT).as_posix()
        if rel in (MANIFEST, RECEIPT):
            continue
        require(p.resolve().is_relative_to(ROOT.resolve()), rel)
        require(p.suffix not in (".working",".partial",".part",".writing",".tmp"), "incomplete "+rel)
        records[rel] = {"bytes":p.stat().st_size, "sha256":digest(p)}
    return {"format":"G6 full-prime join audit v1", "parent_sha256":PARENT, "addendum_sha256":ADDENDUM,
            "lower_cut":"10^72", "upper_cut":"10^(39736891/250000)", "files": records}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--publish", action="store_true")
    g.add_argument("--expect", help="externally pinned SHA-256 of the audit inventory")
    args = p.parse_args()
    inspect()
    actual = inventory()
    target, receipt = ROOT / MANIFEST, ROOT / RECEIPT
    if args.publish:
        require(not target.exists() and not receipt.exists(), "inventory already published")
        data = (json.dumps(actual,ensure_ascii=False,sort_keys=True,indent=1)+"\n").encode()
        with target.open("xb") as f:
            f.write(data)
        value = hashlib.sha256(data).hexdigest()
        with receipt.open("x", encoding="ascii", newline="\n") as f:
            f.write(value+"  "+MANIFEST+"\n")
    else:
        value = digest(target)
        require(value == args.expect and receipt.read_text("ascii").split() == [value, MANIFEST], "inventory digest")
        require(actual == load(target), "independent file readback")
    print(json.dumps({"sha256":value, "files":len(actual["files"]),
                      "bytes":sum(v["bytes"] for v in actual["files"].values())}))


if __name__ == "__main__":
    main()
