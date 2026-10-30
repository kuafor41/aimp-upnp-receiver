# AIMP UPnP Receiver (x86)

**Current source:** v0.1.2 Preview  
**Target:** 32-bit AIMP for Windows / Win32, AIMP SDK v6.00 Beta 7 (build 3090)

## v0.1.2 changes

- Implements the official `IAIMPExternalSettingsDialog` interface so the user can open the receiver settings/diagnostics from AIMP.
- Network startup failures no longer return a failed plugin initialization HRESULT. AIMP keeps the add-on loaded; HTTP and SSDP errors are shown separately.
- Adds startup/network log at `%TEMP%\AIMP-UPnP-Receiver.log`.
- Adds selectable and persistent Wi-Fi/Ethernet IPv4 interface, saved to `%APPDATA%\AIMP-UPnP-Receiver.ini`.
- Adds SSDP M-SEARCH scan on all active IPv4 interfaces, receiver restart and copy-report-plus-log actions.
- Retains correct AIMP player service acquisition through `IAIMPCore::QueryInterface` and pins SSDP multicast to the selected LAN address.

## Windows x86 build

GitHub **Actions → Build AIMP UPnP Receiver (x86)** verifies the source ZIP SHA-256, runs 14 plugin/API/network regression checks and validates all three UPnP service descriptions. It then builds Release/Win32 with Visual Studio 2022 and verifies the PE machine type is I386 and `AIMPPluginGetHeader` is exported.

The successful run's **Artifacts → AIMP-UPnP-Receiver-x86** file contains the install ZIP and Turkish instructions.

## Install and diagnose

1. Exit AIMP completely.
2. Replace `AIMP\Plugins\AIMP-UPnP-Receiver\AIMP-UPnP-Receiver.dll` with the DLL from the install ZIP.
3. Start AIMP. Open **Settings → Plugins**, select **AIMP UPnP Receiver**, and open its **Settings** button.
4. Select the Wi-Fi/Ethernet IPv4 address on the same LAN as the phone, or choose **Auto**.
5. Click **Apply / restart**, then **Scan all networks**. The scan sends real SSDP M-SEARCH requests from each active IPv4 interface.
6. **Copy report + log** puts the diagnostic report and plugin log on the clipboard.

Network endpoints: SSDP UDP 1900 / multicast 239.255.255.250; device description and SOAP control on the first available TCP port from 49152 to 49162.

**Real-device status:** CI can verify source integrity, compilation, x86 architecture and exports. The AIMP plugin-manager status and phone-to-AIMP discovery/playback still require testing on the user's PC and LAN. Do not configure router port forwarding; use only a trusted private LAN.

Official SDK: https://aimp.ru/?do=download&os=desktop&cat=sdk