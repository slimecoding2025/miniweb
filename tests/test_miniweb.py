import socket
import threading
import unittest

from miniweb.app import App
from miniweb.request import BadRequest, parse
from miniweb.server import handle_connection


def talk(raw):
    client, server = socket.socketpair()
    thread = threading.Thread(target=handle_connection, args=(server, App("public"), 1.0))
    thread.start()
    client.sendall(raw)
    data = b""
    while chunk := client.recv(4096):
        data += chunk
    thread.join()
    client.close()
    return data


class MiniwebTests(unittest.TestCase):
    def test_static_file(self):
        reply = talk(b"GET / HTTP/1.1\r\nHost: x\r\nConnection: close\r\n\r\n")
        self.assertIn(b"200 OK", reply)
        self.assertIn(b"It works", reply)

    def test_path_traversal_blocked(self):
        reply = talk(b"GET /%2e%2e/%2e%2e/etc/passwd HTTP/1.1\r\nHost: x\r\nConnection: close\r\n\r\n")
        self.assertIn(b"403 Forbidden", reply)

    def test_two_requests_on_one_connection(self):
        reply = talk(b"GET /api/health HTTP/1.1\r\nHost: x\r\n\r\nGET /nope HTTP/1.1\r\nHost: x\r\nConnection: close\r\n\r\n")
        self.assertIn(b'"status": "ok"', reply)
        self.assertIn(b"404 Not Found", reply)

    def test_missing_host(self):
        with self.assertRaises(BadRequest):
            parse(b"GET / HTTP/1.1")


if __name__ == "__main__":
    unittest.main()
