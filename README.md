# Saxscription – Altsax → partituur

Eenvoudige website voor altsax: **upload of neem audio op** → noten detecteren → partituur + MIDI.

Live gebruiken via **GitHub Pages** (gratis).

---

## Snel online zetten (GitHub Pages)

1. Maak een nieuwe repository op GitHub (bijv. `saxscription`).
2. Upload **alle bestanden** uit deze map (`index.html`, `README.md`, map `cli/`).
3. Ga in de repo naar **Settings → Pages**.
4. Bij **Source** kies: **Deploy from a branch**.
5. Branch: `main` (of `master`), map: `/ (root)`.
6. Klik **Save**.
7. Wacht 1–2 minuten. Je site staat op:

   `https://JOUW-GEBRUIKERSNAAM.github.io/saxscription/`

(Vervang `JOUW-GEBRUIKERSNAAM` en `saxscription` door jouw namen.)

---

## Wat de website doet

| Functie | Werkt? |
|--------|--------|
| Audio uploaden (MP3, WAV, …) | Ja |
| Microfoon opnemen | Ja |
| Demo-melodie | Ja |
| Partituur (notenbalk) | Ja |
| Origineel beluisteren | Ja |
| MIDI downloaden | Ja |
| YouTube-link automatisch | **Nee** (browser kan dat niet) |
| Foto van bladmuziek | **Nee** |

**Tip:** wil je een YouTube-nummer? Download de audio eerst (bijv. met een YouTube-downloader) en upload het bestand op de site.

---

## Extra: YouTube via de computer (CLI)

In de map `cli/` staat een Python-tool die wél een YouTube-link kan verwerken.

Zie `cli/README-CLI.md` voor installatie en gebruik  
(of open de repo in **GitHub Codespaces** en run daar de CLI).

---

## Lokaal testen

Open gewoon `index.html` in Chrome of Firefox  
(of gebruik een lokale server: `python -m http.server 8000`).

---

## Beperkingen (eerlijk)

- Werkt het best met **solo, heldere** altsax-opnames.
- Geen zware AI zoals Songscription – eenvoudige pitch-detectie in de browser.
- Geen echte YouTube-extractie op de website (technische beperking van browsers).

Gemaakt als praktische tool voor altsax-spelers.
