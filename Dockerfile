FROM python:3.12-slim
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
COPY server.py district.py geomodel.py local_ml.py ./
COPY static/ static/
COPY data/ data/
USER 10001:10001
EXPOSE 8090
HEALTHCHECK --interval=10s --timeout=3s CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8090/api/status', timeout=2)"
CMD ["python","server.py","--host","0.0.0.0"]
