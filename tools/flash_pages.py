"""Pages piégées pour flash.py --pieges : tout ce qui peut blanchir l'écran pendant un chargement, servi ici, sans réseau."""
import http.server
import os
import ssl
import subprocess
import threading
import time

TEXTE = "<h1>Titre de la page</h1>" + "<p>Un texte assez long pour être lu, avec un <a href=#>lien</a>.</p>" * 12
TETE = "<!doctype html><html><head><meta charset=utf-8><title>piège</title>"
BLANC = "<style>body{background:#fff;color:#111}</style>"
RETIRE = "<script>setTimeout(()=>document.getElementById('v').remove(),1000)</script>"

# morceaux envoyés l'un après l'autre ; un nombre est une attente en secondes
CAS = {
    "lent": [TETE, .8, BLANC + "</head><body>", .8, TEXTE],
    "css-tardif": [TETE + "</head><body>" + TEXTE + "<link rel=stylesheet href=/lent.css>" + TEXTE],
    "voile": [TETE + BLANC + "</head><body><div id=v class=loader style='position:fixed;inset:0;background:#fff;z-index:9'><b>…</b></div>" + TEXTE + RETIRE],
    "voile-vide": [TETE + BLANC + "<style>.pre{position:fixed;inset:0;background:#fff;z-index:9}</style></head><body><div id=v class=pre></div>" + TEXTE + RETIRE],
    "voile-degrade": [TETE + BLANC + "<style>.pre{position:fixed;inset:0;background:linear-gradient(#fff,#f4f4f4);z-index:9}</style></head><body><div id=v class=pre><b>…</b></div>" + TEXTE + RETIRE],
    "voile-before": [TETE + BLANC + "<style>.pre::before{content:'';position:fixed;inset:0;background:#fff;z-index:9}</style></head><body><div id=v class=pre></div>" + TEXTE + RETIRE],
    "voile-svg": [TETE + BLANC + "</head><body><svg id=v style='position:fixed;inset:0;width:100%;height:100%;z-index:9'><rect width=100% height=100% fill=#fff /></svg>" + TEXTE + RETIRE],
    "voile-progress": [TETE + BLANC + "<style>.progress-page{position:fixed;inset:0;background:#fff;z-index:9}</style></head><body><div id=v class=progress-page></div>" + TEXTE + RETIRE],
    "cadre": [TETE + BLANC + "</head><body><iframe src=/lent style='width:95vw;height:80vh;border:0'></iframe>"],
    "cadre-autre": [TETE + BLANC + "</head><body><iframe src=https://pub.inconnu.fr/lent style='width:95vw;height:80vh;border:0'></iframe>"],
    "cadre-vide": [TETE + BLANC + "</head><body><iframe style='width:95vw;height:80vh;border:0'></iframe>" + TEXTE],
    "dit-sombre": [TETE + "<meta name=color-scheme content='light dark'>" + BLANC + "</head><body>" + TEXTE],
    "app": [TETE + BLANC + "</head><body><div id=root></div>", 1, "<script>root.innerHTML=" + repr(TEXTE) + "</script>"],
    "fond-js": [TETE + "</head><body>" + TEXTE + "<script>document.documentElement.style.setProperty('background','#fff','important');document.body.style.setProperty('background','#fff','important')</script>"],
    "image-fond": [TETE + "<style>body{background:url(/blanc.svg)}</style></head><body>" + TEXTE],
    "liste": [TETE + BLANC + "</head><body><select><option>Choix un<option>Choix deux<option>Choix trois</select>" + TEXTE],
    "reecrit": [TETE + BLANC + "</head><body>" + TEXTE + "<script>setTimeout(()=>{document.open();document.write(" + repr("<html><body style=background:#fff>" + TEXTE) + ");document.close()},700)</script>"],
}


class Pages(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        nom = self.path.strip("/").split("?")[0]
        genre, corps = "text/html; charset=utf-8", CAS.get(nom)
        if nom == "lent.css":
            genre, corps = "text/css", [1.0, "body{background:#fff;color:#111}"]
        elif nom == "blanc.svg":
            genre, corps = "image/svg+xml", ["<svg xmlns='http://www.w3.org/2000/svg' width='50' height='50'><rect width='50' height='50' fill='#fff'/></svg>"]
        self.send_response(200 if corps else 404)
        self.send_header("Content-Type", genre)
        self.end_headers()
        for x in corps or ["rien"]:
            if isinstance(x, str):
                self.wfile.write(x.encode())
                self.wfile.flush()
            else:
                time.sleep(x)

    def log_message(self, *x):
        pass


def servir(dossier):
    """En https : Helium refuse http sur un vrai nom de domaine. Rend le port."""
    subprocess.run(["openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-keyout", dossier + "/cle", "-out", dossier + "/cert", "-days", "2", "-subj", "/CN=essai"],
                   check=True, capture_output=True)
    s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Pages)
    c = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    c.load_cert_chain(os.path.join(dossier, "cert"), os.path.join(dossier, "cle"))
    s.socket = c.wrap_socket(s.socket, server_side=True)
    s.daemon_threads = True
    threading.Thread(target=s.serve_forever, daemon=True).start()
    return s.server_port
