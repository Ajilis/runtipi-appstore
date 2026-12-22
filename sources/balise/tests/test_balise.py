"""Offline regression suite. No credentials or external services required."""

import asyncio
import io
import json
import socket
import tempfile
import unittest
import zipfile
from unittest.mock import AsyncMock, patch

from aiohttp.test_utils import TestClient, TestServer

from engine import Engine, config, deliver, now
from net import Expired, Fetch, Problem, client, socket_factory, valid_url
from server import create_app
from sources import CATALOG, collect, feed, page, validate

SAMPLE = {"module": "web", "target": "https://example.org/", "selectors": [".price"]}
HTML = '<html><title>Sac</title><body><span class="price">39 €</span><p>Autre</p></body></html>'
META = '<html><head><meta property="og:title" content="Mia"><meta property="og:description" content="Boutique"></head></html>'


class MockHTTP:
    def __init__(self, *responses):
        self.responses = list(responses)
        self.calls = []

    async def json(self, url, headers=None, body=None):
        self.calls.append((str(valid_url(url)), headers, body))
        value = self.responses.pop(0)
        if isinstance(value, Exception):
            raise value
        return value

    text = json


class Sources(unittest.IsolatedAsyncioTestCase):
    async def test_modules(self):
        cases = {
            "web": ("https://example.org", "texte", "39 € Autre", [HTML]),
            "reddit": (
                "mia",
                "total_karma",
                123,
                [
                    {"data": {"name": "mia", "total_karma": 123}},
                    {"data": {"children": [{"data": {"title": "Hello"}}]}},
                ],
            ),
            "github": (
                "mia",
                "followers",
                8,
                [
                    {"login": "mia", "followers": 8},
                    [
                        {
                            "id": "1",
                            "type": "PushEvent",
                            "repo": {"name": "test"},
                            "payload": {},
                        }
                    ],
                ],
            ),
            "tiktok": (
                "me",
                "display_name",
                "Mia",
                [{"data": {"user": {"display_name": "Mia"}}}],
            ),
            "twitter": (
                "@mia",
                "publications",
                [{"text": "Bonjour"}],
                [{"data": {"id": 1, "name": "mia"}}, {"data": [{"text": "Bonjour"}]}],
            ),
            "discord": (
                "123",
                "username",
                "Mia",
                [{"username": "Mia", "avatar": "hash"}],
            ),
            "snapchat": ("mia", "titre", "Mia", [META]),
            "vinted": (
                "https://www.vinted.fr/member/1-mia",
                "description",
                "Boutique",
                [META],
            ),
            "steam": (
                "mia",
                "steamID",
                "Mia",
                ["<profile><steamID>Mia</steamID></profile>"],
            ),
            "honkai": (
                "123",
                "personnages",
                [{"level": 5}],
                [{"detailInfo": {"avatarDetailList": [{"level": 5}]}}],
            ),
            "genshin": ("123", "level", 15, [{"playerInfo": {"level": 15}}]),
            "brawlstars": ("#ABCD", "trophies", 9, [{"name": "Mia", "trophies": 9}]),
            "clashroyale": ("#ABCD", "wins", 42, [{"name": "Mia", "wins": 42}]),
            "chess": (
                "mia",
                "classements",
                {"chess_blitz": 1212},
                [{"username": "mia"}, {"chess_blitz": {"last": {"rating": 1212}}}],
            ),
            "duolingo": ("mia", "streak", 25, [{"users": [{"streak": 25}]}]),
            "youtube": (
                "UC" + "a" * 22,
                "publications",
                [{"title": "Démo", "videoId": "a"}],
                [
                    '<feed xmlns="urn:atom" xmlns:yt="urn:yt"><title>Mia</title><entry><yt:videoId>a</yt:videoId><title>Démo</title></entry></feed>'
                ],
            ),
            "twitch": (
                "mia",
                "direct",
                {"title": "Live"},
                [{"data": [{"display_name": "Mia"}]}, {"data": [{"title": "Live"}]}],
            ),
            "deezer": (
                "123",
                "playlists",
                [{"title": "rock"}],
                [{"name": "Mia"}, {"data": [{"title": "rock"}]}],
            ),
            "letterboxd": (
                "mia",
                "publications",
                [{"memberRating": "4.5"}],
                [
                    '<rss xmlns:l="urn:l"><channel><title>Mia</title><item><l:memberRating>4.5</l:memberRating></item></channel></rss>'
                ],
            ),
            "anilist": (
                "mia",
                "name",
                "Mia",
                [{"data": {"User": {"name": "Mia", "avatar": {"large": "pic"}}}}],
            ),
            "myanimelist": (
                "mia",
                "username",
                "mia",
                [
                    {
                        "data": {
                            "username": "mia",
                            "images": {"jpg": {"image_url": "pic"}},
                        }
                    }
                ],
            ),
            "strava": (
                "me",
                "totaux",
                {"all_ride_totals": {"count": 12}},
                [{"id": 1}, {"all_ride_totals": {"count": 12}}],
            ),
            "osu": (
                "mia",
                "statistiques",
                {"global_rank": 68},
                [{"username": "Mia", "statistics": {"global_rank": 68}}],
            ),
        }
        self.assertEqual(set(CATALOG), set(cases))
        for code, (t, k, expected, answers) in cases.items():
            with self.subTest(module=code):
                get = MockHTTP(*answers)
                m = config(dict(module=code, target=t))
                keys = {k: "dummy" for k in CATALOG[code]["keys"]}
                if keys:
                    with self.assertRaises(Problem):
                        await collect(m, {}, get)
                    self.assertFalse(get.calls)
                res = await collect(m, keys, get)
                self.assertEqual(res[k], expected)
                self.assertFalse(get.responses)
                for url, headers, body in get.calls:
                    self.assertNotIn("dummy", url)
                    self.assertEqual(bool(headers), bool(keys))

    def test_selectors(self):
        self.assertEqual(
            page(HTML, ["body > span.price"]), {"body > span.price": ["39 €"]}
        )
        self.assertEqual(page("<p><script>1</script>a</p>")["texte"], "a")
        for s in ("#absent", "//script", "p$", "div:invalid"):
            with self.assertRaises(Problem):
                page(HTML, [s])
        with self.assertRaises(Problem):
            page("<html><title>Just a moment...</title></html>")
        with self.assertRaises(Problem):
            feed("<!DOCTYPE rss><rss/>", "letterboxd")

    def test_public_only(self):
        for url in (
            "file:///x",
            "http://[::1]/",
            "http://127.0.0.1/",
            "http://127.0.0.1:8080",
            "https://[::ffff:127.0.0.1]",
            "https://user:pass@example.org",
            "http://localhost",
            "https://a.internal",
            "https://169.254.169.254",
        ):
            with self.assertRaises(Problem):
                valid_url(url)
        for ip in (
            "10.1.1.1",
            "192.168.10.2",
            "127.0.0.2",
            "0.0.0.0",
            "fd00::1",
            "ff02::1",
            "64:ff9b::a00:1",
        ):
            with self.assertRaises(Problem):
                socket_factory((socket.AF_INET, socket.SOCK_STREAM, 6, "", (ip, 443)))
        with self.assertRaises(Problem):
            validate("vinted", "https://example.org/member/11", [])
        with self.assertRaises(Problem):
            validate("strava", "other", [])
        with self.assertRaises(Problem):
            config({**SAMPLE, "period": 0})

    async def test_http_guard(self):
        async with client() as c:
            with self.assertRaises(Problem):
                await Fetch(c).text("https://localhost/")


class Store(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.engine = Engine(self.tmp.name, "x" * 32)
        self.addCleanup(self.tmp.cleanup)
        self.addCleanup(lambda: self.engine.db.close())

    async def test_first_same_change_failure(self):
        db = self.engine
        db.save({"WEBHOOK": "https://example.org/notify"})
        i = db.put({**SAMPLE, "notify": ["webhook"]})
        db.client = MockHTTP(
            HTML,
            HTML.replace("Autre", "autre"),
            HTML.replace("39", "45"),
            "<p>vide</p>",
        )
        await db.scan(i)
        await db.scan(i)
        self.assertEqual(db.state()["events"], [])
        self.assertEqual(
            db.db.execute("SELECT count(*) FROM versions").fetchone()[0], 1
        )
        await db.scan(i)
        await db.scan(i)
        self.assertEqual(db.state()["changes"], 1)
        self.assertEqual(db.state()["ok"], 3)
        self.assertTrue(db.get(i)["error"])
        self.assertIn("45", db.previous(i)["data"])
        self.assertIn("39", db.previous(i)["diff"])
        r = db.db.execute("SELECT * FROM deliveries").fetchone()
        db.client.request = AsyncMock(side_effect=Problem("test"))
        await db.send_one(r)
        self.assertEqual(db.state()["deliveries"][0]["tries"], 1)
        db.client.request = AsyncMock()
        await db.send_one(db.db.execute("SELECT * FROM deliveries").fetchone())
        self.assertTrue(db.state()["deliveries"][0]["done"])
        self.assertIn(
            ".price", db.client.request.call_args.kwargs["body"]["changedFields"]
        )
        db.action(i, "pause")
        with self.assertRaises(Problem):
            db.action(i, "check")
        db.action(i, "resume")
        db.action(i, "delete")
        self.assertFalse(db.state()["deliveries"])
        self.assertFalse(db.state()["monitors"])

    async def test_filter_and_expiry(self):
        db = self.engine
        i = db.put({**SAMPLE, "notify": ["email"], "fields": ["other"]})
        db.client = MockHTTP(HTML, HTML.replace("39", "42"))
        await db.scan(i)
        await db.scan(i)
        self.assertFalse(db.state()["deliveries"])
        with db.db:
            db.db.execute("UPDATE versions SET ts=1")
        db.clean()
        self.assertEqual(
            db.db.execute("SELECT count(*) FROM versions").fetchone()[0], 1
        )
        self.assertIn("42", db.previous(i)["data"])

    async def test_settings_export_restart(self):
        db = self.engine
        db.save({"GITHUB_TOKEN": "secret-test-42"})
        i = db.put({"module": "github", "target": "mia", "media": True})
        db.client = MockHTTP(
            {"login": "mia", "avatar_url": "https://example.org/avatar.png"}, []
        )
        db.client.picture = AsyncMock(return_value=("png", b"image"))
        await db.scan(i)
        self.assertIsNotNone(db.previous(i)["picture"])
        db.db.close()
        self.engine = db = Engine(self.tmp.name, "x" * 32)
        self.assertEqual(db.values["GITHUB_TOKEN"], "secret-test-42")
        self.assertNotIn("secret-test-42", json.dumps(db.state()))
        self.assertNotIn(
            b"secret-test-42",
            db.db.execute("SELECT contents FROM settings").fetchone()[0],
        )
        stream = io.BytesIO()
        db.export(stream, i)
        with zipfile.ZipFile(stream) as z:
            self.assertEqual(len(z.namelist()), 3)
            self.assertEqual(
                json.loads(z.read("historique.json"))[0]["data"]["login"], "mia"
            )
            self.assertNotIn(
                b"secret-test-42", b"".join(z.read(n) for n in z.namelist())
            )
        db.action(i, "delete")
        self.assertEqual(db.db.execute("SELECT count(*) FROM photos").fetchone()[0], 0)

    async def test_notifications(self):
        values = {
            "DISCORD": "https://discord.com/api/webhooks/demo",
            "EMAIL": "a@example.org",
            "SMTP_HOST": "smtp.example.org",
            "SMTP_FROM": "b@example.org",
        }
        payload = {
            "name": "Test",
            "target": "@everyone",
            "changedFields": {"n": {"old": 1, "new": 2}},
        }
        fetch = MockHTTP()
        fetch.request = AsyncMock()
        await deliver(fetch, values, "discord", payload)
        self.assertEqual(
            fetch.request.call_args.kwargs["body"]["allowed_mentions"], {"parse": []}
        )
        with patch("engine.send_mail") as send:
            await deliver(fetch, values, "email", payload)
            send.assert_called_once()

    async def test_refresh(self):
        db = self.engine
        db.save(
            {
                "STRAVA_TOKEN": "old",
                "STRAVA_CLIENT_ID": "123",
                "STRAVA_CLIENT_SECRET": "value",
                "STRAVA_REFRESH": "old-refresh",
            }
        )
        db.client = MockHTTP(
            Expired("401"), {"id": 123}, {"all_run_totals": {"count": 12}}
        )
        db.client.request = AsyncMock(
            return_value=(
                b'{"access_token":"new","refresh_token":"rotated"}',
                None,
                None,
            )
        )
        i = db.put({"module": "strava", "target": "me"})
        await db.scan(i)
        self.assertTrue(db.get(i)["success"])
        self.assertEqual(db.values["STRAVA_REFRESH"], "rotated")
        self.assertEqual(db.client.calls[-1][1]["Authorization"], "Bearer new")
        self.assertTrue(db.client.request.call_args.kwargs["secure"])

    async def test_scheduler(self):
        db = self.engine
        db.client = MockHTTP(HTML)
        i = db.put(SAMPLE)
        task = asyncio.create_task(db.run())
        try:
            await asyncio.sleep(0.1)
            self.assertTrue(db.get(i)["success"])
            self.assertGreater(db.get(i)["due"], now())
        finally:
            task.cancel()
            await asyncio.gather(task, return_exceptions=True)

    async def test_api(self):
        db = self.engine
        db.client = MockHTTP(HTML, HTML.replace("39", "99"))
        app = create_app(db, "owner", "a-test-password", worker=False)
        headers = {"X-Balise": "1"}
        credentials = {"user": "owner", "password": "a-test-password"}
        async with TestClient(TestServer(app)) as c:
            self.assertEqual((await c.get("/api/state")).status, 401)
            self.assertEqual((await c.post("/api/login", json=credentials)).status, 403)
            self.assertEqual(
                (await c.post("/api/login", json={}, headers=headers)).status, 400
            )
            resp = await c.post("/api/login", json=credentials, headers=headers)
            self.assertIn("HttpOnly", resp.headers["Set-Cookie"])
            self.assertIn(
                "frame-ancestors 'none'", resp.headers["Content-Security-Policy"]
            )
            self.assertEqual(
                len((await (await c.get("/api/state")).json())["catalog"]), 23
            )
            resp = await c.post("/api/monitors", json=SAMPLE, headers=headers)
            i = (await resp.json())["id"]
            await db.scan(i)
            await db.scan(i)
            events = await (await c.get("/api/events")).json()
            self.assertEqual(events[0]["new"], '["99 €"]')
            z = await c.get("/api/export.zip")
            self.assertEqual(z.status, 200)
            self.assertTrue(zipfile.is_zipfile(io.BytesIO(await z.read())))
            await c.post("/api/logout", json={}, headers=headers)
            self.assertEqual((await c.get("/api/events")).status, 401)
