"""URL shortening service to be used in a microservices environment."""

from importlib.metadata import PackageNotFoundError, version

try:
    __version__ = version("tinyurls")
except PackageNotFoundError:
    __version__ = "0.0.0"
