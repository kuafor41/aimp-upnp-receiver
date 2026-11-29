from pathlib import Path

path = Path("src/AIMPPlugin.cpp")
source = path.read_text(encoding="utf-8")

replacements = (
    ("    std::mutex m_stateMutex;", "    mutable std::mutex m_stateMutex;"),
    (
        "    std::string CurrentUri() { std::lock_guard<std::mutex> l(m_stateMutex); return m_currentUri; }",
        "    std::string CurrentUri() const { std::lock_guard<std::mutex> l(m_stateMutex); return m_currentUri; }",
    ),
)
for old, new in replacements:
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"Expected exactly one source marker, found {count}: {old}")
    source = source.replace(old, new, 1)

path.write_text(source, encoding="utf-8", newline="\n")
print("Applied v0.1.5 const-correct media URI diagnostic accessor.")
