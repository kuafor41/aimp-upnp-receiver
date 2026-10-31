from pathlib import Path

def replace_once(path: Path, old: str, new: str) -> None:
    data = path.read_text(encoding="utf-8")
    count = data.count(old)
    if count != 1:
        raise SystemExit(f"{path}: expected exactly one architecture marker, found {count}")
    path.write_text(data.replace(old, new, 1), encoding="utf-8", newline="\n")

cmake = Path("CMakeLists.txt")
replace_once(
    cmake,
    'if(NOT CMAKE_SIZEOF_VOID_P EQUAL 4)\n  message(FATAL_ERROR "This project must be built as Win32/x86 for 32-bit AIMP.")\nendif()',
    'if(NOT CMAKE_SIZEOF_VOID_P EQUAL 8)\n  message(FATAL_ERROR "This project must be built as x64 for 64-bit AIMP.")\nendif()',
)

definition = Path("AIMPPlugin.def")
replace_once(
    definition,
    "    AIMPPluginGetHeader=_AIMPPluginGetHeader@4",
    "    AIMPPluginGetHeader",
)

readme = Path("README_TR.md")
replace_once(readme, "# AIMP UPnP Receiver (32-bit)", "# AIMP UPnP Receiver (64-bit)")
replace_once(readme, "**Hedef:** Windows üzerinde 32-bit AIMP", "**Hedef:** Windows üzerinde 64-bit AIMP")
replace_once(readme, "Windows x86 derlemesini", "Windows x64 derlemesini")

install = Path("INSTALL_TR.txt")
install_data = install.read_text(encoding="utf-8")
if "64-bit AIMP" not in install_data:
    install.write_text(install_data.replace("AIMP UPnP Receiver 0.1.4 Preview", "AIMP UPnP Receiver 0.1.4 Preview — 64-bit AIMP", 1), encoding="utf-8", newline="\n")

report = Path("VALIDATION_REPORT_TR.txt")
replace_once(report, "Win32 DLL derlemesi", "x64 DLL derlemesi")
replace_once(report, "PE I386", "PE AMD64 (x64)")

print("Configured x64 ABI/export, build guard and package documentation.")
