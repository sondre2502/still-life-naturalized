#!/usr/bin/env python3
"""Tiny RCON client for the local dev server (tools/dev/ is test tooling, not part of the mod).

    python tools/dev/rcon.py "list"  "say hi"
Exit code 1 if the server cannot be reached.
"""
import socket
import struct
import sys
import time

HOST, PORT, PASSWORD = "127.0.0.1", 25575, "sls-local-test"


class Rcon:
    def __init__(self, host=HOST, port=PORT, password=PASSWORD, timeout=120):
        self.sock = socket.create_connection((host, port), timeout=timeout)
        self._id = 0
        self._send(3, password)
        rid, _, _ = self._recv()
        if rid == -1:
            raise PermissionError("RCON login failed")

    def _send(self, ptype, body):
        self._id += 1
        data = struct.pack("<ii", self._id, ptype) + body.encode("utf-8") + b"\x00\x00"
        self.sock.sendall(struct.pack("<i", len(data)) + data)

    def _recv(self):
        raw = b""
        while len(raw) < 4:
            chunk = self.sock.recv(4 - len(raw))
            if not chunk:
                raise ConnectionError("closed")
            raw += chunk
        (length,) = struct.unpack("<i", raw)
        payload = b""
        while len(payload) < length:
            payload += self.sock.recv(length - len(payload))
        rid, ptype = struct.unpack("<ii", payload[:8])
        return rid, ptype, payload[8:-2].decode("utf-8", "replace")

    def cmd(self, command: str) -> str:
        self._send(2, command)
        return self._recv()[2]

    def close(self):
        self.sock.close()


def wait_for_server(attempts=120, delay=3):
    for _ in range(attempts):
        try:
            r = Rcon()
            return r
        except (OSError, PermissionError):
            time.sleep(delay)
    raise SystemExit("server did not come up")


if __name__ == "__main__":
    try:
        r = Rcon()
    except OSError as e:
        print("cannot connect:", e)
        sys.exit(1)
    for c in sys.argv[1:]:
        print(f"> {c}\n{r.cmd(c)}")
    r.close()
