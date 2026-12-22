"""Public and consent-based sources. Each returns a stable, comparable object."""

import json
import re
from urllib.parse import quote

from cssselect import SelectorError
from lxml import etree, html
from lxml.cssselect import CSSSelector

from net import Problem, valid_url

CATALOG = {}


def module(code, title, group, hint, details, *keys, optional=()):
    CATALOG[code] = {
        "id": code,
        "title": title,
        "group": group,
        "hint": hint,
        "details": details,
        "keys": keys,
        "optional": optional,
    }


module(
    "web",
    "Page web",
    "Web",
    "https://exemple.fr/tarifs",
    "Texte HTML, prix, disponibilité ou zone CSS. Sans exécution de JavaScript.",
)
module(
    "github",
    "GitHub",
    "Web",
    "Identifiant GitHub",
    "Profil, dépôts et activité publique récente. Jeton facultatif pour le quota.",
    optional=("GITHUB_TOKEN",),
)
module(
    "reddit",
    "Reddit",
    "Réseaux",
    "Nom sans u/",
    "Profil, karma et publications récentes via OAuth.",
    "REDDIT_TOKEN",
)
module(
    "twitter",
    "X / Twitter",
    "Réseaux",
    "@identifiant",
    "Profil, biographie, compteurs et messages publics récents. Accès en lecture au profil et aux publications nécessaire.",
    "X_BEARER",
)
module(
    "tiktok",
    "TikTok",
    "Réseaux",
    "me",
    "Compte autorisé par le jeton TikTok. Droits user.info.basic, user.info.profile et user.info.stats.",
    "TIKTOK_TOKEN",
    optional=("TIKTOK_CLIENT_KEY", "TIKTOK_CLIENT_SECRET", "TIKTOK_REFRESH"),
)
module(
    "discord",
    "Discord",
    "Réseaux",
    "Identifiant numérique",
    "Nom, avatar, bannière et badges publics avec votre bot.",
    "DISCORD_BOT_TOKEN",
)
module(
    "snapchat",
    "Snapchat",
    "Réseaux",
    "Identifiant public",
    "Titre, description et image Open Graph du profil public, si disponibles.",
)
module(
    "youtube",
    "YouTube",
    "Médias",
    "ID de chaîne UC…",
    "Dernières vidéos du flux Atom public et nom de chaîne.",
)
module(
    "twitch",
    "Twitch",
    "Médias",
    "Nom de chaîne",
    "Profil, direct, jeu et titre via Helix.",
    "TWITCH_CLIENT_ID",
    "TWITCH_TOKEN",
    optional=("TWITCH_CLIENT_SECRET",),
)
module(
    "deezer",
    "Deezer",
    "Médias",
    "Identifiant numérique",
    "Profil et playlists publiques.",
)
module(
    "letterboxd",
    "Letterboxd",
    "Médias",
    "Identifiant",
    "Journal RSS public, films et notes.",
)
module(
    "anilist",
    "AniList",
    "Médias",
    "Identifiant",
    "Profil, animés, mangas et statistiques via GraphQL.",
)
module(
    "myanimelist",
    "MyAnimeList",
    "Médias",
    "Identifiant",
    "Profil et statistiques publiques via Jikan.",
)
module(
    "vinted",
    "Vinted",
    "Commerce",
    "https://www.vinted.fr/member/…",
    "Métadonnées publiques et annonces visibles dans le HTML initial, selon le pays.",
)
module(
    "strava",
    "Strava",
    "Sport",
    "me",
    "Profil de l’athlète autorisé et ses totaux sportifs. Jeton personnel Strava.",
    "STRAVA_TOKEN",
    optional=("STRAVA_CLIENT_ID", "STRAVA_CLIENT_SECRET", "STRAVA_REFRESH"),
)
module(
    "duolingo",
    "Duolingo",
    "Éducation",
    "Identifiant",
    "Série, XP et cours si le profil est accessible en JSON public.",
)
module(
    "steam",
    "Steam",
    "Jeux",
    "SteamID64 ou pseudo personnalisé",
    "Profil XML public, avatar, niveau de visibilité et texte.",
)
module(
    "chess",
    "Chess.com",
    "Jeux",
    "Identifiant",
    "Profil et classements blitz, bullet, rapide et différé.",
)
module(
    "genshin",
    "Genshin Impact",
    "Jeux",
    "UID numérique",
    "Profil et personnages de la vitrine publique via Enka.Network.",
)
module(
    "honkai",
    "Honkai Star Rail",
    "Jeux",
    "UID numérique",
    "Niveau, succès et vitrine de personnages via Enka.Network.",
)
module(
    "brawlstars",
    "Brawl Stars",
    "Jeux",
    "#TAG",
    "Trophées, victoires, club et combattants. Clé Supercell liée à votre IP.",
    "BRAWL_TOKEN",
)
module(
    "clashroyale",
    "Clash Royale",
    "Jeux",
    "#TAG",
    "Trophées, clan, victoires et cartes. Clé Supercell liée à votre IP.",
    "CLASH_TOKEN",
)
module(
    "osu",
    "osu!",
    "Jeux",
    "Identifiant ou numéro",
    "Profil et classement via l’API v2.",
    "OSU_TOKEN",
    optional=("OSU_CLIENT_ID", "OSU_CLIENT_SECRET"),
)


def css(s):
    if (
        len(s) > 150
        or s.count(" ") + s.count(">") > 12
        or s.count(":") > 4
        or s.count(",") > 4
    ):
        raise Problem("Sélecteur CSS trop complexe.")
    try:
        return CSSSelector(s, translator="html")
    except (SelectorError, etree.Error, ValueError, TypeError):
        raise Problem("Sélecteur CSS invalide.")


def validate(code, target, selectors):
    if code not in CATALOG:
        raise Problem("Module inconnu.")
    if not target.strip():
        raise Problem("Indiquez une cible.")
    t = target.strip()
    if code == "web":
        valid_url(t)
        if len(selectors) > 5:
            raise Problem("Cinq sélecteurs au maximum.")
        for item in selectors:
            css(item)
        return t
    if selectors:
        raise Problem("Les sélecteurs sont réservés au module Web.")
    if code == "vinted":
        u = valid_url(t, True)
        if not re.fullmatch(
            r"(?:www\.)?vinted\.(?:fr|be|com|de|it|es|nl|pl|pt|co\.uk|at|lu|cz|se|dk|fi|ie|lt|hu|ro|sk|hr|gr)",
            u.host,
        ) or not re.fullmatch(r"/member/\d+(?:-[\w.-]+)?/?", u.path):
            raise Problem("Indiquez le lien HTTPS d’un profil Vinted public.")
        return str(u.with_query(None))
    t = t.lstrip("@#")
    if code in ("strava", "tiktok"):
        if t != "me":
            raise Problem("Utilisez « me » pour le compte autorisé.")
    elif code in ("discord", "genshin", "honkai", "deezer"):
        if not re.fullmatch("[0-9]{1,24}", t):
            raise Problem("Identifiant numérique requis.")
    elif code == "youtube":
        if not re.fullmatch(r"UC[\w-]{22}", t):
            raise Problem("Utilisez l’identifiant UC… de 24 caractères.")
    elif code in ("clashroyale", "brawlstars"):
        if not re.fullmatch("[a-zA-Z0-9]{3,20}", t):
            raise Problem("Tag joueur invalide.")
        t = t.upper()
    elif not re.fullmatch(r"[\w. -]{1,90}", t) or t in (".", ".."):
        raise Problem("Indiquez le nom du compte, sans URL.")
    return t


def pick(obj, attrs):
    return {k: obj[k] for k in attrs.split() if obj.get(k) is not None}


def compact(text):
    return " ".join(text.split())


def page(text, selectors=(), social=None):
    if not text.strip():
        raise Problem("Page vide.")
    if not re.search(r"<[a-zA-Z!]", text[:512]) and not selectors and not social:
        return {"texte": compact(text)[:60000]}
    doc = html.fromstring(text)
    for el in doc.xpath("//script|//style|//noscript|//template|//*[@hidden]"):
        if el.getparent() is not None:
            el.drop_tree()
    title = compact(doc.findtext(".//title", ""))
    if re.search(
        r"just a moment|attention required|access denied|robot check|captcha|un instant…|vérification de sécurité",
        title,
        re.IGNORECASE,
    ) or doc.xpath('//*[@id="challenge-form"]'):
        raise Problem("Accès bloqué par le site. Aucun relevé enregistré.")
    if social:
        out = {}
        for el in doc.xpath("//meta[@content]"):
            key = {
                "og:title": "titre",
                "og:description": "description",
                "og:image": "avatar",
            }.get(el.get("property", "").lower())
            if key and el.get("content"):
                out[key] = el.get("content")[:3000]
        if "titre" not in out or len(out) < 2:
            raise Problem("Aucune métadonnée de profil exploitable.")
        if social == "vinted":
            items = {
                a.get("href").split("?")[0]: a.get("title")
                or compact(a.text_content())[:150]
                for a in doc.xpath('//a[contains(@href,"/items/")]')[:100]
            }
            if items:
                out["annonces"] = items
        return out
    out = {}
    if selectors:
        for s in selectors:
            found = css(s)(doc)
            if not found:
                raise Problem("Aucun élément pour le sélecteur " + s[:90] + ".")
            out[s] = [
                compact(" ".join(n.itertext()))[:6000]
                or n.get("content")
                or n.get("value")
                or n.get("src")
                or n.get("href")
                or ""
                for n in found[:50]
            ]
        return out
    body = doc.find("body")
    content = compact(" ".join((body if body is not None else doc).itertext()))
    if not content:
        raise Problem(
            "Aucun texte visible dans le HTML. La page exige peut-être JavaScript."
        )
    return {"titre": title, "texte": content[:60000]}


def feed(text, code):
    root = etree.fromstring(
        text.encode("utf8"),
        parser=etree.XMLParser(resolve_entities=False, no_network=True, load_dtd=False),
    )
    if root.getroottree().docinfo.doctype:
        raise Problem("Type XML non autorisé.")
    for el in root.iter():
        if isinstance(el.tag, str):
            el.tag = etree.QName(el).localname
    if code == "steam":
        if not root.findtext("steamID"):
            raise Problem("Profil Steam indisponible.")
        return {
            k: root.findtext(k)
            for k in (
                "steamID",
                "avatarFull",
                "summary",
                "privacyState",
                "memberSince",
                "customURL",
                "headline",
            )
            if root.findtext(k)
        }
    channel = root.find("channel") if code == "letterboxd" else root
    if channel is None or not channel.findtext("title"):
        raise Problem("Flux public indisponible.")
    fields = (
        "title",
        "filmTitle",
        "memberRating",
        "watchedDate",
        "link",
        "pubDate",
        "published",
        "videoId",
    )
    return {
        "titre": channel.findtext("title"),
        "publications": [
            {k: item.findtext(k) for k in fields if item.findtext(k)}
            for item in channel.findall("item" if code == "letterboxd" else "entry")[
                :25
            ]
        ],
    }


async def collect(m, keys, get):
    code = m["module"]
    target = validate(code, m["target"], m["selectors"])
    if any(not keys.get(k) for k in CATALOG[code]["keys"]):
        raise Problem("Clé manquante. Ouvrez Modules pour configurer cette source.")
    t = quote(target, safe="")

    def auth(k):
        return {"Authorization": "Bearer " + keys[k]}

    if code == "web":
        result = page(await get.text(target), m["selectors"])
    elif code == "github":
        base = "https://api.github.com/users/" + t
        h = auth("GITHUB_TOKEN") if keys.get("GITHUB_TOKEN") else {}
        result = pick(
            await get.json(base, h),
            "login name bio avatar_url followers following public_repos blog company",
        )
        events = await get.json(base + "/events/public?per_page=15", h)
        result["activité"] = [
            dict(
                pick(i, "id type created_at"),
                repo=i["repo"]["name"],
                ref=(i.get("payload") or {}).get("ref"),
            )
            for i in events
        ]
    elif code == "reddit":
        base = "https://oauth.reddit.com/user/" + t
        h = auth("REDDIT_TOKEN")
        result = pick(
            (await get.json(base + "/about", h))["data"],
            "name icon_img link_karma comment_karma total_karma",
        )
        posts = (await get.json(base + "/submitted?limit=15&raw_json=1", h))["data"][
            "children"
        ]
        result["publications"] = [
            pick(p["data"], "id title selftext permalink subreddit") for p in posts
        ]
    elif code == "twitter":
        h = auth("X_BEARER")
        obj = (
            await get.json(
                "https://api.x.com/2/users/by/username/"
                + t
                + "?user.fields=description,public_metrics,profile_image_url,verified,protected",
                h,
            )
        )["data"]
        result = pick(
            obj, "username name description public_metrics profile_image_url verified"
        )
        if not obj.get("protected"):
            posts = await get.json(
                "https://api.x.com/2/users/"
                + quote(str(obj["id"]), safe="")
                + "/tweets?max_results=10",
                h,
            )
            result["publications"] = [pick(p, "id text") for p in posts.get("data", [])]
    elif code == "tiktok":
        fields = "open_id,display_name,avatar_url,bio_description,follower_count,following_count,likes_count,video_count"
        result = pick(
            (
                await get.json(
                    "https://open.tiktokapis.com/v2/user/info/?fields=" + fields,
                    auth("TIKTOK_TOKEN"),
                )
            )["data"]["user"],
            fields.replace(",", " "),
        )
    elif code == "discord":
        obj = await get.json(
            "https://discord.com/api/v10/users/" + t,
            {"Authorization": "Bot " + keys["DISCORD_BOT_TOKEN"]},
        )
        result = pick(obj, "username global_name banner accent_color public_flags")
        if obj.get("avatar"):
            result["avatar"] = (
                "https://cdn.discordapp.com/avatars/" + t + "/" + obj["avatar"] + ".png"
            )
    elif code in ("snapchat", "vinted"):
        result = page(
            await get.text(
                target if code == "vinted" else "https://www.snapchat.com/add/" + t
            ),
            social=code,
        )
    elif code in ("steam", "youtube", "letterboxd"):
        url = {
            "steam": "https://steamcommunity.com/"
            + ("profiles/" if t.isdigit() else "id/")
            + t
            + "/?xml=1",
            "youtube": "https://www.youtube.com/feeds/videos.xml?channel_id=" + t,
            "letterboxd": "https://letterboxd.com/" + t + "/rss/",
        }[code]
        result = feed(await get.text(url), code)
    elif code == "twitch":
        h = dict(auth("TWITCH_TOKEN"), **{"Client-Id": keys["TWITCH_CLIENT_ID"]})
        base = "https://api.twitch.tv/helix/"
        result = pick(
            (await get.json(base + "users?login=" + t, h))["data"][0],
            "display_name broadcaster_type description profile_image_url",
        )
        live = (await get.json(base + "streams?user_login=" + t, h))["data"]
        result["direct"] = (
            pick(live[0], "game_name title started_at") if live else False
        )
    elif code == "deezer":
        base = "https://api.deezer.com/user/" + t
        result = pick(
            await get.json(base),
            "name picture_big country nb_album nb_artist nb_playlist nb_fan",
        )
        result["playlists"] = [
            pick(p, "id title nb_tracks")
            for p in (await get.json(base + "/playlists?limit=50"))["data"]
        ]
    elif code == "anilist":
        query = "query($name: String!){User(name:$name){name about avatar{large} statistics{anime{count episodesWatched meanScore} manga{count chaptersRead meanScore}}}}"
        obj = (
            await get.json(
                "https://graphql.anilist.co",
                body={"query": query, "variables": {"name": target}},
            )
        )["data"]["User"]
        result = pick(obj, "name about statistics")
        result["avatar"] = obj["avatar"]["large"]
    elif code == "myanimelist":
        obj = (await get.json("https://api.jikan.moe/v4/users/" + t + "/full"))["data"]
        result = pick(obj, "username statistics about")
        result["avatar"] = obj["images"]["jpg"]["image_url"]
    elif code == "strava":
        h = auth("STRAVA_TOKEN")
        base = "https://www.strava.com/api/v3/"
        obj = await get.json(base + "athlete", h)
        result = pick(
            obj,
            "id username firstname lastname bio profile follower_count friend_count",
        )
        result["totaux"] = pick(
            await get.json(base + "athletes/" + str(int(obj["id"])) + "/stats", h),
            "all_run_totals all_ride_totals all_swim_totals ytd_run_totals ytd_ride_totals ytd_swim_totals",
        )
    elif code == "duolingo":
        obj = (
            await get.json(
                "https://www.duolingo.com/2017-06-30/users?username="
                + t
                + "&fields=users%7Busername,name,streak,totalXp,courses,hasPlus%7D"
            )
        )["users"][0]
        result = pick(obj, "username name streak totalXp hasPlus")
        result["cours"] = [pick(i, "id title xp") for i in obj.get("courses", [])]
    elif code == "chess":
        base = "https://api.chess.com/pub/player/" + t.lower()
        result = pick(
            await get.json(base), "username avatar followers name title league"
        )
        stats = await get.json(base + "/stats")
        result["classements"] = {
            k: v["last"]["rating"]
            for k, v in stats.items()
            if k.startswith("chess_") and "last" in v
        }
    elif code == "genshin":
        obj = (await get.json("https://enka.network/api/uid/" + t))["playerInfo"]
        result = pick(
            obj,
            "nickname level signature worldLevel finishAchievementNum towerFloorIndex towerLevelIndex showAvatarInfoList",
        )
    elif code == "honkai":
        obj = (await get.json("https://enka.network/api/hsr/uid/" + t))["detailInfo"]
        result = pick(obj, "nickname level signature worldLevel recordInfo")
        result["personnages"] = [
            pick(i, "avatarId level rank") for i in obj.get("avatarDetailList", [])
        ]
    elif code in ("brawlstars", "clashroyale"):
        key = "BRAWL_TOKEN" if code == "brawlstars" else "CLASH_TOKEN"
        obj = await get.json(
            "https://api." + code + ".com/v1/players/%23" + t, auth(key)
        )
        result = pick(
            obj,
            "name trophies highestTrophies bestTrophies expLevel 3vs3Victories soloVictories duoVictories club clan wins losses arena",
        )
        field = "brawlers" if code == "brawlstars" else "cards"
        result[field] = sorted(
            [pick(i, "id name power level trophies count") for i in obj.get(field, [])],
            key=lambda i: i.get("id", 0),
        )
    elif code == "osu":
        obj = await get.json(
            "https://osu.ppy.sh/api/v2/users/"
            + t
            + "?key="
            + ("id" if t.isdigit() else "username"),
            auth("OSU_TOKEN"),
        )
        result = pick(obj, "username avatar_url level follower_count country_code")
        result["statistiques"] = pick(
            obj["statistics"],
            "global_rank country_rank pp play_count hit_accuracy level",
        )
    else:
        raise Problem("Module inconnu.")
    if not result:
        raise Problem("Aucun champ exploitable reçu.")
    if len(json.dumps(result, ensure_ascii=False).encode()) > 300000:
        raise Problem("Relevé trop volumineux. Réduisez la sélection.")
    return result
