"""Vérifie si un logement se libère dans les résidences ARPEJ ci-dessous
et envoie une notification sur le téléphone via ntfy.sh."""
import os
import sys
import urllib.request

# ── Résidences à surveiller : ajoutez une ligne par résidence ──────────────
RESIDENCES = {
    "Paris 18 – Poissonnier": "https://www.arpej.fr/fr/residence/residence-etudiante-paris-poissonnier/",
    "Vincennes – Aubert": "https://www.arpej.fr/fr/residence/aubert-residence-etudiante-vincennes/",
    "Vincennes – Philippe Auguste": "https://www.arpej.fr/fr/residence/philippe-auguste-residence-jeunes-actifs-vincennes/",
    "Paris 19 – Éole": "https://www.arpej.fr/fr/residence/etudiante-eole-paris/",
    "Kremlin-Bicêtre – Porte d'Italie": "https://www.arpej.fr/fr/residence/porte-ditalie-residence-etudiante-le-kremlin-bicetre/",
}
# ───────────────────────────────────────────────────────────────────────────

TEXTE_COMPLET = "Aucun logement disponible"
TOPIC = os.environ.get("NTFY_TOPIC", "")  # nom secret de votre canal ntfy


def notifier(nom: str, url: str) -> None:
    req = urllib.request.Request(
        f"https://ntfy.sh/{TOPIC}",
        data=f"Un logement semble disponible à {nom}. Réserve vite !".encode("utf-8"),
        headers={
            "Title": "Logement ARPEJ disponible !",
            "Priority": "urgent",
            "Tags": "house",
            "Click": url,
        },
    )
    urllib.request.urlopen(req, timeout=20)


def main() -> None:
    if not TOPIC:
        sys.exit("Secret NTFY_TOPIC manquant")
    for nom, url in RESIDENCES.items():
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        try:
            html = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "ignore")
        except Exception as e:  # site en panne : pas d'alerte
            print(f"[{nom}] page inaccessible : {e}")
            continue
        if TEXTE_COMPLET in html:
            print(f"[{nom}] toujours complet.")
        else:
            print(f"[{nom}] CHANGEMENT détecté : alerte envoyée !")
            notifier(nom, url)


if __name__ == "__main__":
    main()
