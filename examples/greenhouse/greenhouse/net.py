"""JSON datagrams over UDP: the sensor gateway and the PLC both speak them."""

import json
import logging
import socket
import threading

log = logging.getLogger(__name__)

MAX_DATAGRAM = 4096


def send_json(sock, addr, message):
    sock.sendto(json.dumps(message).encode(), addr)


def _decode(data, addr):
    try:
        return json.loads(data)
    except ValueError:
        log.warning("undecodable datagram from %s", addr)
        return None


def receive_pending(sock):
    """Every datagram waiting on a non-blocking socket, decoded."""
    out = []
    while True:
        try:
            data, addr = sock.recvfrom(MAX_DATAGRAM)
        except (BlockingIOError, InterruptedError):
            return out
        if (message := _decode(data, addr)) is not None:
            out.append((message, addr))


class DatagramListener:
    """Receives JSON datagrams on a port in a thread of its own and hands each to `handle`."""

    def __init__(self, port, handle, host="0.0.0.0"):
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.sock.bind((host, port))
        self.port = self.sock.getsockname()[1]
        self.handle = handle

    def start(self):
        threading.Thread(target=self._run, name=f"udp-{self.port}", daemon=True).start()
        return self

    def _run(self):
        while True:
            try:
                data, addr = self.sock.recvfrom(MAX_DATAGRAM)
            except OSError:
                return
            if (message := _decode(data, addr)) is not None:
                try:
                    self.handle(message, addr)
                except Exception:
                    log.exception("handling a datagram from %s failed", addr)
