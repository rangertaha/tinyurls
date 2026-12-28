# Changelog

All notable changes to this project are documented here. The format is based
on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project
uses [Semantic Versioning](https://semver.org/).

## [Unreleased]

### Added
- A Makefile for local development. Run `make` to list targets or `make check` to run the CI checks locally.

## [0.2.0] - 2026-12-13

### Added
- `HEAD` requests on short links, so link checkers and `curl -I` work.
- Documentation site at https://rangertaha.github.io/tinyurls/.

### Changed
- Requires Tornado 6.6 and SQLAlchemy 2.1. Built with hatchling.
- The Docker image uses Python 3.14.

### Fixed
- A short key that decoded to a number too big for the database returned a
  500 error instead of 404.
- Keys like base64 of `01` or `1_0` resolved to existing links, so one link
  had more than one key.
- Requests with unsupported HTTP methods logged an `AttributeError`.
- Urls longer than 4000 characters returned a 500 error on PostgreSQL. They
  get a 400 now.

## [0.1.1] - 2026-12-13

### Fixed
- Removed the invalid `Framework :: Tornado` classifier that stopped the
  0.1.0 upload to PyPI. 0.1.0 was only published as a Docker image.

## [0.1.0] - 2026-12-13

### Added
- `/healthz` endpoint for liveness and readiness checks.
- `/metrics` endpoint with Prometheus counters for created links, redirects,
  unknown keys and invalid urls (it was a stub before).
- Settings from environment variables (`TINYURLS_PORT`, `TINYURLS_DATABASE`,
  `TINYURLS_LOG_LEVEL`).
- `--xheaders` option for running behind a proxy, and `--version`.
- PostgreSQL support with the `postgres` extra.
- Tests, CI, Dockerfile and release workflows for PyPI and Docker Hub.

### Changed
- Requires Python 3.12+, Tornado 6.5, SQLAlchemy 2.0.
- Moved packaging from `setup.py` to `pyproject.toml`; the `tinyurls` command
  is now an entry point.
- The database engine is created once at startup instead of on every request,
  and each request's session is closed when the request finishes.
- Logs go to stdout.

### Fixed
- Posted urls were saved as bytes instead of text.
- Invalid short keys returned a 500 error instead of 404.
- Command line arguments were parsed on import, which broke importing the
  package from other code.

### Removed
- The unused Fluentd and pycodestyle dependencies.

## [0.0.3] - 2018-08-06

- Short keys are base64 of the record id instead of an md5 hash.
