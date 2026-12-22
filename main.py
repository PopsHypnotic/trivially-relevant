"""Trivially Relevant v2 - tap anywhere, get a fact. No questions, ever."""
import os, random, re, time, html
import httpx
from fastapi import FastAPI, Request, Response
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, Response as RawResponse

app = FastAPI(title="Trivially Relevant")
NASA_KEY = os.environ.get("NASA_API_KEY", "DEMO_KEY")
TIP_EVERY = int(os.environ.get("TIP_EVERY", "10"))
TIP = {
    "content": os.environ.get("TIP_TEXT",
        "Enjoying the void? Trivially Relevant runs on caffeine and vitriol. Tips are welcome, never expected — the facts are free either way."),
    "url": os.environ.get("TIP_URL", ""),  # set once Dwight picks a tip account (Ko-fi, Buy Me a Coffee, etc.)
}
TIMEOUT = httpx.Timeout(4.0)
_apod_cache = {"day": None, "text": None}

FALLBACKS = [
    "Honey never spoils. Sealed pots found in ancient Egyptian tombs are still edible.",
    "Octopuses have three hearts, and two of them stop beating when they swim.",
    "There are more possible chess games than atoms in the observable universe.",
    "Bananas are berries, but strawberries are not, botanically speaking.",
    "The first oranges were green, not orange.",
]

async def get_json(client, url, **kw):
    r = await client.get(url, timeout=TIMEOUT, headers={"User-Agent": "TriviallyRelevant/2.0"}, **kw)
    r.raise_for_status()
    return r.json()

async def fetch_nasa(c):
    today = time.strftime("%Y-%m-%d")
    if _apod_cache["day"] == today and _apod_cache["text"]:
        return _apod_cache["text"]
    d = await get_json(c, "https://api.nasa.gov/planetary/apod", params={"api_key": NASA_KEY})
    text = f"Cosmic Event: {d.get('title')}. {(d.get('explanation') or '')[:220]}..."
    _apod_cache.update(day=today, text=text)
    return text

async def fetch_wiki(c):
    d = await get_json(c, "https://en.wikipedia.org/api/rest_v1/page/random/summary")
    return d.get("extract") or FALLBACKS[0]

async def fetch_numbers(c):
    d = await get_json(c, "https://numbersapi.com/random/trivia?json")
    return d.get("text") or FALLBACKS[1]

async def fetch_useless(c):
    d = await get_json(c, "https://uselessfacts.jsph.pl/api/v2/facts/random")
    return d.get("text") or FALLBACKS[2]

async def fetch_advice(c):
    d = await get_json(c, "https://api.adviceslip.com/advice")
    return d["slip"]["advice"]

async def fetch_quote(c):
    d = await get_json(c, "https://api.quotable.io/random")
    return f"\"{d['content']}\" — {d['author']}"

async def fetch_poetry(c):
    d = await get_json(c, "https://poetrydb.org/random")
    p = d[0]
    lines = " / ".join(p["lines"][:4])
    return f"{lines} — {p['author']}, \"{p['title']}\""

async def fetch_art(c):
    # Prefer works that actually have a story attached
    page = random.randint(1, 60)
    d = await get_json(c, "https://api.artic.edu/api/v1/artworks/search",
                       params={"q": "painting", "limit": 25, "page": page,
                               "fields": "title,artist_title,date_display,medium_display,dimensions,credit_line,description,style_title,place_of_origin,classification_titles"})
    works = [a for a in d.get("data", []) if a.get("title")]
    if not works:
        raise ValueError("no artwork")
    a = random.choice(works)
    title = a["title"]
    artist = a.get("artist_title") or "an unknown artist"
    date = a.get("date_display") or "an unknown date"
    desc = re.sub("<[^>]+>", "", a.get("description") or "").strip()
    if desc:
        first = desc.split(". ")[0].strip()
        if len(first) > 40:
            return f"\"{title}\" ({date}) by {artist}: {first}."
    bits = []
    if a.get("medium_display"):
        bits.append(f"made with {a['medium_display'].lower()}")
    if a.get("place_of_origin"):
        bits.append(f"from {a['place_of_origin']}")
    if a.get("style_title"):
        bits.append(f"in the {a['style_title']} style")
    if a.get("dimensions"):
        bits.append(f"measuring {a['dimensions'].split(';')[0].strip()}")
    detail = ", ".join(bits) if bits else "now held in Chicago"
    credit = f" It came to the museum via {a['credit_line'].lower()}." if a.get("credit_line") else ""
    return f"\"{title}\" ({date}) by {artist} was {detail}.{credit}"

async def fetch_xkcd(c):
    latest = await get_json(c, "https://xkcd.com/info.0.json")
    n = random.randint(1, latest["num"])
    d = await get_json(c, f"https://xkcd.com/{n}/info.0.json")
    return f"xkcd #{d['num']}, \"{d['title']}\": {d.get('alt','')}"

async def fetch_country(c):
    d = await get_json(c, "https://restcountries.com/v3.1/all", params={"fields": "name,capital,population,region"})
    x = random.choice(d)
    cap = (x.get("capital") or ["an unnamed capital"])[0]
    return f"{x['name']['common']} is in {x.get('region','the world')}, its capital is {cap}, and about {x.get('population',0):,} people live there."

async def fetch_pokemon(c):
    n = random.randint(1, 1025)
    d = await get_json(c, f"https://pokeapi.co/api/v2/pokemon/{n}")
    types = ", ".join(t["type"]["name"] for t in d["types"])
    return f"#{d['id']} {d['name'].title()} is a {types} type, {d['height']/10} m tall and {d['weight']/10} kg."

async def fetch_quake(c):
    d = await get_json(c, "https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/significant_day.geojson")
    feats = d.get("features") or []
    if not feats:
        return "No significant earthquakes were recorded anywhere on Earth in the last day. A quiet planet, for once."
    p = random.choice(feats)["properties"]
    return f"A magnitude {p['mag']} earthquake struck {p['place']} recently, per the USGS."

async def fetch_weather(c):
    # York, PA - Dwight's home turf
    d = await get_json(c, "https://api.open-meteo.com/v1/forecast",
                       params={"latitude": 39.9626, "longitude": -76.7277,
                               "current": "temperature_2m,wind_speed_10m", "temperature_unit": "fahrenheit"})
    cur = d["current"]
    return f"Right now in York, Pennsylvania it is {cur['temperature_2m']}°F with wind at {cur['wind_speed_10m']} km/h."

ENGINES = {
    "nasa": fetch_nasa, "wiki": fetch_wiki, "numbers": fetch_numbers,
    "useless": fetch_useless, "advice": fetch_advice, "quote": fetch_quote,
    "poetry": fetch_poetry, "art": fetch_art, "xkcd": fetch_xkcd,
    "country": fetch_country, "pokemon": fetch_pokemon,
    "quake": fetch_quake, "weather": fetch_weather,
}

@app.get("/get-discovery")
async def get_discovery(request: Request, response: Response):
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    try:
        taps = int(request.cookies.get("taps", "0")) + 1
    except ValueError:
        taps = 1
    response.set_cookie("taps", str(taps), max_age=60*60*24*30, samesite="lax")
    if TIP_EVERY and taps % TIP_EVERY == 0:
        return {"content": TIP["content"], "is_sponsored": False, "is_tip": True,
                "type": "tip", "url": TIP["url"], "taps": taps}
    keys = list(ENGINES)
    random.shuffle(keys)
    async with httpx.AsyncClient(trust_env=False) as client:
        for key in keys[:3]:  # try up to 3 sources before falling back
            try:
                content = await ENGINES[key](client)
                if content and "?" not in content[:1]:
                    return {"content": html.unescape(content), "is_sponsored": False, "is_tip": False,
                            "type": key, "taps": taps}
            except Exception:
                continue
    return {"content": random.choice(FALLBACKS), "is_sponsored": False, "is_tip": False,
            "type": "fallback", "taps": taps}

@app.get("/health")
async def health():
    return {"ok": True, "engines": sorted(ENGINES)}


@app.get("/og.png")
async def og_image():
    """Link-preview image, drawn on the fly (no binary file in the repo)."""
    import io
    from PIL import Image, ImageDraw, ImageFont
    img = Image.new("RGB", (1200, 630), (16, 6, 32))
    d = ImageDraw.Draw(img)
    for y in range(630):
        d.line([(0, y), (1200, y)], fill=(16 + y // 18, 6, 32 + y // 10))
    def font(size):
        for path in ("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
                     "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"):
            try:
                return ImageFont.truetype(path, size)
            except Exception:
                continue
        return ImageFont.load_default()
    d.text((600, 250), "Trivially Relevant", font=font(84), fill=(255, 255, 255), anchor="mm")
    d.text((600, 360), "Tap anywhere. Get a fact.", font=font(42), fill=(196, 181, 253), anchor="mm")
    buf = io.BytesIO(); img.save(buf, "PNG")
    return RawResponse(buf.getvalue(), media_type="image/png",
                       headers={"Cache-Control": "public, max-age=86400"})

app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/")
async def read_root():
    return FileResponse("static/index.html")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=int(os.environ.get("PORT", "8080")))
