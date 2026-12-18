"""Replay original production-style GPU prime tapes and rowwise CRT to BTCA2."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/"atom-generation"/"code"))
from gpu_replay import inspect_deps

EXPECTED_PARENT="b3aeb63821695e7bdb908c966c9d65c2e7276fa2709ffba1d2ad14e03b5e6a09"

def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seal",type=Path,required=True)
    p.add_argument("--work",type=Path,required=True)
    p.add_argument("--levels",type=int,nargs="+",required=True)
    p.add_argument("--lanes",type=int,default=32)
    a=p.parse_args()
    if len(a.levels)!=len(set(a.levels)) or not 1<=a.lanes<=64:
        p.error("distinct levels and 1 to 64 CUDA lanes required")
    root=a.seal.resolve(strict=True)
    w=a.work.resolve()
    if w.is_relative_to(root) or w.is_relative_to(ROOT/"atom-generation") or w==ROOT:
        p.error("choose a separate workspace")
    if sha(root/"G6_SEAL.json")!=EXPECTED_PARENT:
        p.error("wrong G6 parent seal SHA-256")
    members=json.loads((root/"G6_SEAL.json").read_bytes())["files"]
    for n in ("evidence/source/ATOMS_EXACT_INDEX_1588.json","evidence/D2_atoms/INDEX.json"):
        if sha(root/n)!=members[n]["sha256"]:
            p.error("sealed atom index does not match: "+n)
    inspect_deps()
    import low_tape
    import join_atoms
    low_tape.SEAL,low_tape.OUT=root,w
    join_atoms.SEAL,join_atoms.OUT=root,w
    levels=low_tape.specification()
    for n in a.levels:
        if n not in levels:
            p.error(f"N={n} not in sealed atom index")
    w.mkdir(parents=True,exist_ok=True)
    for n in sorted(a.levels):
        dest=w/"fresh_atoms"/f"N{n:04d}.btca"
        if dest.is_file():
            if sha(dest)!=levels[n]:
                raise ValueError(f"N={n}: existing atom hash mismatch")
            print(f"Verified existing N={n}; skipped",flush=True)
            continue
        low_tape.make(n,n,a.lanes)
        folder=w/"lower_tape"/f"{n:04d}-{n:04d}"
        plan=json.loads((folder/"plan.json").read_bytes())
        if plan["levels"]!=[n]:
            raise ValueError("workspace tape level mismatch")
        # Enumerate the upper-triangle coefficients via the exact U33 character formula,
        # including on non-D2 levels. 'is_d2only=True' in this upstream function
        # selects the formula rather than reading a BTCU1 cache, not a change of theorem.
        join_atoms.join(n,folder,plan,levels[n],True)
        if sha(dest)!=levels[n]:
            raise ValueError(f"N={n}: new atom hash mismatch")
        mods=plan["needs"][str(n)]
        print(f"PASS N={n}: CUDA lower tape, signed CRT, upper character rows; {mods} primes; {dest.stat().st_size} bytes",flush=True)

if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Run without -O")
    main()

