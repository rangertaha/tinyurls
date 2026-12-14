# Configuration

Settings come from environment variables. The command line options override
them.

| Variable             | Option             | Default                | Description                      |
|----------------------|--------------------|------------------------|----------------------------------|
| `TINYURLS_PORT`      | `-p`, `--port`     | `8888`                 | Port used for this service       |
| `TINYURLS_DATABASE`  | `-d`, `--database` | `sqlite:///db.sqlite3` | Database url (SQLAlchemy format) |
| `TINYURLS_LOG_LEVEL` |                    | `INFO`                 | Log level                        |

The tables are created on startup if they don't exist.

## PostgreSQL

Install the `postgres` extra and use a `postgresql+psycopg://` url:

```bash
pip install "tinyurls[postgres]"
TINYURLS_DATABASE=postgresql+psycopg://user:pass@localhost/tinyurls tinyurls
```

## Behind a proxy

Use `--xheaders` when the service runs behind a load balancer or reverse
proxy. Tornado then takes the client address from `X-Real-Ip` or
`X-Forwarded-For` and the scheme from `X-Scheme` or `X-Forwarded-Proto`, so the
short links it returns start with `https://` when the proxy terminates TLS.

## Docker

The image on [Docker Hub](https://hub.docker.com/r/rangertaha/tinyurls) is
built for linux/amd64 and linux/arm64. It stores the SQLite database in the
`/data` volume and listens on port 8888. It runs as a non-root user and has a
health check on `/healthz`.

```bash
docker run -p 8888:8888 -v tinyurls:/data rangertaha/tinyurls
```

Use PostgreSQL instead of SQLite:

```bash
docker run -p 8888:8888 \
  -e TINYURLS_DATABASE=postgresql+psycopg://user:pass@db/tinyurls \
  rangertaha/tinyurls
```
