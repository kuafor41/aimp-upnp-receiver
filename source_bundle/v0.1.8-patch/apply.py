from pathlib import Path
import base64
import hashlib
import lzma
import subprocess

ROOT = Path(__file__).resolve().parent
PARTS = sorted(ROOT.glob("part*.b64"))
EXPECTED_PARTS = 3
EXPECTED_SHA256 = "432021d67b1bb7b16f5b0e8eba75605a3a07a250463f67b33644ca8e18573808"
if len(PARTS) != EXPECTED_PARTS:
    raise SystemExit(f"Expected {EXPECTED_PARTS} v0.1.8 patch parts; found {len(PARTS)}")
encoded = "".join(part.read_text(encoding="ascii").strip() for part in PARTS)
try:
    compressed = base64.b64decode(encoded, validate=True)
except Exception as exc:
    raise SystemExit(f"Invalid v0.1.8 patch payload: {exc}")
actual = hashlib.sha256(compressed).hexdigest()
if actual != EXPECTED_SHA256:
    raise SystemExit(f"v0.1.8 patch hash mismatch: {actual}")
try:
    patch = lzma.decompress(compressed)
except lzma.LZMAError as exc:
    raise SystemExit(f"Invalid v0.1.8 compressed patch: {exc}")
patch_path = Path("AIMP-UPnP-Receiver-v0.1.8-overlay.patch")
patch_path.write_bytes(patch)
subprocess.run(["git", "apply", "--whitespace=nowarn", str(patch_path)], check=True)
print("Applied v0.1.8 DIDL-Lite metadata, AIMP FileInfo and AlbumArt provider overlay.")
