from pathlib import Path
import base64
import hashlib
import lzma
import subprocess

root = Path(__file__).resolve().parent
parts = sorted(root.glob("part*.b64"))
if len(parts) != 8:
    raise SystemExit("Expected 8 v0.1.6 patch parts; found %d" % len(parts))
encoded = "".join(part.read_text(encoding="ascii").strip() for part in parts)
try:
    compressed = base64.b64decode(encoded, validate=True)
except Exception as exc:
    raise SystemExit(f"Invalid v0.1.6 patch payload: {exc}")
expected = "0e0cf22d674af38f614115c2e46b9484b585b8c654d16c4bd7ffc21539871685"
actual = hashlib.sha256(compressed).hexdigest()
if actual != expected:
    raise SystemExit(f"v0.1.6 patch hash mismatch: {actual}")
try:
    patch = lzma.decompress(compressed)
except lzma.LZMAError as exc:
    raise SystemExit(f"Invalid v0.1.6 compressed patch: {exc}")
patch_path = Path("AIMP-UPnP-Receiver-v0.1.6-overlay.patch")
patch_path.write_bytes(patch)
subprocess.run(["git", "apply", "--whitespace=nowarn", str(patch_path)], check=True)
print("Applied v0.1.6 integrated dashboard, DLNA DMR, media-session-only RX/TX, loopback relay and GENA overlay.")
