# Usage

## Installation

From [PyPI](https://pypi.org/project/tinyurls/):

```bash
pip install tinyurls
```

With PostgreSQL support:

```bash
pip install "tinyurls[postgres]"
```

## Running the service

```console
$ tinyurls -h
usage: tinyurls [-h] [-p PORT] [-d DATABASE] [--xheaders] [-V]

URL shortening service to be used in a microservices environment.

options:
  -h, --help            show this help message and exit
  -p, --port PORT       Port used for this service
  -d, --database DATABASE
                        Database url (SQLAlchemy format)
  --xheaders            Trust X-Forwarded-* headers (when running behind a
                        proxy)
  -V, --version         show program's version number and exit
```

`python -m tinyurls` works the same way.

## Endpoints

`POST /` with the long url as the request body creates a short link and
returns it. Posting the same url again returns the same link. Invalid urls
and urls longer than 4000 characters get a 400.

```console
$ curl -X POST -H "Content-Type: text/plain" --data "https://github.com/rangertaha/tinyurls" http://127.0.0.1:9999
http://127.0.0.1:9999/MQ==
```

`GET /<key>` (or `HEAD`) redirects to the long url with a 302, or returns 404
for an unknown key. `GET /` returns an example `curl` command.

```console
$ curl -I http://127.0.0.1:9999/MQ==
HTTP/1.1 302 Found
Server: TornadoServer/6.6.2
Content-Type: text/html; charset=UTF-8
Location: https://github.com/rangertaha/tinyurls
```

`DELETE /<key>` deletes the link.

```console
$ curl -X DELETE http://127.0.0.1:9999/MQ==
Successfully deleted url
```

`GET /healthz` returns the status and version, for liveness and readiness
checks.

```console
$ curl http://127.0.0.1:9999/healthz
{"status": "ok", "version": "0.2.0"}
```

`GET /metrics` returns Prometheus metrics. The service counts created links
(`tinyurls_created_total`), redirects (`tinyurls_redirects_total`), lookups of
unknown keys (`tinyurls_not_found_total`) and rejected urls
(`tinyurls_invalid_total`).

## Short keys

A short key is the base64 of the record id, so the first link is `MQ==`
(`1`), the second `Mg==` (`2`) and so on. Keys made by 0.0.3 and later
releases still work.

Anyone who can reach the service can delete a link, so keep it on an internal
network.
