"""Default settings. Each one can be set with an environment variable."""

import os

HTTP_PORT = int(os.environ.get("TINYURLS_PORT", "8888"))

DATABASE = os.environ.get("TINYURLS_DATABASE", "sqlite:///db.sqlite3")

LOG_LEVEL = os.environ.get("TINYURLS_LOG_LEVEL", "INFO")
