from pathlib import Path

SOURCE = Path("src/AIMPPlugin.cpp")
README = Path("README_TR.md")
INSTALL = Path("INSTALL_TR.txt")
VALIDATION = Path("VALIDATION_REPORT_TR.txt")


def replace_once(content: str, old: str, new: str, label: str) -> str:
    count = content.count(old)
    if count != 1:
        raise SystemExit(f"{label}: expected exactly one anchor, found {count}")
    return content.replace(old, new, 1)


source = SOURCE.read_text(encoding="utf-8")

detail_marker = """const char* MediaSourceDetail(MediaSourceKind kind) {
    switch (kind) {
    case MediaSourceKind::LocalFile: return "File stored on this PC; network audio RX/TX is not applicable.";
    case MediaSourceKind::LocalNetwork: return "Phone, NAS or HTTP/DLNA media server on the local network.";
    case MediaSourceKind::Internet: return "Public host or Internet audio stream.";
    case MediaSourceKind::Unknown: return "Protocol or address could not be classified safely.";
    default: return "No current media address has been detected.";
    }
}
"""
endpoint_helper = r'''
// Return the actual HTTP(S) origin/path for diagnostics while omitting credentials,
// signed query parameters and fragments. Long paths are shortened to avoid exposing
// opaque one-time tokens embedded in path segments (e.g. /b64/<payload>).
std::string MediaEndpointForDisplay(const std::string& uri) {
    if (uri.empty()) return "NOT SET";
    const size_t schemeEnd = uri.find("://");
    if (schemeEnd == std::string::npos) return "Non-HTTP source (path hidden)";
    const std::string scheme = Lower(uri.substr(0, schemeEnd));
    if (scheme != "http" && scheme != "https") return "Non-HTTP source (path hidden)";

    const size_t authorityStart = schemeEnd + 3;
    const size_t authorityEnd = uri.find_first_of("/?#", authorityStart);
    std::string authority = uri.substr(authorityStart,
        authorityEnd == std::string::npos ? std::string::npos : authorityEnd - authorityStart);
    const size_t userInfo = authority.rfind('@');
    if (userInfo != std::string::npos) authority.erase(0, userInfo + 1);
    if (authority.empty()) return "Unparseable HTTP(S) endpoint";

    std::string path = "/";
    if (authorityEnd != std::string::npos && uri[authorityEnd] == '/') {
        const size_t pathEnd = uri.find_first_of("?#", authorityEnd);
        path = uri.substr(authorityEnd,
            pathEnd == std::string::npos ? std::string::npos : pathEnd - authorityEnd);
    }
    if (path.size() > 72) path = path.substr(0, 69) + "...";
    for (char& ch : authority) {
        const unsigned char value = static_cast<unsigned char>(ch);
        if (value < 0x20 || value == 0x7f) ch = '_';
    }
    for (char& ch : path) {
        const unsigned char value = static_cast<unsigned char>(ch);
        if (value < 0x20 || value == 0x7f) ch = '_';
    }
    return scheme + "://" + authority + path + "  [credentials/query/fragment omitted]";
}
'''
if source.count(detail_marker) == 1:
    source = source.replace(detail_marker, detail_marker + endpoint_helper, 1)
elif source.count("std::string MediaEndpointForDisplay(const std::string& uri)") != 1:
    raise SystemExit("Could not find unique MediaSourceDetail insertion point")

report_anchor = """        out << "Media source classification: " << MediaSourceLabel(sourceKind) << " (" << MediaSourceDetail(sourceKind) << ")\\r\\n";
"""
report_replacement = report_anchor + """        out << "Media source endpoint (credentials/query/fragment omitted): " << MediaEndpointForDisplay(currentUri) << "\\r\\n";
"""
if source.count(report_anchor) == 1:
    source = source.replace(report_anchor, report_replacement, 1)
elif source.count('out << "Media source endpoint (credentials/query/fragment omitted): "') != 1:
    raise SystemExit("Could not find unique diagnostics endpoint line")

dashboard_anchor = """            const std::wstring mediaSourceValue = Utf8ToWide(MediaSourceLabel(mediaSourceKind));
            const std::wstring mediaSourceDetail = Utf8ToWide(MediaSourceDetail(mediaSourceKind));
"""
dashboard_replacement = """            const std::wstring mediaSourceValue = Utf8ToWide(MediaSourceLabel(mediaSourceKind));
            const std::string mediaSourceEndpoint = MediaEndpointForDisplay(currentMediaUri);
            const std::wstring mediaSourceDetail = Utf8ToWide(
                (mediaSourceKind == MediaSourceKind::LocalNetwork || mediaSourceKind == MediaSourceKind::Internet)
                    ? mediaSourceEndpoint : MediaSourceDetail(mediaSourceKind));
"""
if source.count(dashboard_anchor) == 1:
    source = source.replace(dashboard_anchor, dashboard_replacement, 1)
elif source.count("const std::string mediaSourceEndpoint = MediaEndpointForDisplay(currentMediaUri);") != 1:
    raise SystemExit("Could not find unique dashboard Media Source detail block")

# The CI script is deliberately idempotent and verifies every required output path.
required = (
    "std::string MediaEndpointForDisplay(const std::string& uri)",
    "credentials/query/fragment omitted",
    'out << "Media source endpoint (credentials/query/fragment omitted): "',
    "const std::string mediaSourceEndpoint = MediaEndpointForDisplay(currentMediaUri);",
)
for marker in required:
    if source.count(marker) < 1:
        raise SystemExit(f"Media endpoint display validation failed: missing {marker!r}")
SOURCE.write_text(source, encoding="utf-8", newline="\n")

def update_doc(path: Path, title_marker: str, section_marker: str, section: str) -> None:
    if not path.exists():
        raise SystemExit(f"Required package documentation is missing: {path}")
    content = path.read_text(encoding="utf-8")
    if section_marker not in content:
        raise SystemExit(f"{path}: expected v0.1.7 section marker was not found")
    if "MEDIA SOURCE ENDPOINT" in content:
        return
    content = content.replace(section_marker, section_marker + "\n" + section, 1)
    path.write_text(content, encoding="utf-8", newline="\n")

endpoint_doc = """MEDIA SOURCE ENDPOINT:
- Tanı raporunda ve Media Source kartının alt satırında AIMP'in açtığı gerçek HTTP(S) kaynak adresinin şeması, IP/alan adı, portu ve kısaltılmış yolu gösterilir.
- URL kullanıcı adı/parolası, imzalı sorgu parametreleri (?query) ve fragment bölümü gösterilmez.
- Örnek: http://10.0.0.142:57645/b64/...  -> LOCAL NETWORK.
- Bu adres AIMP'in bağlandığı ilk HTTP(S) kaynağıdır; telefon uygulamasının kendi arka planda internetten veri alıp almadığını tek başına kanıtlamaz.
"""
update_doc(README, "**Sürüm:** 0.1.7 Preview", "## 0.1.7 — Doğrudan AIMP URL izleme ve Media Source ayrımı", endpoint_doc)
update_doc(INSTALL, "AIMP UPnP Receiver 0.1.7 Preview", "MEDIA SOURCE AYRIMI:", endpoint_doc)
validation_content = VALIDATION.read_text(encoding="utf-8")
validation_markers = ("0.1.7 değişiklikleri:", "0.1.7 kaynak izleme ve Media Source ayrımı:")
validation_marker = next((marker for marker in validation_markers if marker in validation_content), None)
if validation_marker is None:
    raise SystemExit("VALIDATION_REPORT_TR.txt: no v0.1.7 section marker found")
update_doc(VALIDATION, "AIMP UPnP Receiver 0.1.7 Preview", validation_marker, endpoint_doc)

print("Added privacy-safe source endpoint display to diagnostics and Media Source card; updated package documentation.")
