"""Offline, portable replay for the compact Baragar review packet."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path, PurePosixPath
from subprocess import run
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import sys

ROOT = Path(__file__).resolve().parent
EXPECTED = "6b5bbb9b0c14775c17d60e4890763192d65e9dbb91ac645ae8733942d85540ec"
COUNT = 80
RUNNER = ('import runpy,sys; from pathlib import Path; '
          'f=sys.argv[1]; sys.path.insert(0,str(Path(f).parent)); '
          'sys.argv=sys.argv[1:]; runpy.run_path(f,run_name="__main__")')

def checked_extract(dest):
    archive=ROOT/"replay-inputs.zip"
    if sha256(archive.read_bytes()).hexdigest()!=EXPECTED:
        raise ValueError("replay-inputs.zip SHA-256 mismatch")
    with ZipFile(archive) as z:
        names=z.namelist()
        if len(names)!=COUNT or len(set(names))!=COUNT:
            raise ValueError("unexpected or duplicate ZIP members")
        for name in names:
            logical=PurePosixPath(name)
            if logical.is_absolute() or ".." in logical.parts or chr(92) in name or ":" in name:
                raise ValueError(f"invalid archive path: {name}")
            if not (dest/name).resolve().is_relative_to(dest):
                raise ValueError(f"member escapes replay directory: {name}")
        z.extractall(dest)

def execute(root,entry,*args,capture=False):
    p=root/entry
    return run([sys.executable,"-I","-B","-c",RUNNER,str(p),*args],
               cwd=p.parent,capture_output=capture,text=True,encoding="utf-8",errors="replace")

def test_rejection(root):
    worklist=root/"middle/evidence/source/WORKLIST_209.json"
    saved=worklist.read_bytes()
    worklist.unlink()
    miss=execute(root,"middle/verify_cover.py",capture=True)
    if miss.returncode==0 or "WORKLIST_209.json" not in miss.stderr:
        raise RuntimeError("missing worklist was not rejected")
    worklist.write_bytes(saved)
    expected=root/"exact/certificates/minus_R3_K48/integers.bin"
    raw=bytearray(expected.read_bytes())
    raw[-1]^=1
    expected.write_bytes(raw)
    bad=execute(root,"exact_cases.py","--representative",capture=True)
    if bad.returncode==0 or "signed determinants mismatch" not in bad.stderr:
        raise RuntimeError("altered determinant was not rejected")
    print("PASS negative controls: missing worklist and altered signed determinant rejected")

def main():
    if sys.version_info < (3,10):
        raise SystemExit("Python 3.10+ required")
    ap=ArgumentParser(description=__doc__)
    ap.add_argument("--mode",choices=("quick","representative","all"),default="all")
    ap.add_argument("--self-test",action="store_true",help="check that two corrupt inputs are rejected")
    a=ap.parse_args()
    with TemporaryDirectory(prefix="baragar-replay-") as t:
        root=Path(t).resolve()
        checked_extract(root)
        todo=[("lower/check_base.py",),("middle/verify_cover.py",),("middle/verify_counterexample_point.py",)]
        if a.mode=="representative":
            todo.append(("exact_cases.py","--representative"))
        elif a.mode=="all":
            todo.append(("exact_cases.py",))
        for entry,*args in todo:
            print("RUN",entry,*args,flush=True)
            response=execute(root,entry,*args)
            if response.returncode:
                return response.returncode
        if a.self_test:
            test_rejection(root)
    print("PASS compact replay; not a full-interval determinant replay or an unconditional Lean proof")
    return 0

if __name__=="__main__":
    raise SystemExit(main())

