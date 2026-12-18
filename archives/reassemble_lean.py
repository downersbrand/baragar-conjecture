"""Join the seven Lean archive parts after verifying each SHA-256."""
from pathlib import Path
from hashlib import sha256
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent
PARTS = [
  [
    "lean-source.zip.part01",
    "f10e6ce539a3d34b28c57667e2f26f71fbc5ad3001ab24716307306cbd984d01"
  ],
  [
    "lean-source.zip.part02",
    "66fe9510fbd0a73e0aded5cefe62faf610525881bcad94ee8793f70199274555"
  ],
  [
    "lean-source.zip.part03",
    "dbdde2194f9dc0b7546205ec3e0ee550f5e30525745cc1c122754be278b24dae"
  ],
  [
    "lean-source.zip.part04",
    "153efe65e4c3086a66b67d6dc7364d24e247f424f4821240685e9e3fab7e1d15"
  ],
  [
    "lean-source.zip.part05",
    "5d5c31eed7619a4ab5626946edd1ad75b747ad5b53574be33f66d18c722802c1"
  ],
  [
    "lean-source.zip.part06",
    "5c8f7d5d5d7f9146b828a507809780cc1875af0e40fa943ac4fcfdff3d780d8f"
  ],
  [
    "lean-source.zip.part07",
    "893eafa98790565da4ae7e5306ddc201fbf9ac1b89ab600663417f5e3542c83a"
  ]
]
EXPECTED = "075d956eb95389b281484ffdd34d1706d946dc03facb3664efdb4561d4ba80e8"

def main():
    chunks = []
    for name, expected in PARTS:
        chunk = (ROOT / name).read_bytes()
        if sha256(chunk).hexdigest() != expected:
            raise SystemExit(f"SHA-256 mismatch: {name}")
        chunks.append(chunk)
    import io
    data = b"".join(chunks)
    if sha256(data).hexdigest() != EXPECTED:
        raise SystemExit("Archive SHA-256 mismatch")
    with ZipFile(io.BytesIO(data)) as z:
        if (bad := z.testzip()) is not None:
            raise SystemExit(f"ZIP integrity failure: {bad}")
    target = ROOT / "lean-source.zip"
    if target.exists():
        if sha256(target.read_bytes()).hexdigest() != EXPECTED:
            raise SystemExit("Existing lean-source.zip differs; not overwriting")
    else:
        with target.open("xb") as f:
            f.write(data)
    print("PASS", target, EXPECTED)

if __name__ == "__main__":
    main()
