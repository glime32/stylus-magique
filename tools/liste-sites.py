#!/usr/bin/env python3
"""Une adresse publique par site habillé par Stylus téléphone, pour tools/noir.py. Jamais l'historique : seulement le style.

    python3 tools/liste-sites.py > sites.txt
"""
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from etude import lire  # noqa: E402

STYLE = Path(__file__).resolve().parent.parent / "stylus-telephone.user.css"
# une page de contenu dit plus que l'accueil
PAGES = {
    "wikipedia.org": ["https://fr.wikipedia.org/wiki/Int%C3%A9grale_de_Riemann", "https://fr.m.wikipedia.org/wiki/Montpellier"],
    "wiktionary.org": ["https://fr.wiktionary.org/wiki/maison"],
    "wikibooks.org": ["https://fr.wikibooks.org/wiki/Accueil"],
    "wikiversity.org": ["https://fr.wikiversity.org/wiki/Limites_d%27une_fonction"],
    "duckduckgo.com": ["https://duckduckgo.com/", "https://duckduckgo.com/?q=theoreme+de+rolle"],
    "startpage.com": ["https://www.startpage.com/"],
    "github.com": ["https://github.com/", "https://github.com/torvalds/linux", "https://github.com/torvalds/linux/blob/master/Makefile"],
    "youtube.com": ["https://m.youtube.com/", "https://m.youtube.com/results?search_query=analyse+l1", "https://m.youtube.com/watch?v=aqz-KE-bpKQ"],
    "soundcloud.com": ["https://soundcloud.com/discover"],
    "stackoverflow.com": ["https://stackoverflow.com/questions/11227809/why-is-processing-a-sorted-array-faster-than-processing-an-unsorted-array"],
    "stackexchange.com": ["https://math.stackexchange.com/questions"],
    "reddit.com": ["https://www.reddit.com/r/france/"],
    "docs.python.org": ["https://docs.python.org/3/tutorial/controlflow.html"],
    "wiki.archlinux.org": ["https://wiki.archlinux.org/title/Systemd"],
    "developer.mozilla.org": ["https://developer.mozilla.org/fr/docs/Web/CSS"],
    "minecraft.wiki": ["https://minecraft.wiki/w/Redstone_Dust"],
    "fandom.com": ["https://clashofclans.fandom.com/wiki/Clash_of_Clans_Wiki"],
    "store.steampowered.com": ["https://store.steampowered.com/"],
    "chess.com": ["https://www.chess.com/fr"],
    "imdb.com": ["https://www.imdb.com/title/tt0111161/"],
    "allocine.fr": ["https://www.allocine.fr/"],
    "vinted.fr": ["https://www.vinted.fr/", "https://www.vinted.fr/catalog?search_text=pull"],
    "aliexpress.com": ["https://fr.aliexpress.com/"],
    "amazon.fr": ["https://www.amazon.fr/", "https://www.amazon.fr/s?k=cable+usb"],
    "leboncoin.fr": ["https://www.leboncoin.fr/"],
    "lemonde.fr": ["https://www.lemonde.fr/"],
    "bibmath.net": ["https://www.bibmath.net/dico/index.php?action=affiche&quoi=./r/rolle.html"],
    "larousse.fr": ["https://www.larousse.fr/dictionnaires/francais/maison/48725"],
    "wordreference.com": ["https://www.wordreference.com/enfr/house"],
    "reverso.net": ["https://context.reverso.net/traduction/anglais-francais/house"],
    "cppreference.com": ["https://en.cppreference.com/w/c/io/fprintf"],
    "arxiv.org": ["https://arxiv.org/list/math/recent"],
    "oeis.org": ["https://oeis.org/A000045"],
    "mathworld.wolfram.com": ["https://mathworld.wolfram.com/RiemannIntegral.html"],
    "w3schools.com": ["https://www.w3schools.com/css/"],
    "geeksforgeeks.org": ["https://www.geeksforgeeks.org/c/c-programming-language/"],
    "realpython.com": ["https://realpython.com/python-lists-tuples/"],
    "pypi.org": ["https://pypi.org/project/numpy/"],
    "huggingface.co": ["https://huggingface.co/models"],
    "leetcode.com": ["https://leetcode.com/problemset/"],
    "codeforces.com": ["https://codeforces.com/problemset"],
    "cses.fi": ["https://cses.fi/problemset/"],
    "projecteuler.net": ["https://projecteuler.net/problem=1"],
    "myanimelist.net": ["https://myanimelist.net/topanime.php"],
    "anilist.co": ["https://anilist.co/search/anime"],
    "mangadex.org": ["https://mangadex.org/"],
    "modrinth.com": ["https://modrinth.com/discover/plugins"],
    "curseforge.com": ["https://www.curseforge.com/minecraft"],
    "genius.com": ["https://genius.com/"],
    "translate.google.com": ["https://translate.google.com/?sl=en&tl=fr"],
    "play.google.com": ["https://play.google.com/store/apps"],
    "support.google.com": ["https://support.google.com/chrome/"],
    "news.google.com": ["https://news.google.com/home?hl=fr"],
    "moodle.umontpellier.fr": ["https://moodle.umontpellier.fr/login/index.php"],
    "cas.umontpellier.fr": ["https://cas.umontpellier.fr/cas/login"],
    "status.claude.com": ["https://status.claude.com/"],
    "code.claude.com": ["https://code.claude.com/docs/en/overview"],
    "ocaml.org": ["https://ocaml.org/docs"],
    "meteofrance.com": ["https://meteofrance.com/previsions-meteo-france/montpellier/34000"],
    "pagesjaunes.fr": ["https://www.pagesjaunes.fr/"],
    "devdocs.io": ["https://devdocs.io/c/"],
    "twitch.tv": ["https://m.twitch.tv/"],
    "messages.google.com": [], "web.whatsapp.com": [], "web.telegram.org": [], "keep.google.com": [], "mail.google.com": [],
}
NUS = {"wikipedia.org", "scan-manga.com", "clash.ninja", "coc.guide", "lichess.org", "bsky.app", "godbolt.org", "regex101.com"}


def main():
    t = STYLE.read_text()
    vus, sortie = set(), []
    for n in lire(t, t.index("==/UserStyle== */") + 17, len(t)):
        if n.sorte != "bloc":
            continue
        for f, a in re.findall(r'(domain|url-prefix)\("([^"\\]+)"\)', n.tete):
            hote = re.sub(r"^https?://", "", a).strip("/")
            if a in ("http", "https:", "file:") or not hote or "chrome-extension" in a or hote in vus:
                continue
            vus.add(hote)
            if hote in PAGES:
                sortie += PAGES[hote]
            elif "/" in hote:
                sortie.append(f"https://{hote}")
            else:
                www = "" if hote in NUS or hote.count(".") > 1 or hote.startswith("www.") else "www."
                sortie.append(f"https://{www}{hote}/")
    print("\n".join(dict.fromkeys(sortie)))


if __name__ == "__main__":
    main()
