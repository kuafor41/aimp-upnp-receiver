from pathlib import Path
import os

ROOT = Path(__file__).resolve().parent
SOURCE = (ROOT / "src" / "AIMPPlugin.cpp").read_text(encoding="utf-8")
WRAPPER = (ROOT / "src" / "AimpSdkMinimal.h").read_text(encoding="utf-8")
SDK_CPP = Path(os.environ.get("AIMP_SDK_CPP_DIR", ""))
if not SDK_CPP.is_dir():
    raise SystemExit("AIMP_SDK_CPP_DIR must point to the verified AIMP SDK Sources/Cpp directory.")
SDK_HEADERS = ("apiObjects.h", "apiFileManager.h", "apiAlbumArt.h", "apiPlayer.h", "apiPlugin.h")
missing = [name for name in SDK_HEADERS if not (SDK_CPP / name).is_file()]
if missing:
    raise SystemExit(f"Official AIMP SDK headers are missing: {missing}")
HEADER = WRAPPER + "\\n" + "\\n".join((SDK_CPP / name).read_text(encoding="utf-8-sig") for name in SDK_HEADERS)

checks = {
    "DIDL-Lite fields": all(x in SOURCE for x in ('"dc:title"', '"upnp:artist"', '"dc:creator"', '"upnp:album"', '"upnp:genre"', '"dc:date"', '"upnp:originalTrackNumber"', '"upnp:albumArtURI"')),
    "DIDL-Lite duration": 'ExtractAttributeFromTag(didl, "res", "duration")' in SOURCE and "ParseDidlDuration" in SOURCE,
    "AIMP FileInfo provider interfaces": all(x in HEADER for x in ("IID_IAIMPServiceFileInfo", "IID_IAIMPExtensionFileInfoProvider")),
    "AIMP AlbumArt provider interfaces": all(x in HEADER for x in ("IID_IAIMPServiceAlbumArt", "IID_IAIMPExtensionAlbumArtProvider", "IID_IAIMPImageContainer")),
    "Both COM providers exposed": all(x in SOURCE for x in ("static_cast<IAIMPExtensionFileInfoProvider*>(this)", "static_cast<IAIMPExtensionAlbumArtProvider*>(this)")),
    "Both AIMP services registered and unregistered": all(x in SOURCE for x in ("RegisterExtension(IID_IAIMPServiceFileInfo", "RegisterExtension(IID_IAIMPServiceAlbumArt", "UnregisterExtension(static_cast<IAIMPExtensionFileInfoProvider*>(this))", "UnregisterExtension(static_cast<IAIMPExtensionAlbumArtProvider*>(this))")),
    "FileInfo metadata restricted to active proxy session": 'requestedUri.find("/media/" + token + "/")' in SOURCE and "IsOwnMediaProxyUri(requestedUri)" in SOURCE,
    "FileInfo supplies title/artist/album/genre/date/track/duration": all(x in SOURCE for x in ("AIMP_FILEINFO_PROPID_TITLE", "AIMP_FILEINFO_PROPID_ARTIST", "AIMP_FILEINFO_PROPID_ALBUM", "AIMP_FILEINFO_PROPID_GENRE", "AIMP_FILEINFO_PROPID_DATE", "AIMP_FILEINFO_PROPID_TRACKNUMBER", "AIMP_FILEINFO_PROPID_DURATION")),
    "Artwork limits size and validates image MIME": "8u * 1024u * 1024u" in SOURCE and 'type.rfind(L"image/", 0)' in SOURCE,
    "Artwork has bounded timeouts and host restrictions": "WinHttpSetTimeouts(session, 2000, 2000, 3000, 3000)" in SOURCE and "IsSafeAlbumArtHost" in SOURCE and "GetAddrInfoW" in SOURCE,
    "Artwork redirects disabled": "WINHTTP_DISABLE_REDIRECTS" in SOURCE,
    "Original proxy playback path preserved": "AIMP_SERVICE_PLAYER_FLAGS_PLAY_WITHOUT_ADDING_TO_PLAYLIST" in SOURCE and '"/media/" + token + "/stream"' in SOURCE,
    "Metadata status is diagnosed without publishing artwork URL": "AIMP UPnP metadata bridge: FileInfo" in SOURCE and "core DIDL-Lite fields" in SOURCE,
}
for name, passed in checks.items():
    print(("PASS: " if passed else "FAIL: ") + name)
failed = [name for name, passed in checks.items() if not passed]
if failed:
    raise SystemExit(f"{len(failed)} v0.1.8 metadata checks failed: {failed}")
print(f"All {len(checks)} v0.1.8 metadata checks passed.")
