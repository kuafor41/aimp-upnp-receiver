# AIMP UPnP Receiver

Windows AIMP UPnP/DLNA MediaRenderer for control-point apps such as BubbleUPnP and Podcast Addict.

Current preview: v0.1.5. The plugin receives UPnP control commands and passes the selected media URI to AIMP. It is not a phone-storage MediaServer: offline playback of a phone-local download requires the phone app to expose the file through a reachable LAN HTTP/DLNA endpoint.

## v0.1.5
- Selected Wi-Fi/Ethernet adapter RX/TX totals and live rate using Windows interface counters. These include all traffic on that adapter, not only audio.
- Separate UPnP SSDP/HTTP control counters are retained in diagnostics.
- AIMP-local transport, seek, volume and mute changes are observed and sent as GENA events to subscribed control points.
- Privacy-safe media-source classification without logging full media URLs or signed query tokens.
- Preserves the existing renderer control path and dashboard.

See README_TR.md for setup, firewall and diagnostic instructions.
