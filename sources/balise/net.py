"""Small bounded HTTP client. Check the actual IP selected for each socket."""

import asyncio
import ipaddress
import json
import socket
import zlib

import aiohttp
from yarl import URL


class Problem(Exception):
    """Only these messages are safe to show in the UI."""


class Expired(Problem):
    pass


def public_ip(host):
    try:
        addr = ipaddress.ip_address(host.split("%")[0])
    except ValueError:
        raise Problem("Adresse IP incorrecte.")
    if addr.version == 6:
        if addr.ipv4_mapped:
            return public_ip(str(addr.ipv4_mapped))
        if (
            addr.sixtofour
            or addr.teredo
            or addr in ipaddress.ip_network("64:ff9b::/96")
            or addr in ipaddress.ip_network("64:ff9b:1::/48")
        ):
            raise Problem("Adresse de transition refusée.")
    if (
        not addr.is_global
        or addr.is_reserved
        or addr.is_multicast
        or addr.is_loopback
        or addr.is_link_local
    ):
        raise Problem("Seules les adresses Internet publiques sont acceptées.")


def socket_factory(info):
    family, kind, proto, _, addr = info
    public_ip(addr[0])
    return socket.socket(family, kind, proto)


def valid_url(url, https=False):
    try:
        u = URL(url)
        if (
            u.scheme not in (["https"] if https else ["http", "https"])
            or not u.host
            or u.user is not None
            or u.password is not None
            or u.port not in (80, 443)
            or "%" in u.host
            or "\\" in u.host
            or len(str(u)) > 2500
        ):
            raise ValueError()
        host = u.host.lower().rstrip(".")
        if (
            host.endswith((".internal", ".local", ".localhost", ".home.arpa"))
            or host == "localhost"
        ):
            raise Problem("Adresse locale refusée.")
        try:
            ipaddress.ip_address(host)
        except ValueError:
            if "." not in host:
                raise Problem("Domaine public requis.")
        else:
            public_ip(host)
        return u.with_fragment(None)
    except (TypeError, UnicodeError, ValueError):
        raise Problem(
            "Adresse incorrecte. Utilisez une URL publique "
            + ("HTTPS." if https else "HTTP ou HTTPS.")
        )


def client():
    return aiohttp.ClientSession(
        connector=aiohttp.TCPConnector(
            socket_factory=socket_factory, limit=10, limit_per_host=3
        ),
        cookie_jar=aiohttp.DummyCookieJar(),
        timeout=aiohttp.ClientTimeout(total=15, connect=6),
        headers={
            "User-Agent": "Balise/0.1 (self-hosted change monitor)",
            "Accept-Encoding": "identity",
        },
        trust_env=False,
        auto_decompress=False,
    )


class Fetch:
    def __init__(self, session):
        self.session = session

    async def request(
        self,
        url,
        *,
        headers=None,
        body=None,
        limit=3000000,
        follow=False,
        secure=False,
        form=None,
    ):
        for _ in range(5):
            u = valid_url(url, secure)
            async with self.session.request(
                "GET" if body is None and form is None else "POST",
                u,
                json=body,
                data=form,
                headers=headers or {},
                allow_redirects=False,
            ) as response:
                if (
                    response.status in (301, 302, 303, 307, 308)
                    and follow
                    and not headers
                    and body is None
                    and "Location" in response.headers
                ):
                    url = u.join(URL(response.headers["Location"]))
                    secure = secure or u.scheme == "https"
                    continue
                if response.status == 401:
                    raise Expired("HTTP 401 · Accès non autorisé, vérifiez le jeton.")
                if not 200 <= response.status < 300:
                    why = {
                        403: "Accès refusé par la source.",
                        404: "Cible introuvable.",
                        429: "Quota atteint, espacez les vérifications.",
                    }
                    raise Problem(
                        f"HTTP {response.status} · "
                        + why.get(response.status, "Réponse inattendue de la source.")
                    )
                encoding = response.headers.get("Content-Encoding", "identity").lower()
                if encoding not in ("identity", "gzip", "deflate"):
                    raise Problem("La source impose un encodage non pris en charge.")
                data = bytearray()
                async for part in response.content.iter_chunked(65536):
                    data.extend(part)
                    if len(data) > limit:
                        raise Problem("Réponse trop volumineuse.")
                if encoding != "identity":
                    codec = zlib.decompressobj(31 if encoding == "gzip" else 15)
                    data = codec.decompress(data, limit + 1)
                    if len(data) > limit or not codec.eof or codec.unused_data:
                        raise Problem(
                            "Réponse compressée invalide ou trop volumineuse."
                        )
                return bytes(data), response.content_type, response.charset
        raise Problem("Trop de redirections.")

    async def text(self, url):
        data, mime, enc = await self.request(url, follow=True)
        if not (
            mime.startswith("text/")
            or mime
            in (
                "application/xml",
                "application/json",
                "application/rss+xml",
                "application/atom+xml",
                "application/xhtml+xml",
            )
        ):
            raise Problem("La source ne renvoie pas de contenu texte.")
        try:
            return data.decode(enc or "utf-8", "replace")
        except (UnicodeError, LookupError):
            return data.decode("utf-8", "replace")

    async def json(self, url, headers=None, body=None):
        data, _, _ = await self.request(url, headers=headers, body=body, secure=True)
        obj = json.loads(data)
        if isinstance(obj, dict) and (
            obj.get("errors")
            or obj.get("error")
            and not (
                isinstance(obj["error"], dict) and obj["error"].get("code") == "ok"
            )
        ):
            raise Problem(
                "La source a renvoyé une erreur. Vérifiez la cible et les autorisations."
            )
        return obj

    async def picture(self, url):
        data, _, _ = await self.request(url, secure=True, follow=True, limit=1000000)
        if data.startswith(b"\x89PNG\r\n\x1a\n"):
            return "png", data
        if data.startswith(b"\xff\xd8\xff"):
            return "jpg", data
        if data.startswith(b"RIFF") and data[8:12] == b"WEBP":
            return "webp", data
        if data.startswith((b"GIF87a", b"GIF89a")):
            return "gif", data
        raise Problem("Image non reconnue.")


def friendly(e):
    if isinstance(e, Problem):
        return str(e)
    if isinstance(e, asyncio.TimeoutError):
        return "Délai de réponse dépassé."
    if isinstance(e, (aiohttp.ClientError, OSError)):
        return "Connexion impossible. Vérifiez le réseau et la source."
    return "Données inattendues. Vérifiez le format de la cible et les droits d’accès."
