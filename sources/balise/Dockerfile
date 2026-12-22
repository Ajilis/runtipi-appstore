FROM python:3.12-slim-bookworm
WORKDIR /app
COPY requirements.txt .
RUN python -m pip install --no-cache-dir --disable-pip-version-check --require-hashes --only-binary=:all: -r requirements.txt
COPY *.py ./
COPY web ./web
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
EXPOSE 8080
HEALTHCHECK --interval=30s --timeout=6s --start-period=20s --retries=3 CMD ["python","-c","import urllib.request as u;u.urlopen('http://127.0.0.1:8080/api/health',timeout=4)"]
CMD ["python","-I","-c","import os;os.makedirs('/data/db',exist_ok=True);os.chown('/data/db',10001,10001,follow_symlinks=False);os.setgroups([]);os.setgid(10001);os.setuid(10001);os.execlp('python','python','/app/server.py')"]
