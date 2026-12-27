import json, re, html, urllib.request
import xml.etree.ElementTree as ET

def baixar(u):
    r = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0", "Cookie": "SOCS=CAI", "Accept-Language": "pt-BR"})
    return urllib.request.urlopen(r, timeout=30).read().decode("utf-8", "ignore")

canais = json.loads(re.search(r"const CANAIS = (\[.*?\]);", open("index.html", encoding="utf-8").read()).group(1))
try:
    dados = json.load(open("dados.json", encoding="utf-8"))
except FileNotFoundError:
    dados = {}

ns = {"a": "http://www.w3.org/2005/Atom", "yt": "http://www.youtube.com/xml/schemas/2015"}
for c in canais:
    try:
        p = baixar("https://www.youtube.com/" + (c if c.startswith("@") else "channel/" + c))
        cid = re.search(r'<link rel="canonical" href="https://www\.youtube\.com/channel/(UC[\w-]{22})"', p).group(1)
        meta = lambda n: html.unescape(re.search(f'<meta property="og:{n}" content="([^"]*)"', p).group(1))
        d = dados.setdefault(c, {})
        d.update(nome=meta("title"), foto=meta("image"))
        # UULF = lista de envios sem Shorts; se o canal não tiver, usa todos os envios
        feed = "https://www.youtube.com/feeds/videos.xml?"
        try:
            e = ET.fromstring(baixar(feed + "playlist_id=UULF" + cid[2:])).find("a:entry", ns)
        except Exception:
            e = None
        if e is None:
            e = ET.fromstring(baixar(feed + "channel_id=" + cid)).find("a:entry", ns)
        if e is not None:
            d["video"] = {"id": e.findtext("yt:videoId", namespaces=ns), "titulo": e.findtext("a:title", namespaces=ns), "data": e.findtext("a:published", namespaces=ns)}
        print("ok", c)
    except Exception as erro:
        print("falhou", c, erro)

json.dump(dados, open("dados.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
