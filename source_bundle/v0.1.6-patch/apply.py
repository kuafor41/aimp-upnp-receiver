from pathlib import Path
import base64
import hashlib
import lzma
import subprocess

root = Path(__file__).resolve().parent
parts = sorted(root.glob("part*.b64"))
if not parts:
    raise SystemExit("Missing v0.1.6 compressed overlay payload parts")
encoded = "".join(part.read_text(encoding="ascii").strip() for part in parts)
compressed = base64.b64decode(encoded, validate=True)
expected = "0e63167c9fcbaac0c942b812da2af885e491d7f682238a55bf6d2d1a58ff2ce7"
actual = hashlib.sha256(compressed).hexdigest()
if actual != expected:
    raise SystemExit(f"v0.1.6 overlay hash mismatch: {actual}")
patch = lzma.decompress(compressed)
patch_path = Path("AIMP-UPnP-Receiver-v0.1.6-overlay.patch")
patch_path.write_bytes(patch)
subprocess.run(["git", "apply", "--whitespace=nowarn", str(patch_path)], check=True)
print("Applied verified v0.1.6 modular UI, DLNA DMR compatibility, control-point classification and GENA telemetry overlay.")
