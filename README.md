# Saxscription – werkende tool (altsax)

Dit is **geen** web-app zoals Songscription, maar een tool die **wel echt iets doet**:

- YouTube-link → audio downloaden  
- Of lokaal audiobestand  
- Pitch-detectie (monofoon, altsax-bereik)  
- Output: **MIDI** + **MusicXML**  
- Open in **MuseScore** → echte partituur + PDF  

## Vereisten

- Python 3.9+
- ffmpeg (meestal al geïnstalleerd op Linux/Mac)
- Packages:

```bash
pip install yt-dlp librosa pretty_midi music21 soundfile numpy
```

## Gebruik

```bash
# YouTube
python3 saxscription.py "https://www.youtube.com/watch?v=XXXX"

# Lokaal bestand
python3 saxscription.py mijn_opname.mp3

# Met geschreven altsax-notatie (Es, +9 half tonen)
python3 saxscription.py "https://youtu.be/XXXX" --written

# Alleen MIDI, geen MusicXML
python3 saxscription.py opname.wav --no-xml
```

## Resultaat

- `*.mid` → open in MuseScore, GarageBand, Logic, …  
- `*.musicxml` → open in MuseScore → partituur bewerken → PDF exporteren  

## Beperkingen (eerlijk)

| Wat | Status |
|-----|--------|
| Solo altsax / monofoon | Redelijk |
| Duidelijke opname | Beter resultaat |
| Mix / band / veel reverb | Vaak rommelig |
| Snelle runs / ornamenten | Kan missen of versimpelen |
| Zelfde kwaliteit als Songscription AI | Nee |

Dit gebruikt klassieke pitch-tracking (librosa pyin), geen zwaar getraind AI-model.  
Voor Songscription-niveau heb je cloud-AI + veel trainingsdata nodig.

## Workflow naar partituur

1. Run het script  
2. Open het `.mid` of `.musicxml` in [MuseScore](https://musescore.org) (gratis)  
3. Controleer / corrigeer noten  
4. Exporteer als PDF  

Als je altsax-partituur wilt lezen zoals je speelt: gebruik `--written`.
