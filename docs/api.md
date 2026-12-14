# API

The service can also be started from Python code with
{func}`tinyurls.service.make_app`.

```python
import tornado.ioloop
from tinyurls.service import make_app

app = make_app("sqlite:///links.db")
app.listen(8888)
tornado.ioloop.IOLoop.current().start()
```

## tinyurls.service

```{eval-rst}
.. automodule:: tinyurls.service
   :members: make_app, main, Metrics
```

## tinyurls.models

```{eval-rst}
.. automodule:: tinyurls.models
   :members: URL, encode_key, decode_key, get_engine
```
