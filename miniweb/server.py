"""Socket server with a thread pool and keep-alive."""
import argparse
import logging
import socket
from concurrent.futures import ThreadPoolExecutor

from . import response
from .app import App
from .request import BadRequest, parse

MAX_HEAD = 16_384


def handle_connection(conn, app, timeout=5.0):
    with conn:
        conn.settimeout(timeout)
        buffer = b""
        try:
            while True:
                while b"\r\n\r\n" not in buffer:
                    chunk = conn.recv(4096)
                    if not chunk or len(buffer) + len(chunk) > MAX_HEAD:
                        return
                    buffer += chunk
                head, buffer = buffer.split(b"\r\n\r\n", 1)
                try:
                    request = parse(head)
                except BadRequest as error:
                    conn.sendall(response.build(400, str(error).encode()))
                    return
                # request bodies are not supported, so close instead of reading them as a new request
                has_body = "content-length" in request.headers or "transfer-encoding" in request.headers
                keep = (request.version == "HTTP/1.1" and not has_body
                        and request.headers.get("connection", "").lower() != "close")
                try:
                    status, body, kind = app.handle(request)
                except Exception:
                    logging.exception("handler failed")
                    status, body, kind = 500, b"error", "text/plain"
                logging.info("%s %s %s", request.method, request.path, status)
                conn.sendall(response.build(status, body, kind, keep, request.method == "HEAD"))
                if not keep:
                    return
        except (socket.timeout, ConnectionError):
            pass


def serve(app, sock, workers=32):
    with ThreadPoolExecutor(max_workers=workers) as pool:
        while True:
            try:
                conn, _ = sock.accept()
            except OSError:
                return
            pool.submit(handle_connection, conn, app)


def main(argv=None):
    parser = argparse.ArgumentParser(prog="miniweb")
    parser.add_argument("--root", default="public")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
    with socket.create_server(("127.0.0.1", args.port)) as sock:
        print(f"http://127.0.0.1:{args.port}")
        serve(App(args.root), sock)


if __name__ == "__main__":
    main()
