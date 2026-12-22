"""Generate the Runtipi definition from a committed Balise source snapshot."""

import hashlib
import pathlib
import re
import sys
import textwrap

HERE = pathlib.Path(__file__).resolve().parent
DEST = HERE.parents[1] / "apps/balise/docker-compose.yml"
FILES = [
    "requirements.txt",
    "net.py",
    "sources.py",
    "engine.py",
    "server.py",
    "web/index.html",
    "web/logo.svg",
    "web/app.js",
    "web/style.css",
]
PREFIX = """# Balise / Ajilis. Généré par sources/balise/package_runtipi.py.
# Accès local sur 8296. Traefik désactivé.
services:
  balise:
    image: python:3.12-slim-bookworm
    restart: unless-stopped
    init: true
    ports:
      - "8296:8080/tcp"
    labels:
      traefik.enable: "false"
    security_opt:
      - no-new-privileges:true
    environment:
      BALISE_USER: "${BALISE_USER:-admin}"
      BALISE_PASSWORD: "${BALISE_PASSWORD}"
      BALISE_SECRET: "${BALISE_SECRET}"
      BALISE_DAYS: "${BALISE_DAYS:-90}"
      TZ: "${TZ:-Europe/Paris}"
      PYTHONUNBUFFERED: "1"
      PYTHONDONTWRITEBYTECODE: "1"
    volumes:
      - "${APP_DATA_DIR}/data:/data"
    stop_grace_period: 30s
    healthcheck:
      test: ["CMD", "python", "-c", "import urllib.request as u;u.urlopen('http://127.0.0.1:8080/api/health',timeout=4)"]
      interval: 30s
      timeout: 6s
      start_period: 180s
      retries: 4
    command:
      - python
      - -I
      - -c
      - |
"""
BOOT = """import os, sys, pathlib, hashlib, subprocess, urllib.request, platform, shutil
os.umask(0o077)
root = pathlib.Path("/data")
for path in (root/"db",root/"runtime"):
    path.mkdir(exist_ok=True)
    if path.is_symlink():
        raise RuntimeError("Répertoire de données invalide")
    os.chown(path,10001,10001,follow_symlinks=False)
os.setgroups([])
os.setgid(10001)
os.setuid(10001)
os.environ["HOME"] = "/tmp"
revision = "@REVISION@"
files = {
@FILES@
}
cache = root/"runtime"/(revision+"-"+platform.machine())
cache.mkdir(exist_ok=True)
deps = cache/"deps"
def good(path, expected):
    return path.is_file() and hashlib.sha256(path.read_bytes()).hexdigest()==expected
for name, digest in files.items():
    path = cache/name
    if good(path,digest):
        continue
    path.parent.mkdir(exist_ok=True)
    print("Balise · téléchargement vérifié de",name, flush=True)
    url = "https://raw.githubusercontent.com/Ajilis/runtipi-appstore/"+revision+"/sources/balise/"+name
    with urllib.request.urlopen(url,timeout=30) as reply:
        data = reply.read(1000000)
    if hashlib.sha256(data).hexdigest()!=digest:
        raise RuntimeError("Empreinte invalide pour "+name)
    path.write_bytes(data)
if not (deps/".ready").exists():
    shutil.rmtree(deps,ignore_errors=True)
    print("Balise · installation des dépendances",flush=True)
    subprocess.run([sys.executable,"-I","-m","pip","install","--no-cache-dir","--disable-pip-version-check","--require-hashes","--only-binary=:all:","--target",str(deps),"-r",str(cache/"requirements.txt")],check=True)
    (deps/".ready").touch()
os.environ["PYTHONPATH"]=str(deps)
print("Balise · démarrage",flush=True)
os.execv(sys.executable,[sys.executable,"-s",str(cache/"server.py")])
"""


def render(revision):
    if not re.fullmatch("[0-9a-f]{40}", revision):
        raise ValueError("A full Git commit is required")
    files = "\n".join(
        f'    "{name}": "{hashlib.sha256((HERE / name).read_bytes()).hexdigest()}",'
        for name in FILES
    )
    script = BOOT.replace("@REVISION@", revision).replace("@FILES@", files)
    compile(script, "<bootstrap>", "exec")
    return (
        PREFIX
        + textwrap.indent(script, "        ")
        + "\nx-runtipi:\n  schema_version: 2\n  overrides: []\n"
    )


if __name__ == "__main__":
    DEST.write_text(render(sys.argv[1]), encoding="utf-8")
