"""URL shortening service to be used in a microservices environment."""

import argparse
import logging

import tornado.ioloop
import tornado.web
import validators
from prometheus_client import (
    CONTENT_TYPE_LATEST,
    CollectorRegistry,
    Counter,
    generate_latest,
)
from sqlalchemy.orm import Session, sessionmaker

from . import __version__
from .models import MAX_URL_LENGTH, URL, decode_key, get_engine
from .settings import DATABASE, HTTP_PORT, LOG_LEVEL

logger = logging.getLogger("tinyurls")


class Metrics:
    """Prometheus counters, kept in their own registry per app."""

    def __init__(self) -> None:
        self.registry = CollectorRegistry()
        self.created = Counter(
            "tinyurls_created", "Short urls created", registry=self.registry
        )
        self.redirects = Counter(
            "tinyurls_redirects", "Redirects to long urls", registry=self.registry
        )
        self.not_found = Counter(
            "tinyurls_not_found", "Lookups for unknown keys", registry=self.registry
        )
        self.invalid = Counter(
            "tinyurls_invalid", "Rejected invalid urls", registry=self.registry
        )


class MetricsHandler(tornado.web.RequestHandler):
    def get(self) -> None:
        metrics: Metrics = self.settings["metrics"]
        self.set_header("Content-Type", CONTENT_TYPE_LATEST)
        self.write(generate_latest(metrics.registry))


class HealthHandler(tornado.web.RequestHandler):
    def get(self) -> None:
        self.write({"status": "ok", "version": __version__})


class ShortHandler(tornado.web.RequestHandler):
    """Creates short urls, redirects to long urls and deletes them."""

    session: Session

    def initialize(self) -> None:
        # Not in prepare(): Tornado skips prepare() for unsupported methods
        # but still calls on_finish().
        self.session = self.settings["sessions"]()
        self.metrics: Metrics = self.settings["metrics"]

    def on_finish(self) -> None:
        self.session.close()

    def lookup(self, key: str) -> URL | None:
        id = decode_key(key)
        if id is None:
            return None
        return self.session.get(URL, id)

    def short_url(self, record: URL) -> str:
        return f"{self.request.protocol}://{self.request.host}/{record.key()}"

    def get(self, key: str) -> None:
        """Redirects to the long url, or shows how to use the service."""
        if not key:
            self.write(
                'curl -X POST -H "Content-Type: text/plain" --data '
                f'"http://www.example.com/a-long-url" '
                f"{self.request.protocol}://{self.request.host}\n"
            )
            return

        record = self.lookup(key)
        if record is None:
            self.metrics.not_found.inc()
            raise tornado.web.HTTPError(404, reason="Not Found")
        if self.request.method == "GET":
            self.metrics.redirects.inc()
        self.redirect(record.url)

    def head(self, key: str) -> None:
        """Same as GET, for link checkers and `curl -I`. Not counted as a
        redirect in the metrics."""
        self.get(key)

    def post(self, key: str) -> None:
        """Creates a short url for the long url in the request body."""
        url = self.request.body.decode("utf-8", errors="replace").strip()
        if len(url) > MAX_URL_LENGTH or not validators.url(url):
            self.metrics.invalid.inc()
            raise tornado.web.HTTPError(400, reason="Invalid URL")

        record = self.session.query(URL).filter(URL.url == url).first()
        if record is None:
            record = URL(url=url)
            self.session.add(record)
            self.session.commit()
            self.metrics.created.inc()
            logger.info("created %s for %s", record.key(), url)
        self.write(self.short_url(record))

    def delete(self, key: str) -> None:
        """Deletes a short url."""
        record = self.lookup(key)
        if record is None:
            raise tornado.web.HTTPError(404, reason="Not Found")
        self.session.delete(record)
        self.session.commit()
        logger.info("deleted %s", key)
        self.write("Successfully deleted url")


def make_app(database: str = DATABASE) -> tornado.web.Application:
    """Creates the Tornado application, and the tables if they don't exist.

    Args:
        database: SQLAlchemy database url.
    """
    engine = get_engine(database)
    return tornado.web.Application(
        [
            (r"/metrics", MetricsHandler),
            (r"/healthz", HealthHandler),
            (r"/(.*)", ShortHandler),
        ],
        engine=engine,
        sessions=sessionmaker(bind=engine),
        metrics=Metrics(),
    )


def main(argv: list[str] | None = None) -> None:
    """Command line entry point. Starts the service and blocks."""
    parser = argparse.ArgumentParser(prog="tinyurls", description=__doc__)
    parser.add_argument(
        "-p", "--port", type=int, default=HTTP_PORT, help="Port used for this service"
    )
    parser.add_argument(
        "-d", "--database", default=DATABASE, help="Database url (SQLAlchemy format)"
    )
    parser.add_argument(
        "--xheaders",
        action="store_true",
        help="Trust X-Forwarded-* headers (when running behind a proxy)",
    )
    parser.add_argument("-V", "--version", action="version", version=__version__)
    args = parser.parse_args(argv)

    logging.basicConfig(
        level=LOG_LEVEL, format="%(asctime)s %(levelname)s %(name)s %(message)s"
    )
    app = make_app(args.database)
    app.listen(args.port, xheaders=args.xheaders)
    logger.info("tinyurls %s listening on port %d", __version__, args.port)
    tornado.ioloop.IOLoop.current().start()


if __name__ == "__main__":
    main()
