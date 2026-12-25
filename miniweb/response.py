from email.utils import formatdate

REASONS = {200: "OK", 400: "Bad Request", 403: "Forbidden", 404: "Not Found", 405: "Method Not Allowed", 500: "Internal Server Error"}


def build(status, body=b"", content_type="text/plain; charset=utf-8", keep_alive=False, head_only=False):
    head = [f"HTTP/1.1 {status} {REASONS[status]}", f"Date: {formatdate(usegmt=True)}", "Server: miniweb",
            f"Content-Type: {content_type}", f"Content-Length: {len(body)}", "X-Content-Type-Options: nosniff",
            f"Connection: {'keep-alive' if keep_alive else 'close'}"]
    return ("\r\n".join(head) + "\r\n\r\n").encode("ascii") + (b"" if head_only else body)
