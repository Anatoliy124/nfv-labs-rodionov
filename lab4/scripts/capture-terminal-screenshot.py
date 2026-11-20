#!/usr/bin/env python3
"""Display a saved Lab 4 transcript and save a real GNOME Terminal screenshot.

Run this script inside Ubuntu Terminal. GNOME's Screenshot portal returns the
image only after the user has selected/authorized the terminal window.
"""

from pathlib import Path
import getpass
import secrets
import socket
import sys

import gi

gi.require_version("Gio", "2.0")
from gi.repository import Gio, GLib


if len(sys.argv) != 3:
    raise SystemExit("usage: capture-terminal-screenshot.py INPUT.txt OUTPUT.png")

source = Path(sys.argv[1]).resolve()
output = Path(sys.argv[2]).resolve()
if not source.is_file():
    raise SystemExit(f"transcript not found: {source}")

home = Path.home()
working_directory = Path.cwd()
display_directory = "~" + str(working_directory.relative_to(home)) if working_directory.is_relative_to(home) else str(working_directory)
print(f"{getpass.getuser()}@{socket.gethostname()}:{display_directory}$ cat {source.name}", flush=True)
print(source.read_text(encoding="utf-8"), flush=True)
print("Сохраняю настоящий снимок Ubuntu Terminal через GNOME Screenshot Portal...", flush=True)

output.parent.mkdir(parents=True, exist_ok=True)
connection = Gio.bus_get_sync(Gio.BusType.SESSION, None)
token = "lab4shot_" + secrets.token_hex(6)
sender = connection.get_unique_name().lstrip(":").replace(".", "_")
request_path = f"/org/freedesktop/portal/desktop/request/{sender}/{token}"
loop = GLib.MainLoop()
completed = {"ok": False}


def on_response(_connection, _sender, _path, _interface, _signal, parameters, _data):
    response, results = parameters.unpack()
    if response == 0 and "uri" in results:
        Gio.File.new_for_uri(results["uri"]).copy(
            Gio.File.new_for_path(str(output)), Gio.FileCopyFlags.OVERWRITE, None, None
        )
        print(f"Снимок сохранён: {output}", flush=True)
        completed["ok"] = True
    else:
        print(f"GNOME не сохранил снимок (response={response}).", flush=True)
    loop.quit()


subscription = connection.signal_subscribe(
    None,
    "org.freedesktop.portal.Request",
    "Response",
    request_path,
    None,
    Gio.DBusSignalFlags.NONE,
    on_response,
    None,
)
options = {
    "handle_token": GLib.Variant("s", token),
    "interactive": GLib.Variant("b", True),
}
reply = connection.call_sync(
    "org.freedesktop.portal.Desktop",
    "/org/freedesktop/portal/desktop",
    "org.freedesktop.portal.Screenshot",
    "Screenshot",
    GLib.Variant("(sa{sv})", ("", options)),
    GLib.VariantType.new("(o)"),
    Gio.DBusCallFlags.NONE,
    10000,
    None,
)
handle = reply.unpack()[0]
if handle != request_path:
    connection.signal_unsubscribe(subscription)
    subscription = connection.signal_subscribe(
        None,
        "org.freedesktop.portal.Request",
        "Response",
        handle,
        None,
        Gio.DBusSignalFlags.NONE,
        on_response,
        None,
    )

GLib.timeout_add_seconds(
    90,
    lambda: (print("Истекло время ожидания GNOME Screenshot Portal.", flush=True), loop.quit(), False)[-1],
)
loop.run()
connection.signal_unsubscribe(subscription)
sys.exit(0 if completed["ok"] else 1)
