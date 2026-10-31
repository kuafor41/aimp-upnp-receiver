from pathlib import Path
import base64
import hashlib
import lzma
import subprocess

root = Path(__file__).resolve().parent
parts = sorted(root.glob("part*.b64"))
if len(parts) != 9:
    raise SystemExit(f"Expected nine v0.1.7 patch parts; found {len(parts)}")
encoded = "".join(part.read_text(encoding="ascii").strip() for part in parts)
try:
    compressed = base64.b64decode(encoded, validate=True)
except Exception as exc:
    raise SystemExit(f"Invalid v0.1.7 patch payload: {exc}")
expected = "01bdefbb887be99f39348dfbbb39c805f22a9dc9d4eb8050e61def75af73f478"
actual = hashlib.sha256(compressed).hexdigest()
if actual != expected:
    raise SystemExit(f"v0.1.7 patch hash mismatch: {actual}")
try:
    patch = lzma.decompress(compressed)
except lzma.LZMAError as exc:
    raise SystemExit(f"Invalid v0.1.7 compressed patch: {exc}")
patch_path = Path("AIMP-UPnP-Receiver-v0.1.7-overlay.patch")
patch_path.write_bytes(patch)
subprocess.run(["git", "apply", "--whitespace=nowarn", str(patch_path)], check=True)
print("Applied v0.1.7 AIMP current-file observer, direct HTTP(S) URL hook, local/LAN/Internet source classification and media-only counters.")
