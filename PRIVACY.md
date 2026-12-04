# EmberDesk privacy statement

EmberDesk is a remote desktop app made by Emberloop Studio, based on the open-source
[RustDesk](https://github.com/rustdesk/rustdesk). This page explains what data it handles.

## What the app connects to

EmberDesk only works with Emberloop Studio's own server, `desk.emberloopstudio.com`. It
does not use RustDesk's public servers, and it has no user accounts, analytics, ads or
tracking.

## What the server sees

To connect two devices, the server needs to know:

- each device's EmberDesk ID and public key
- each device's IP address and network details, so the two devices can reach each other
- which ID is trying to connect to which, and when

If the two devices can't connect directly, the server relays the traffic between them.

## What stays between your devices

Your screen, keyboard and mouse input, clipboard, files and chat travel end to end
encrypted between the two devices. This is true even when they go through the relay.
The server passes the encrypted data along but can't read it. Your password for unattended
access is checked on your own device and is never sent to the server.

## What is stored

The server keeps the device registrations (ID, public key and last known address) that it
needs to put devices in touch. It does not store screen contents, files or chat.

Settings, connection history and saved passwords stay on your device.

## Source code and contact

EmberDesk's source code is public at <https://github.com/uachema/emberdesk>, under the
AGPL-3.0 licence. For questions about this statement, contact Emberloop Studio at
<https://emberloopstudio.com>.
