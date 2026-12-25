"""Parse an HTTP/1.1 request head."""
from dataclasses import dataclass
from urllib.parse import parse_qs, unquote, urlsplit


class BadRequest(ValueError):
    pass


@dataclass
class Request:
    method: str
    path: str
    query: dict
    headers: dict
    version: str


def parse(head):
    try:
        lines = head.decode("iso-8859-1").split("\r\n")
        method, target, version = lines[0].split(" ")
    except ValueError:
        raise BadRequest("malformed request line") from None
    if version not in ("HTTP/1.0", "HTTP/1.1"):
        raise BadRequest("unsupported version")
    headers = {}
    for line in lines[1:]:
        if not line:
            continue
        name, sep, value = line.partition(":")
        if not sep or name != name.strip():
            raise BadRequest("malformed header")
        headers[name.lower()] = value.strip()
    if version == "HTTP/1.1" and "host" not in headers:
        raise BadRequest("missing Host header")
    parts = urlsplit(target)
    return Request(method, unquote(parts.path), parse_qs(parts.query), headers, version)
