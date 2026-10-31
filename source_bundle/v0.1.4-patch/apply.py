from pathlib import Path
import base64, hashlib, lzma, subprocess

root = Path(__file__).resolve().parent
chunks = sorted(root.glob("chunk*.b64"))
tail = [root / "part03.b64", root / "part04.b64"]
if not chunks or not all(p.is_file() for p in tail):
    raise SystemExit("Incomplete v0.1.4 patch payload")
encoded = "".join(p.read_text(encoding="ascii").strip() for p in chunks + tail)
compressed = base64.b64decode(encoded, validate=True)
expected = "50c86e7a79ca3ad12fad5bab76098c8361b09f655a1dbbf9dd43698cca84eb14"
actual = hashlib.sha256(compressed).hexdigest()
if actual != expected:
    raise SystemExit(f"v0.1.4 overlay hash mismatch: {actual}")
patch = lzma.decompress(compressed)
patch_path = Path("AIMP-UPnP-Receiver-v0.1.4-overlay.patch")
patch_path.write_bytes(patch)
subprocess.run(["git", "apply", "--whitespace=nowarn", str(patch_path)], check=True)
print("Applied verified v0.1.4 dashboard, traffic and diagnostics overlay.")
