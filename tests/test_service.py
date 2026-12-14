import base64
import importlib
from importlib.metadata import version
from unittest import mock

import pytest
import tornado.ioloop
import tornado.web
from tornado.testing import AsyncHTTPTestCase

import tinyurls
from tinyurls import settings
from tinyurls.models import MAX_ID, MAX_URL_LENGTH, decode_key, encode_key
from tinyurls.service import main, make_app

LONG = "https://www.example.com/search?q=tornado+logging&source=test"


class ServiceTest(AsyncHTTPTestCase):
    def get_app(self):
        return make_app("sqlite://")

    def tearDown(self):
        self._app.settings["engine"].dispose()
        super().tearDown()

    def shorten(self, url=LONG):
        return self.fetch("/", method="POST", body=url)

    def test_usage(self):
        res = self.fetch("/")
        assert res.code == 200
        assert b"curl -X POST" in res.body

    def test_create_and_redirect(self):
        res = self.shorten()
        assert res.code == 200
        short = res.body.decode()
        key = short.rsplit("/", 1)[1]
        assert key == encode_key(1)

        res = self.fetch(f"/{key}", follow_redirects=False)
        assert res.code == 302
        assert res.headers["Location"] == LONG

    def test_head(self):
        key = self.shorten().body.decode().rsplit("/", 1)[1]
        res = self.fetch(f"/{key}", method="HEAD", follow_redirects=False)
        assert res.code == 302
        assert res.headers["Location"] == LONG
        assert self.fetch(f"/{encode_key(99)}", method="HEAD").code == 404
        assert b"tinyurls_redirects_total 0.0" in self.fetch("/metrics").body

    def test_same_url_same_key(self):
        assert self.shorten().body == self.shorten().body

    def test_invalid_url(self):
        assert self.shorten("not a url").code == 400

    def test_url_too_long(self):
        # PostgreSQL rejects values longer than the column with an error.
        url = "https://www.example.com/" + "a" * MAX_URL_LENGTH
        assert self.shorten(url).code == 400
        url = "https://www.example.com/" + "a" * (MAX_URL_LENGTH - 24)
        assert self.shorten(url).code == 200

    def test_unknown_and_bad_keys(self):
        assert self.fetch(f"/{encode_key(99)}").code == 404
        assert self.fetch("/!!notbase64").code == 404
        assert self.fetch("/YWJj").code == 404  # valid base64, not a number
        # Ids over the column's range make the database driver raise.
        too_big = base64.b64encode(b"9" * 20).decode()
        assert self.fetch(f"/{too_big}").code == 404
        assert self.fetch(f"/{too_big}", method="DELETE").code == 404

    def test_delete(self):
        key = self.shorten().body.decode().rsplit("/", 1)[1]
        assert self.fetch(f"/{key}", method="DELETE").code == 200
        assert self.fetch(f"/{key}", follow_redirects=False).code == 404
        assert self.fetch(f"/{key}", method="DELETE").code == 404

    def test_unsupported_method(self):
        with self.assertNoLogs("tornado.application", level="ERROR"):
            res = self.fetch("/", method="PROPFIND", allow_nonstandard_methods=True)
        assert res.code == 405

    def test_health(self):
        res = self.fetch("/healthz")
        assert res.code == 200
        assert b'"status": "ok"' in res.body

    def test_metrics(self):
        self.shorten()
        res = self.fetch("/metrics")
        assert res.code == 200
        assert b"tinyurls_created_total 1.0" in res.body


def test_key_round_trip():
    for id in (1, 42, 123456789):
        assert decode_key(encode_key(id)) == id


def test_max_id():
    assert decode_key(encode_key(MAX_ID)) == MAX_ID
    assert decode_key(encode_key(MAX_ID + 1)) is None


def test_non_canonical_keys():
    for raw in (b"01", b" 1", b"1 ", b"1_0", b"+1", b"-1", b"0", b""):
        assert decode_key(base64.b64encode(raw).decode()) is None


def test_old_keys_still_work():
    # Keys made by the 0.0.x releases.
    assert decode_key("Mg==") == 2


def test_version_flag(capsys):
    with pytest.raises(SystemExit):
        main(["--version"])
    assert capsys.readouterr().out.strip() == tinyurls.__version__


def test_version_matches_metadata():
    assert tinyurls.__version__ == version("tinyurls")


def test_main_starts_server(monkeypatch, tmp_path):
    listened = {}

    def listen(self, port, **kwargs):
        listened.update(port=port, **kwargs)
        self.settings["engine"].dispose()

    monkeypatch.setattr(tornado.web.Application, "listen", listen)
    loop = mock.Mock()
    monkeypatch.setattr(tornado.ioloop.IOLoop, "current", lambda: loop)
    database = f"sqlite:///{tmp_path / 'test.db'}"
    main(["-p", "9999", "-d", database, "--xheaders"])
    assert listened == {"port": 9999, "xheaders": True}
    loop.start.assert_called_once()
    assert (tmp_path / "test.db").exists()


def test_settings_from_environment(monkeypatch):
    monkeypatch.setenv("TINYURLS_PORT", "9000")
    monkeypatch.setenv("TINYURLS_DATABASE", "sqlite://")
    monkeypatch.setenv("TINYURLS_LOG_LEVEL", "DEBUG")
    try:
        importlib.reload(settings)
        assert settings.HTTP_PORT == 9000
        assert settings.DATABASE == "sqlite://"
        assert settings.LOG_LEVEL == "DEBUG"
    finally:
        monkeypatch.undo()
        importlib.reload(settings)
