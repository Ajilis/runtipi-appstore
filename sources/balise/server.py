"""Private, single-administrator HTTP interface for Balise."""

import asyncio
import json
import logging
import os
import secrets
import tempfile
from pathlib import Path

from aiohttp import web

from engine import CHANNELS, DELAYS, Engine, deliver, now
from net import Fetch, Problem, client, friendly
from sources import CATALOG

STATIC = Path(__file__).parent / "web"
HEADERS = {
    "Content-Security-Policy": "default-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'; object-src 'none'",
    "X-Frame-Options": "DENY",
    "X-Content-Type-Options": "nosniff",
    "Referrer-Policy": "no-referrer",
    "Cache-Control": "no-store",
}
LOG = logging.getLogger(__name__)
BODY = web.RequestKey("body", dict)


def create_app(engine, username, password, worker=True):
    if not username or len(password) < 12:
        raise ValueError(
            "Identifiant ou mot de passe manquant (12 caractères minimum)."
        )
    sessions = {}
    failures = []
    exporting = asyncio.Lock()

    @web.middleware
    async def protect(req, handler):
        try:
            if req.method not in ("GET", "HEAD") and (
                req.headers.get("X-Balise") != "1"
                or req.content_type != "application/json"
                or req.headers.get("Sec-Fetch-Site", "same-origin") != "same-origin"
            ):
                raise web.HTTPForbidden()
            if (
                req.path.startswith("/api/")
                and req.path
                not in (
                    "/api/health",
                    "/api/login",
                )
                and sessions.get(req.cookies.get("balise"), 0) <= now()
            ):
                raise web.HTTPUnauthorized()
            if req.method == "POST":
                try:
                    req[BODY] = await req.json()
                except (ValueError, TypeError):
                    raise Problem("Requête JSON invalide.")
                if not isinstance(req[BODY], dict):
                    raise Problem("Objet attendu.")
            res = await handler(req)
        except Problem as e:
            res = web.json_response({"error": str(e)}, status=400)
        except web.HTTPException as e:
            res = web.json_response({"error": e.reason}, status=e.status)
        if not res.prepared:
            res.headers.update(HEADERS)
        return res

    async def life(app):
        async with client() as http:
            tasks = []
            if worker:
                engine.client = Fetch(http)
                tasks = [
                    asyncio.create_task(engine.run()),
                    asyncio.create_task(engine.alerts()),
                ]
            yield
            tasks += list(engine.tasks)
            for task in tasks:
                task.cancel()
            await asyncio.gather(*tasks, return_exceptions=True)
            engine.db.close()

    app = web.Application(middlewares=[protect], client_max_size=64000)
    app.cleanup_ctx.append(life)
    routes = web.RouteTableDef()

    @routes.get("/api/health")
    async def health(req):
        engine.db.execute("SELECT 1").fetchone()
        return web.json_response({"ok": True})

    @routes.get("/")
    @routes.get(r"/{file:app\.js|style\.css|logo\.svg}")
    async def resources(req):
        return web.FileResponse(STATIC / req.match_info.get("file", "index.html"))

    @routes.post("/api/login")
    async def login(req):
        failures[:] = [t for t in failures if t > now() - 300]
        if len(failures) >= 10:
            return web.json_response(
                {"error": "Trop de tentatives. Réessayez dans cinq minutes."},
                status=429,
            )
        obj = req[BODY]
        a = secrets.compare_digest(str(obj.get("user", "")).encode(), username.encode())
        b = secrets.compare_digest(
            str(obj.get("password", "")).encode(), password.encode()
        )
        if not (a and b):
            failures.append(now())
            raise Problem("Identifiant ou mot de passe incorrect.")
        failures.clear()
        for key in list(sessions):
            if sessions[key] < now():
                sessions.pop(key)
        if len(sessions) >= 24:
            sessions.pop(next(iter(sessions)))
        token = secrets.token_urlsafe(36)
        sessions[token] = now() + 43200
        out = web.json_response({"ok": True})
        out.set_cookie(
            "balise",
            token,
            max_age=43200,
            httponly=True,
            samesite="Strict",
            secure=req.secure
            or req.headers.get("X-Forwarded-Proto") == "https"
            or os.getenv("BALISE_SECURE") == "1",
        )
        return out

    @routes.post("/api/logout")
    async def logout(req):
        sessions.pop(req.cookies.get("balise"), None)
        resp = web.json_response({"ok": True})
        resp.del_cookie("balise")
        return resp

    @routes.get("/api/state")
    async def state(req):
        return web.json_response(
            {**engine.state(), "user": username, "catalog": CATALOG, "periods": DELAYS}
        )

    @routes.post("/api/settings")
    async def settings(req):
        engine.save(req[BODY])
        return web.json_response({"ok": True})

    @routes.post("/api/test/{channel}")
    async def test(req):
        ch = req.match_info["channel"]
        if ch not in CHANNELS:
            raise web.HTTPNotFound()
        try:
            await deliver(
                engine.client,
                engine.values,
                ch,
                {
                    "id": 0,
                    "timestamp": now(),
                    "module": "test",
                    "name": "Test de notification",
                    "target": "Balise",
                    "changedFields": {"test": {"old": False, "new": True}},
                },
            )
        except Exception as e:
            raise Problem(friendly(e))
        return web.json_response({"ok": True})

    @routes.post("/api/monitors")
    @routes.post(r"/api/monitors/{id:\d+}")
    async def save(req):
        mid = int(req.match_info["id"]) if "id" in req.match_info else None
        return web.json_response({"id": engine.put(req[BODY], mid)})

    @routes.post(r"/api/monitors/{id:\d+}/{action}")
    async def action(req):
        engine.action(int(req.match_info["id"]), req.match_info["action"])
        return web.json_response({"ok": True})

    @routes.get(r"/api/monitors/{id:\d+}")
    async def detail(req):
        i = int(req.match_info["id"])
        p = engine.previous(i)
        return web.json_response(
            {
                "monitor": engine.get(i),
                "data": json.loads(p["data"]) if p else {},
                "picture": p["picture"] if p else None,
                "events": engine.events(mid=i),
            }
        )

    def number(req, k):
        v = req.query.get(k, "0")
        if not v.isdecimal() or len(v) > 15:
            raise Problem("Numéro non valide.")
        return int(v)

    @routes.get("/api/events")
    async def history(req):
        return web.json_response(
            engine.events(mid=number(req, "mid"), before=number(req, "before"))
        )

    @routes.get(r"/api/events/{id:\d+}")
    async def event(req):
        r = engine.db.execute(
            "SELECT * FROM versions WHERE id=?", (int(req.match_info["id"]),)
        ).fetchone()
        if not r:
            raise web.HTTPNotFound()
        return web.json_response(
            {
                "mid": r["mid"],
                "ts": r["ts"],
                "diff": json.loads(r["diff"]),
                "data": json.loads(r["data"]),
                "picture": r["picture"],
            }
        )

    @routes.get("/api/images/{key}")
    async def picture(req):
        key = req.match_info["key"]
        r = engine.db.execute(
            "SELECT bytes FROM photos WHERE digest=?", (key,)
        ).fetchone()
        if not r:
            raise web.HTTPNotFound()
        return web.Response(
            body=r[0], content_type="image/" + key.split(".")[-1].replace("jpg", "jpeg")
        )

    @routes.get("/api/export.zip")
    async def export(req):
        mid = number(req, "mid")
        if mid:
            engine.get(mid)
        if exporting.locked():
            raise Problem("Export déjà en cours.")
        async with exporting:
            with tempfile.TemporaryFile() as f:
                await asyncio.to_thread(engine.export, f, mid)
                res = web.StreamResponse(
                    headers={
                        **HEADERS,
                        "Content-Disposition": 'attachment; filename="balise.zip"',
                        "Content-Type": "application/zip",
                        "Content-Length": str(f.tell()),
                    }
                )
                await res.prepare(req)
                f.seek(0)
                while part := f.read(262144):
                    await res.write(part)
                await res.write_eof()
                return res

    app.add_routes(routes)
    return app


if __name__ == "__main__":
    os.umask(0o077)
    secret = os.environ.get("BALISE_SECRET", "")
    if len(secret) < 32:
        raise SystemExit("BALISE_SECRET requis (32 caractères au minimum).")
    db = Engine(
        os.getenv("BALISE_DATA", "/data/db"),
        secret,
        max(1, min(3650, int(os.getenv("BALISE_DAYS") or "90"))),
    )
    web.run_app(
        create_app(
            db, os.getenv("BALISE_USER") or "admin", os.getenv("BALISE_PASSWORD", "")
        ),
        host="0.0.0.0",
        port=int(os.getenv("BALISE_PORT", "8080")),
        access_log=None,
    )
