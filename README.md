# tinyurls

[![CI](https://github.com/rangertaha/tinyurls/actions/workflows/ci.yml/badge.svg)](https://github.com/rangertaha/tinyurls/actions/workflows/ci.yml)
[![Coverage](https://img.shields.io/endpoint?url=https://rangertaha.github.io/tinyurls/coverage.json)](https://github.com/rangertaha/tinyurls/actions/workflows/pages.yml)
[![PyPI](https://img.shields.io/pypi/v/tinyurls)](https://pypi.org/project/tinyurls/)
[![Python](https://img.shields.io/pypi/pyversions/tinyurls)](https://pypi.org/project/tinyurls/)
[![Docs](https://img.shields.io/badge/docs-github.io-blue)](https://rangertaha.github.io/tinyurls/)
[![License](https://img.shields.io/github/license/rangertaha/tinyurls)](LICENSE)
[![Docker pulls](https://img.shields.io/docker/pulls/rangertaha/tinyurls)](https://hub.docker.com/r/rangertaha/tinyurls)
[![Docker version](https://img.shields.io/docker/v/rangertaha/tinyurls?sort=semver&label=docker)](https://hub.docker.com/r/rangertaha/tinyurls)

URL shortening service to be used in a microservices environment.

It takes a long url and gives back a short link, and the short link redirects
to the long url. It's built with Tornado and SQLAlchemy, logs to stdout, and
has health and Prometheus endpoints so it runs well in Kubernetes.

* Stores urls in SQLite by default, or PostgreSQL (any SQLAlchemy database url)
* `/healthz` for liveness and readiness checks
* `/metrics` for Prometheus
* Settings from command line options or environment variables

Documentation: https://rangertaha.github.io/tinyurls/

## Requirements

* Python 3.12+
* [PostgreSQL](https://www.postgresql.org/) (optional)

## Installation

### PyPI

tinyurls is on [PyPI](https://pypi.org/project/tinyurls/).

```bash
pip install tinyurls
```

Or install it as a standalone command with [pipx](https://pipx.pypa.io/) or [uv](https://docs.astral.sh/uv/):

```bash
pipx install tinyurls
uv tool install tinyurls
```

For PostgreSQL support:

```bash
pip install "tinyurls[postgres]"
```

### Docker Hub

The image is on [Docker Hub](https://hub.docker.com/r/rangertaha/tinyurls) for linux/amd64 and linux/arm64.

```bash
docker pull rangertaha/tinyurls
docker run -p 8888:8888 -v tinyurls:/data rangertaha/tinyurls
```

Tags follow the releases, for example `latest`, `0.2` and `0.2.0`. See [Docker](#docker) for settings.

### From source

```bash
git clone https://github.com/rangertaha/tinyurls.git
cd tinyurls
pip install .
```

## Usage

```bash
tinyurls -h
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

Start the service:

```bash
tinyurls -p 9999
```

In a new terminal post the link to shorten:

```bash
curl -X POST -H "Content-Type: text/plain" --data "https://github.com/rangertaha/tinyurls" http://127.0.0.1:9999
http://127.0.0.1:9999/MQ==
```

In the browser go to `http://127.0.0.1:9999/MQ==`, or check where it goes with
`curl -I http://127.0.0.1:9999/MQ==`. Delete the link with:

```bash
curl -X DELETE http://127.0.0.1:9999/MQ==
```

## Configuration

Command line options override these environment variables.

| Variable             | Default                | Description                         |
|----------------------|------------------------|-------------------------------------|
| `TINYURLS_PORT`      | `8888`                 | Port used for this service          |
| `TINYURLS_DATABASE`  | `sqlite:///db.sqlite3` | Database url (SQLAlchemy format)    |
| `TINYURLS_LOG_LEVEL` | `INFO`                 | Log level                           |

PostgreSQL example:

```bash
TINYURLS_DATABASE=postgresql+psycopg://user:pass@localhost/tinyurls tinyurls
```

## Docker

The image stores the SQLite database in the `/data` volume and listens on port
8888. It runs as a non-root user and has a health check on `/healthz`.

Use PostgreSQL instead of SQLite:

```bash
docker run -p 8888:8888 \
  -e TINYURLS_DATABASE=postgresql+psycopg://user:pass@db/tinyurls \
  rangertaha/tinyurls
```

Use another port:

```bash
docker run -p 9999:9999 -e TINYURLS_PORT=9999 rangertaha/tinyurls
```

The service also has `/healthz` and `/metrics` endpoints. See the
[usage docs](https://rangertaha.github.io/tinyurls/usage.html) for all of them.

## Development

```bash
uv sync --group dev --extra docs
uv run pytest
uv run ruff check .
uv run mypy
```

See [CONTRIBUTING.md](CONTRIBUTING.md) for the full set of checks.

## TODO

* Authentication for deleting links. Right now anyone who knows a short link
  can delete it, so keep the service on an internal network.
* Shorter keys than base64 of the record id
* Expiring links
