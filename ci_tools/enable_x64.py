from pathlib import Path

def replace_once(path: Path, old: str, new: str) -> None:
    data = path.read_text(encoding="utf-8")
    count = data.count(old)
    if count != 1:
        raise SystemExit(f"{path}: expected exactly one architecture marker, found {count}: {old!r}")
    path.write_text(data.replace(old, new, 1), encoding="utf-8", newline="\n")

cmake = Path("CMakeLists.txt")
replace_once(
    cmake,
    'if(NOT CMAKE_SIZEOF_VOID_P EQUAL 4)\n  message(FATAL_ERROR "This project must be built as Win32/x86 for 32-bit AIMP.")\nendif()',
    'if(NOT CMAKE_SIZEOF_VOID_P EQUAL 8)\n  message(FATAL_ERROR "This project must be built as x64 for 64-bit AIMP.")\nendif()',
)
definition = Path("AIMPPlugin.def")
replace_once(definition, "    AIMPPluginGetHeader=_AIMPPluginGetHeader@4", "    AIMPPluginGetHeader")

readme = Path("README_TR.md")
replace_once(readme, "# AIMP UPnP Receiver (32-bit)", "# AIMP UPnP Receiver (64-bit)")
replace_once(readme, "**Hedef:** Windows üzerinde 32-bit AIMP", "**Hedef:** Windows üzerinde 64-bit AIMP")
replace_once(readme, "Windows x86 derlemesini", "Windows x64 derlemesini")

install = Path("INSTALL_TR.txt")
install_data = install.read_text(encoding="utf-8")
if "64-bit AIMP" not in install_data:
    candidates = ("AIMP UPnP Receiver 0.1.5 Preview", "AIMP UPnP Receiver 0.1.4 Preview")
    matched = [marker for marker in candidates if install_data.count(marker) == 1]
    if len(matched) != 1:
        raise SystemExit(f"{install}: expected one version heading to mark x64, found {matched}")
    install.write_text(install_data.replace(matched[0], matched[0] + " — 64-bit AIMP", 1), encoding="utf-8", newline="\n")

report = Path("VALIDATION_REPORT_TR.txt")
report_data = report.read_text(encoding="utf-8")
markers = (("Win32 DLL derlemesi", "x64 DLL derlemesi"), ("x86 DLL derlemesi", "x64 DLL derlemesi"))
matched = [(old, new) for old, new in markers if report_data.count(old) == 1]
if len(matched) != 1:
    raise SystemExit(f"{report}: expected one x86/Win32 build marker, found {matched}")
report_data = report_data.replace(matched[0][0], matched[0][1], 1)
if report_data.count("PE I386") != 1:
    raise SystemExit(f"{report}: expected one PE I386 marker, found {report_data.count('PE I386')}")
report_data = report_data.replace("PE I386", "PE AMD64 (x64)", 1)
report.write_text(report_data, encoding="utf-8", newline="\n")
print("Configured x64 ABI/export, build guard and package documentation.")
