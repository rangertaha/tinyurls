FROM python:3.15-slim AS build
WORKDIR /src
COPY pyproject.toml README.md ./
COPY tinyurls ./tinyurls
RUN pip install --no-cache-dir --prefix=/install ".[postgres]"

FROM python:3.15-slim
COPY --from=build /install /usr/local
RUN useradd --system --uid 10001 --home-dir /data --create-home tinyurls
USER tinyurls
WORKDIR /data
ENV TINYURLS_PORT=8888 \
    TINYURLS_DATABASE=sqlite:////data/tinyurls.db \
    PYTHONUNBUFFERED=1
EXPOSE 8888
VOLUME ["/data"]
HEALTHCHECK --interval=30s --timeout=3s CMD python -c "import urllib.request,os; urllib.request.urlopen('http://127.0.0.1:%s/healthz' % os.environ['TINYURLS_PORT'])"
ENTRYPOINT ["tinyurls"]
