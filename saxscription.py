#!/usr/bin/env python3
"""
Saxscription – werkende tool voor altsax
YouTube-link of lokaal audiobestand → MIDI + eenvoudige partituur-info

Gebruik:
  python3 saxscription.py "https://www.youtube.com/watch?v=XXXX"
  python3 saxscription.py opname.mp3
  python3 saxscription.py "https://youtu.be/XXXX" --transpose-written

Vereisten: yt-dlp, librosa, pretty_midi, music21, ffmpeg
"""

import argparse
import os
import sys
import tempfile
from pathlib import Path

import numpy as np

def download_youtube(url: str, out_dir: str) -> str:
    """Download audio from YouTube with yt-dlp. Returns path to wav/mp3."""
    import yt_dlp

    outtmpl = os.path.join(out_dir, "audio.%(ext)s")
    ydl_opts = {
        "format": "bestaudio/best",
        "outtmpl": outtmpl,
        "quiet": True,
        "no_warnings": True,
        "postprocessors": [{
            "key": "FFmpegExtractAudio",
            "preferredcodec": "wav",
            "preferredquality": "192",
        }],
    }
    print("  → YouTube audio downloaden…")
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=True)
        title = info.get("title", "youtube") if info else "youtube"
    # Find the wav
    wav = os.path.join(out_dir, "audio.wav")
    if not os.path.exists(wav):
        # fallback any audio file
        for f in Path(out_dir).glob("audio.*"):
            return str(f), title
    return wav, title


def detect_notes(audio_path: str, hop_length: int = 512):
    """
    Monophonic pitch tracking with librosa.pyin.
    Returns list of (start_sec, duration_sec, midi_note).
    Focused on alto sax concert range ~ Db3–Ab5 (MIDI 49–80).
    """
    import librosa

    print("  → Audio laden en pitch detecteren…")
    y, sr = librosa.load(audio_path, sr=22050, mono=True)

    # Limit length for speed (first 90 seconds)
    max_samples = sr * 90
    if len(y) > max_samples:
        y = y[:max_samples]
        print("  → Alleen eerste 90 seconden gebruikt")

    fmin = librosa.note_to_hz("C3")   # ~130 Hz
    fmax = librosa.note_to_hz("C6")   # ~1046 Hz

    f0, voiced_flag, voiced_probs = librosa.pyin(
        y,
        fmin=fmin,
        fmax=fmax,
        sr=sr,
        hop_length=hop_length,
        fill_na=np.nan,
    )

    times = librosa.times_like(f0, sr=sr, hop_length=hop_length)
    midis = librosa.hz_to_midi(f0)

    notes = []
    current = None  # {midi, start, end}

    for t, m, voiced in zip(times, midis, voiced_flag):
        if not voiced or np.isnan(m):
            if current and (current["end"] - current["start"]) >= 0.08:
                notes.append(current)
            current = None
            continue

        midi_round = int(round(float(m)))
        # clamp to reasonable sax concert range
        midi_round = max(48, min(84, midi_round))

        if current is None:
            current = {"midi": midi_round, "start": float(t), "end": float(t)}
        elif abs(current["midi"] - midi_round) <= 0.6:
            # same note, extend
            current["end"] = float(t)
            # soft update midi toward median
            current["midi"] = int(round((current["midi"] + midi_round) / 2))
        else:
            if (current["end"] - current["start"]) >= 0.08:
                notes.append(current)
            current = {"midi": midi_round, "start": float(t), "end": float(t)}

    if current and (current["end"] - current["start"]) >= 0.08:
        notes.append(current)

    # Merge adjacent same MIDI
    merged = []
    for n in notes:
        if merged and merged[-1]["midi"] == n["midi"] and n["start"] - merged[-1]["end"] < 0.07:
            merged[-1]["end"] = n["end"]
        else:
            merged.append(n)

    result = []
    for n in merged:
        dur = n["end"] - n["start"]
        if dur >= 0.08:
            result.append({
                "start": n["start"],
                "duration": dur,
                "midi": n["midi"],
            })
    return result


def write_midi(notes, path: str, program: int = 65):
    """Write MIDI file. program 65 = Alto Sax."""
    import pretty_midi

    pm = pretty_midi.PrettyMIDI(initial_tempo=120)
    inst = pretty_midi.Instrument(program=program, name="Alto Sax")
    for n in notes:
        note = pretty_midi.Note(
            velocity=90,
            pitch=int(n["midi"]),
            start=float(n["start"]),
            end=float(n["start"] + n["duration"]),
        )
        inst.notes.append(note)
    pm.instruments.append(inst)
    pm.write(path)
    print(f"  → MIDI opgeslagen: {path}")


def write_musicxml(notes, path: str, written: bool = False):
    """
    Simple MusicXML via music21.
    If written=True, transpose +9 semitones for alto sax written pitch.
    """
    from music21 import stream, note, tempo, meter, clef, metadata

    s = stream.Stream()
    s.metadata = metadata.Metadata()
    s.metadata.title = "Saxscription – Altsax"
    s.append(tempo.MetronomeMark(number=120))
    s.append(meter.TimeSignature("4/4"))
    s.append(clef.TrebleClef())

    # Sort and place notes (simplified: sequential with gaps as rests roughly)
    if not notes:
        s.write("musicxml", fp=path)
        return

    # Sequential notes (reliable for MusicXML)
    for n in notes:
        pitch_midi = n["midi"] + (9 if written else 0)
        nt = note.Note()
        nt.pitch.midi = int(pitch_midi)
        qlen = max(0.25, min(2.0, round(n["duration"] * 2 * 4) / 4))
        nt.quarterLength = qlen
        s.append(nt)

    try:
        s.write("musicxml", fp=path)
        print(f"  → MusicXML opgeslagen: {path}")
    except Exception as e:
        print(f"  → MusicXML mislukt ({e}), MIDI is wel beschikbaar")


def print_summary(notes):
    names = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
    def mname(m):
        return names[m % 12] + str(m // 12 - 1)

    print(f"\n  Gevonden: {len(notes)} noten")
    if not notes:
        print("  Geen noten gedetecteerd. Probeer een duidelijkere solo-opname.")
        return
    dur = notes[-1]["start"] + notes[-1]["duration"]
    print(f"  Duur: {dur:.1f}s")
    print("  Eerste noten (concert pitch):")
    for n in notes[:12]:
        print(f"    {mname(n['midi']):4s}  start={n['start']:.2f}s  dur={n['duration']:.2f}s")
    if len(notes) > 12:
        print(f"    … en {len(notes)-12} meer")


def main():
    parser = argparse.ArgumentParser(
        description="Saxscription: YouTube of audio → MIDI/MusicXML voor altsax"
    )
    parser.add_argument("input", help="YouTube-URL of pad naar audiobestand")
    parser.add_argument("-o", "--output", default="altsax_out", help="Output-prefix (zonder extensie)")
    parser.add_argument("--written", action="store_true",
                        help="Transponeer naar geschreven altsax-notatie (+9 half tonen) in MusicXML")
    parser.add_argument("--no-xml", action="store_true", help="Geen MusicXML, alleen MIDI")
    args = parser.parse_args()

    src = args.input.strip()
    out_prefix = args.output

    print("\n🎷 Saxscription – altsax transcriptie")
    print("=" * 42)

    with tempfile.TemporaryDirectory() as tmp:
        if src.startswith("http://") or src.startswith("https://"):
            try:
                audio_path, title = download_youtube(src, tmp)
                print(f"  Titel: {title}")
                safe = "".join(c if c.isalnum() or c in "-_" else "_" for c in title)[:40]
                out_prefix = out_prefix if args.output != "altsax_out" else safe or "altsax_out"
            except Exception as e:
                print(f"\n❌ YouTube download mislukt: {e}")
                print("   Tip: controleer de link of download het nummer zelf en geef het bestandspad.")
                sys.exit(1)
        else:
            if not os.path.isfile(src):
                print(f"❌ Bestand niet gevonden: {src}")
                sys.exit(1)
            audio_path = src
            print(f"  Bestand: {src}")

        try:
            notes = detect_notes(audio_path)
        except Exception as e:
            print(f"\n❌ Pitch-detectie mislukt: {e}")
            sys.exit(1)

        print_summary(notes)

        if not notes:
            sys.exit(1)

        midi_path = out_prefix + ".mid"
        write_midi(notes, midi_path)

        if not args.no_xml:
            try:
                xml_path = out_prefix + ".musicxml"
                write_musicxml(notes, xml_path, written=args.written)
            except Exception as e:
                print(f"  (MusicXML overgeslagen: {e})")

    print("\n✅ Klaar.")
    print("   Open het .mid of .musicxml bestand in MuseScore (gratis):")
    print("   https://musescore.org")
    print("   Daar kun je de partituur zien, bewerken en als PDF exporteren.")
    if not args.written:
        print("\n   Tip: voor geschreven altsax-partituur (Es) voeg toe:  --written")
    print()


if __name__ == "__main__":
    main()
