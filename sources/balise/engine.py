"""One event loop owns SQLite. HTTP calls never hold a transaction."""

import asyncio
import base64
import hashlib
import json
import logging
import re
import smtplib
import sqlite3
import ssl
import time
import zipfile
from email.message import EmailMessage
from pathlib import Path

from cryptography.fernet import Fernet

import sources
from net import Expired, Problem, friendly, valid_url

LOG = logging.getLogger(__name__)
CHANNELS = ["webhook", "discord", "email"]
SETTINGS = {
    "WEBHOOK",
    "DISCORD",
    "EMAIL",
    "SMTP_HOST",
    "SMTP_PORT",
    "SMTP_LOGIN",
    "SMTP_PASSWORD",
    "SMTP_FROM",
} | {k for m in sources.CATALOG.values() for k in (*m["keys"], *m["optional"])}
DELAYS = (6, 10, 15, 30, 60, 120, 360, 720, 1440)


def now():
    return int(time.time())


def dump(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":"))


def string(v, limit=120):
    if not isinstance(v, str) or len(v) > limit or any(ord(a) < 32 for a in v):
        raise Problem("Champ invalide ou trop long.")
    return v.strip()


def check_settings(values):
    for k, v in values.items():
        if k not in SETTINGS:
            raise Problem("Paramètre inconnu.")
        if k in ("WEBHOOK", "DISCORD"):
            u = valid_url(v, True)
            if k == "DISCORD" and (
                u.host not in ("discord.com", "discordapp.com")
                or not u.path.startswith("/api/webhooks/")
            ):
                raise Problem("Lien de webhook Discord incorrect.")
        if k in ("EMAIL", "SMTP_FROM") and not re.fullmatch(
            r"[^\s,<>@]+@[^\s,<>@]+\.[^\s,<>@]+", v
        ):
            raise Problem("Adresse e-mail incorrecte.")
        if k == "SMTP_PORT" and v not in ("465", "587"):
            raise Problem("Port SMTP 465 ou 587 requis.")
        if k == "SMTP_HOST":
            if not re.fullmatch(r"[a-zA-Z0-9.-]+", v):
                raise Problem(
                    "Indiquez le nom DNS du serveur SMTP, sans port ni chemin."
                )
            valid_url("https://" + v, True)


def available(values):
    return [
        k
        for k in CHANNELS
        if values.get(k.upper())
        and (k != "email" or values.get("SMTP_HOST") and values.get("SMTP_FROM"))
    ]


def config(obj):
    mod = string(obj.get("module"))
    selectors = obj.get("selectors", [])
    if not isinstance(selectors, list):
        raise Problem("Sélecteurs incorrects.")
    selectors = [string(s, 150) for s in selectors if s]
    target = sources.validate(mod, string(obj.get("target"), 2000), selectors)
    name = string(obj.get("name", ""), 90) or target[:90]
    group = string(obj.get("group", ""), 60)
    period = obj.get("period", 60)
    if type(period) != int or period not in DELAYS:
        raise Problem("Fréquence non valable.")
    notify = obj.get("notify", [])
    if not isinstance(notify, list) or any(c not in CHANNELS for c in notify):
        raise Problem("Canal inconnu.")
    fields = obj.get("fields", [])
    if not isinstance(fields, list) or len(fields) > 80:
        raise Problem("Champs invalides.")
    return {
        "name": name,
        "group": group,
        "module": mod,
        "target": target,
        "period": period,
        "selectors": selectors,
        "notify": list(dict.fromkeys(notify)),
        "fields": [string(k, 150) for k in fields],
        "media": obj.get("media") is True,
    }


def send_mail(values, title, body):
    import socket

    from net import public_ip

    host = values["SMTP_HOST"]
    port = int(values.get("SMTP_PORT", "465"))
    # Pin a public address while preserving the original TLS hostname.
    addr = socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)[0][4][0]
    public_ip(addr)
    message = EmailMessage()
    message["From"] = values["SMTP_FROM"]
    message["To"] = values["EMAIL"]
    message["Subject"] = title
    message.set_content(body)
    ctx = ssl.create_default_context()
    with smtplib.SMTP(timeout=12) as smtp:
        smtp._host = host
        raw = socket.create_connection((addr, port), timeout=12)
        smtp.sock = raw
        if port == 465:
            smtp.sock = ctx.wrap_socket(raw, server_hostname=host)
        if smtp.getreply()[0] != 220:
            raise Problem("Connexion SMTP refusée.")
        smtp.ehlo()
        if port == 587:
            smtp.starttls(context=ctx)
            smtp.ehlo()
        if values.get("SMTP_LOGIN"):
            smtp.login(values["SMTP_LOGIN"], values.get("SMTP_PASSWORD", ""))
        smtp.send_message(message)


async def deliver(client, values, channel, payload):
    if channel not in available(values):
        raise Problem("Canal incomplet. Vérifiez vos réglages.")
    title = "Balise · " + payload["name"]
    if channel == "webhook":
        await client.request(values["WEBHOOK"], body=payload, secure=True)
    else:
        changes = payload["changedFields"]
        lines = [
            f"{k} · {dump(v['old'])[:300]} → {dump(v['new'])[:300]}"
            for k, v in changes.items()
        ]
        body = payload["target"] + "\n" + "\n".join(lines)
        if channel == "discord":
            await client.request(
                values["DISCORD"],
                body={
                    "content": (title + "\n" + body)[:1900],
                    "allowed_mentions": {"parse": []},
                },
                secure=True,
            )
        else:
            await asyncio.to_thread(send_mail, values, title, body[:30000])


def monitor(row):
    d = dict(row)
    d.update(json.loads(d.pop("cfg")))
    return d


class Engine:
    def __init__(self, path, key, retention=90):
        self.path = Path(path)
        self.path.mkdir(exist_ok=True, parents=True)
        self.retention = retention
        self.db = sqlite3.connect(self.path / "balise.sqlite3")
        self.db.row_factory = sqlite3.Row
        self.running = set()
        self.renew_locks = {
            k: asyncio.Lock() for k in ("strava", "tiktok", "twitch", "osu")
        }
        self.tasks = set()
        self.client = None
        self.last_clean = 0
        self.db.executescript("""
        PRAGMA journal_mode=WAL;
        PRAGMA foreign_keys=ON;
        CREATE TABLE IF NOT EXISTS monitors(
        id INTEGER PRIMARY KEY AUTOINCREMENT,cfg TEXT NOT NULL,enabled INTEGER DEFAULT 1,
        created INTEGER,due INTEGER,checked INTEGER,success INTEGER,error TEXT,failures INTEGER DEFAULT 0);
        CREATE TABLE IF NOT EXISTS settings(id INTEGER PRIMARY KEY,contents BLOB);
        CREATE TABLE IF NOT EXISTS versions(id INTEGER PRIMARY KEY AUTOINCREMENT,
          mid INTEGER REFERENCES monitors ON DELETE CASCADE,ts INTEGER,data TEXT,diff TEXT,picture TEXT);
        CREATE INDEX IF NOT EXISTS versions_mid ON versions(mid,id);
        CREATE TABLE IF NOT EXISTS checks(mid INTEGER REFERENCES monitors ON DELETE CASCADE,ts INTEGER,ok INTEGER);
        CREATE INDEX IF NOT EXISTS checks_ts ON checks(ts);
        CREATE TABLE IF NOT EXISTS photos(digest TEXT PRIMARY KEY,bytes BLOB);
        CREATE TABLE IF NOT EXISTS deliveries(
          id INTEGER PRIMARY KEY AUTOINCREMENT,vid INTEGER REFERENCES versions ON DELETE CASCADE,
          channel TEXT,tries INTEGER DEFAULT 0,due INTEGER,error TEXT,done INTEGER);
        """)
        self.cipher = Fernet(
            base64.urlsafe_b64encode(hashlib.sha256(key.encode()).digest())
        )
        settings = self.db.execute(
            "SELECT contents FROM settings WHERE id=1"
        ).fetchone()
        self.values = json.loads(self.cipher.decrypt(settings[0])) if settings else {}
        if not settings:
            self.save({})

    def save(self, changes):
        new = self.values.copy()
        for k, v in changes.items():
            value = string(v, 3000)
            if value:
                new[k] = value
            else:
                new.pop(k, None)
        check_settings(new)
        with self.db:
            self.db.execute(
                "INSERT OR REPLACE INTO settings VALUES(1,?)",
                (self.cipher.encrypt(dump(new).encode()),),
            )
            for ch in CHANNELS:
                if any(
                    k in changes
                    for k in (
                        [ch.upper()]
                        if ch != "email"
                        else ["EMAIL", "SMTP_HOST", "SMTP_FROM"]
                    )
                ):
                    self.db.execute(
                        "UPDATE deliveries SET due=NULL,error='Destination modifiée' WHERE channel=? AND due IS NOT NULL",
                        (ch,),
                    )
        self.values = new

    def get(self, i):
        row = self.db.execute("SELECT * FROM monitors WHERE id=?", (i,)).fetchone()
        if not row:
            raise Problem("Veille introuvable.")
        return monitor(row)

    def put(self, obj, i=None):
        data = config(obj)
        if i is None and any(
            not self.values.get(k) for k in sources.CATALOG[data["module"]]["keys"]
        ):
            raise Problem(
                "Configurez les identifiants dans Modules avant de créer cette veille."
            )
        if i is not None:
            current = self.get(i)
            if i in self.running:
                raise Problem(
                    "Vérification en cours, réessayez dans quelques secondes."
                )
            if any(current[k] != data[k] for k in ("module", "target", "selectors")):
                raise Problem("Créez une veille distincte pour changer de cible.")
            with self.db:
                self.db.execute(
                    "UPDATE monitors SET cfg=?,due=? WHERE id=?",
                    (dump(data), now() + data["period"] * 60, i),
                )
        else:
            if self.db.execute("SELECT count(*) FROM monitors").fetchone()[0] >= 500:
                raise Problem("Limite de 500 veilles atteinte.")
            with self.db:
                i = self.db.execute(
                    "INSERT INTO monitors(cfg,created,due) VALUES(?,?,?)",
                    (dump(data), now(), now()),
                ).lastrowid
        return i

    def action(self, i, act):
        m = self.get(i)
        if i in self.running:
            raise Problem("Une vérification est déjà en cours.")
        with self.db:
            if act == "delete":
                self.db.execute("DELETE FROM monitors WHERE id=?", (i,))
                self.clean_photos()
            elif act in ("pause", "resume"):
                self.db.execute(
                    "UPDATE monitors SET enabled=?, due=? WHERE id=?",
                    (int(act == "resume"), now(), i),
                )
            elif act == "check":
                if not m["enabled"]:
                    raise Problem("Réactivez la veille pour la vérifier.")
                if m["checked"] and now() - m["checked"] < 15:
                    raise Problem("Patientez 15 secondes entre deux vérifications.")
                self.db.execute("UPDATE monitors SET due=? WHERE id=?", (now(), i))
            else:
                raise Problem("Action inconnue.")

    def clean_photos(self):
        self.db.execute(
            "DELETE FROM photos WHERE digest NOT IN (SELECT picture FROM versions WHERE picture IS NOT NULL)"
        )

    def clean(self):
        with self.db:
            self.db.execute("DELETE FROM checks WHERE ts<?", (now() - 8 * 86400,))
            self.db.execute(
                "DELETE FROM versions WHERE ts<? AND id NOT IN (SELECT max(id) FROM versions GROUP BY mid)",
                (now() - self.retention * 86400,),
            )
            self.clean_photos()
        self.last_clean = now()

    def previous(self, i):
        return self.db.execute(
            "SELECT * FROM versions WHERE mid=? ORDER BY id DESC LIMIT 1", (i,)
        ).fetchone()

    async def read_source(self, m):
        """One refresh per module at a time. Never send credentials to a configurable URL."""
        code = m["module"]
        original = self.values
        try:
            return await sources.collect(m, original, self.client)
        except Expired:
            if code not in self.renew_locks or not all(
                original.get(k) for k in sources.CATALOG[code]["optional"]
            ):
                raise
        async with self.renew_locks[code]:
            prefix = code.upper() + "_"
            opts = sources.CATALOG[code]["keys"] + sources.CATALOG[code]["optional"]
            if all(self.values.get(k) == original.get(k) for k in opts):
                endpoints = {
                    "strava": "https://www.strava.com/oauth/token",
                    "tiktok": "https://open.tiktokapis.com/v2/oauth/token/",
                    "twitch": "https://id.twitch.tv/oauth2/token",
                    "osu": "https://osu.ppy.sh/oauth/token",
                }
                client = "client_key" if code == "tiktok" else "client_id"
                form = {
                    client: original[prefix + client.upper()],
                    "client_secret": original[prefix + "CLIENT_SECRET"],
                }
                if code in ("strava", "tiktok"):
                    form.update(
                        grant_type="refresh_token",
                        refresh_token=original[prefix + "REFRESH"],
                    )
                else:
                    form.update(grant_type="client_credentials")
                    if code == "osu":
                        form["scope"] = "public"
                raw, _, _ = await self.client.request(
                    endpoints[code], form=form, limit=50000, secure=True
                )
                result = json.loads(raw)
                if not result.get("access_token"):
                    raise Problem("Renouvellement du jeton impossible.")
                update = {prefix + "TOKEN": result["access_token"]}
                if result.get("refresh_token") and code in ("strava", "tiktok"):
                    update[prefix + "REFRESH"] = result["refresh_token"]
                if all(self.values.get(k) == original.get(k) for k in opts):
                    self.save(update)
        return await sources.collect(m, self.values, self.client)

    async def scan(self, i):
        m = self.get(i)
        photo = None
        photo_warning = False
        try:
            async with asyncio.timeout(50):
                data = await self.read_source(m)
            if m["media"]:
                link = next(
                    (
                        data.get(k)
                        for k in (
                            "avatar",
                            "avatar_url",
                            "avatarFull",
                            "profile_image_url",
                            "icon_img",
                            "picture_big",
                            "profile",
                        )
                        if str(data.get(k)).startswith("https://")
                    ),
                    None,
                )
                if link:
                    try:
                        ext, raw = await self.client.picture(link)
                        photo = hashlib.sha256(raw).hexdigest() + "." + ext
                    except Exception:
                        photo_warning = True
            ts = now()
            prev = self.previous(i)
            old = json.loads(prev["data"]) if prev else None
            changed = {}
            if old is not None:
                for k in sorted(set(old) | set(data)):
                    if k not in old or k not in data or old[k] != data[k]:
                        changed[k] = {"old": old.get(k), "new": data.get(k)}
            if photo_warning and prev:
                photo = prev["picture"]
            if (
                prev
                and m["media"]
                and photo
                and prev["picture"]
                and photo != prev["picture"]
            ):
                changed["@image"] = {"old": prev["picture"], "new": photo}
            with self.db:
                if old is None or changed or (photo and not prev["picture"]):
                    if photo and not photo_warning:
                        self.db.execute(
                            "INSERT OR IGNORE INTO photos VALUES(?,?)", (photo, raw)
                        )
                    vid = self.db.execute(
                        "INSERT INTO versions(mid,ts,data,diff,picture) VALUES(?,?,?,?,?)",
                        (i, ts, dump(data), dump(changed), photo),
                    ).lastrowid
                    if changed and (
                        not m["fields"] or set(changed).intersection(m["fields"])
                    ):
                        for ch in m["notify"]:
                            self.db.execute(
                                "INSERT INTO deliveries(vid,channel,due) VALUES(?,?,?)",
                                (vid, ch, ts),
                            )
                self.db.execute(
                    "UPDATE monitors SET checked=?,success=?,error=?,due=?,failures=0 WHERE id=?",
                    (
                        ts,
                        ts,
                        "Image non archivée" if photo_warning else None,
                        ts + 60 * m["period"],
                        i,
                    ),
                )
                self.db.execute("INSERT INTO checks VALUES(?,?,1)", (i, ts))
        except Exception as e:
            ts = now()
            wait = max(m["period"] * 60, min(86400, 360 * 2 ** min(8, m["failures"])))
            LOG.warning("Veille %d en échec (%s)", i, type(e).__name__)
            with self.db:
                self.db.execute(
                    "UPDATE monitors SET checked=?,error=?,failures=failures+1,due=? WHERE id=?",
                    (ts, friendly(e), ts + wait, i),
                )
                self.db.execute("INSERT INTO checks VALUES(?,?,0)", (i, ts))

    async def send_one(self, row):
        r = self.db.execute(
            "SELECT v.*,m.cfg FROM versions v JOIN monitors m ON m.id=v.mid WHERE v.id=?",
            (row["vid"],),
        ).fetchone()
        if not r:
            return
        m = json.loads(r["cfg"])
        changes = json.loads(r["diff"])
        if m["fields"]:
            changes = {k: v for k, v in changes.items() if k in m["fields"]}
        try:
            if not changes or row["channel"] not in m["notify"]:
                raise Problem("Alerte désactivée.")
            await deliver(
                self.client,
                self.values,
                row["channel"],
                {
                    "id": r["id"],
                    "timestamp": r["ts"],
                    "name": m["name"],
                    "target": m["target"],
                    "module": m["module"],
                    "changedFields": changes,
                },
            )
        except Exception as e:
            delay = (60, 300, 1800)[row["tries"]] if row["tries"] < 3 else None
            with self.db:
                self.db.execute(
                    "UPDATE deliveries SET tries=tries+1,due=?,error=? WHERE id=? AND due IS NOT NULL",
                    (now() + delay if delay else None, friendly(e), row["id"]),
                )
        else:
            with self.db:
                self.db.execute(
                    "UPDATE deliveries SET tries=tries+1,done=?,due=NULL,error=NULL WHERE id=?",
                    (now(), row["id"]),
                )

    async def job(self, i):
        try:
            await self.scan(i)
        finally:
            self.running.discard(i)

    async def run(self):
        while True:
            try:
                if now() - self.last_clean > 3600:
                    self.clean()
                for r in self.db.execute(
                    "SELECT id FROM monitors WHERE enabled AND due<=? ORDER BY due,id LIMIT 8",
                    (now(),),
                ).fetchall():
                    i = r["id"]
                    if len(self.running) >= 4:
                        break
                    if i in self.running:
                        continue
                    self.running.add(i)
                    task = asyncio.create_task(self.job(i))
                    self.tasks.add(task)
                    task.add_done_callback(self.tasks.discard)
            except Exception:
                LOG.exception("Planification interrompue, nouvel essai dans 2 s")
            await asyncio.sleep(2)

    async def alerts(self):
        while True:
            try:
                r = self.db.execute(
                    "SELECT * FROM deliveries WHERE due<=? ORDER BY due,id LIMIT 1",
                    (now(),),
                ).fetchone()
                if r:
                    await self.send_one(r)
            except Exception:
                LOG.exception("Reprise des notifications")
            await asyncio.sleep(1)

    def events(self, mid=0, before=0, limit=60):
        rows = self.db.execute(
            """SELECT id,mid,ts,diff FROM versions WHERE diff!='{}'
         AND (?=0 OR mid=?) AND (?=0 OR id<?) ORDER BY id DESC LIMIT ?""",
            (mid, mid, before, before, limit),
        )
        events = []
        for r in rows:
            changes = json.loads(r["diff"])

            def preview(obj):
                s = obj if isinstance(obj, str) else dump(obj)
                return s[:130] + ("…" if len(s) > 130 else "")

            first = next(iter(changes))
            events.append(
                {
                    "id": r["id"],
                    "mid": r["mid"],
                    "ts": r["ts"],
                    "keys": list(changes),
                    "old": preview(changes[first]["old"]),
                    "new": preview(changes[first]["new"]),
                }
            )
        return events

    def state(self):
        monitors = [
            dict(monitor(r), running=r["id"] in self.running)
            for r in self.db.execute(
                "SELECT m.*,(SELECT count(*) FROM versions v WHERE mid=m.id AND diff!='{}') changes FROM monitors m ORDER BY id DESC"
            )
        ]
        checks, ok = self.db.execute(
            "SELECT count(*),coalesce(sum(ok),0) FROM checks WHERE ts>=?",
            (now() - 86400,),
        ).fetchone()
        total = self.db.execute(
            "SELECT count(*) FROM versions WHERE diff!='{}' AND ts>=?",
            (now() - 604800,),
        ).fetchone()[0]
        deliveries = [
            dict(r)
            for r in self.db.execute(
                "SELECT channel,error,done,due,tries,ts,mid FROM deliveries d JOIN versions v ON v.id=d.vid ORDER BY d.id DESC LIMIT 20"
            )
        ]
        return {
            "monitors": monitors,
            "events": self.events(limit=8),
            "checks": checks,
            "ok": ok,
            "changes": total,
            "deliveries": deliveries,
            "configured": list(self.values),
            "channels": available(self.values),
            "retention": self.retention,
            "server": now(),
        }

    def export(self, fp, mid=0):
        with (
            sqlite3.connect(self.path / "balise.sqlite3") as db,
            zipfile.ZipFile(fp, "w", zipfile.ZIP_DEFLATED) as z,
        ):
            db.row_factory = sqlite3.Row
            db.execute("BEGIN")
            filters = (mid, mid)
            z.writestr(
                "veilles.json",
                dump(
                    [
                        monitor(r)
                        for r in db.execute(
                            "SELECT * FROM monitors WHERE ?=0 OR id=?", filters
                        )
                    ]
                ),
            )
            with z.open("historique.json", "w", force_zip64=True) as f:
                f.write(b"[")
                for n, r in enumerate(
                    db.execute(
                        "SELECT * FROM versions WHERE ?=0 OR mid=? ORDER BY id", filters
                    )
                ):
                    d = dict(r)
                    for k in ("diff", "data"):
                        d[k] = json.loads(d[k])
                    f.write((("," if n else "") + dump(d)).encode())
                f.write(b"]")
            for r in db.execute(
                "SELECT * FROM photos WHERE digest IN (SELECT picture FROM versions WHERE ?=0 OR mid=?)",
                filters,
            ):
                z.writestr("images/" + r["digest"], r["bytes"])
