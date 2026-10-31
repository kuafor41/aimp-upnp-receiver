from pathlib import Path

def replace_once(path: Path, old: str, new: str) -> None:
    content = path.read_text(encoding="utf-8")
    count = content.count(old)
    if count != 1:
        raise SystemExit(f"{path}: expected exactly one x64 documentation marker, found {count}: {old!r}")
    path.write_text(content.replace(old, new, 1), encoding="utf-8", newline="\n")

replace_once(Path("README_TR.md"),
    "**Hedef:** Windows üzerindeki AIMP (x86 / 32-bit ana kullanım)",
    "**Hedef:** Windows üzerindeki AIMP (x64 / 64-bit kullanım)")
replace_once(Path("README_TR.md"), "Windows x86 DLL derlemesini", "Windows x64 DLL derlemesini")
replace_once(Path("INSTALL_TR.txt"),
    "AIMP UPnP Receiver 0.1.7 Preview — Kurulum",
    "AIMP UPnP Receiver 0.1.7 Preview — 64-bit AIMP — Kurulum")
replace_once(Path("VALIDATION_REPORT_TR.txt"),
    "AIMP UPnP Receiver 0.1.7 Preview — Doğrulama Notu",
    "AIMP UPnP Receiver 0.1.7 Preview — 64-bit Doğrulama Notu")
replace_once(Path("VALIDATION_REPORT_TR.txt"),
    "Windows 2022 / Visual Studio 2022 x86 DLL derlemesi, PE I386",
    "Windows 2022 / Visual Studio 2022 x64 DLL derlemesi, PE AMD64")
print("Wrote v0.1.7 x64-specific package documentation.")
