# tinyurls

URL shortening service to be used in a microservices environment.

It takes a long url and gives back a short link, and the short link redirects
to the long url. It's built with Tornado and SQLAlchemy, logs to stdout, and
has health and Prometheus endpoints so it runs well in Kubernetes.

```bash
pip install tinyurls
tinyurls -p 9999
```

Or with Docker:

```bash
docker run -p 8888:8888 -v tinyurls:/data rangertaha/tinyurls
```

```{toctree}
:maxdepth: 2

usage
configuration
api
changelog
```
