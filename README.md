# miniweb

HTTP/1.1 web server written directly on sockets.

## Run

```bash
python -m miniweb.server --root public
```

## Tests

```bash
python -m unittest -v
```

Python 3.10+, standard library only.

## How it works

request.py parses requests, app.py routes and serves files safely, server.py manages connections with a thread pool.

## Limits

GET and HEAD only, no TLS. For learning, not for production.
