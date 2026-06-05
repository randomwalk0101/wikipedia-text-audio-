# Wikipedia Text Audio

Extract clean English Wikipedia article body text and generate reusable document and narration outputs.

This project was built for a repeatable workflow:

- Fetch one or more English Wikipedia article links.
- Remove tables, images, galleries, infoboxes, navboxes, reference lists, citation markers, edit controls, and common non-body page furniture.
- Stop before `See also`, `References`, `Further reading`, and `External links`.
- Save cleaned text as `TXT`, `DOC`, `DOCX`, and `PDF`.
- Generate body-only MP3 narration with Microsoft Edge neural voices, defaulting to `en-US-JennyNeural`.

The text file keeps title and URL metadata in the first two lines, but the audio skips those lines and starts from the first article body sentence.

## Requirements

- Python 3.11+
- macOS `textutil` for DOC/DOCX conversion
- `ffmpeg`
- Python packages in `requirements.txt`

Install Python dependencies:

```bash
python3 -m pip install -r requirements.txt
```

Install `ffmpeg` on macOS with Homebrew:

```bash
brew install ffmpeg
```

## Usage

Generate documents and audio:

```bash
python3 scripts/wikipedia_text_audio.py https://en.wikipedia.org/wiki/Queensland
```

Generate several articles:

```bash
python3 scripts/wikipedia_text_audio.py \
  https://en.wikipedia.org/wiki/China \
  https://en.wikipedia.org/wiki/Canada
```

Generate documents only:

```bash
python3 scripts/wikipedia_text_audio.py --skip-audio https://en.wikipedia.org/wiki/Australia
```

Generate audio only from an existing cleaned TXT in `outputs/`:

```bash
python3 scripts/wikipedia_text_audio.py --only-audio https://en.wikipedia.org/wiki/Australia
```

Use another voice:

```bash
python3 scripts/wikipedia_text_audio.py --voice en-US-AriaNeural https://en.wikipedia.org/wiki/New_Zealand
```

## Outputs

Files are written to `outputs/` by default:

- `<Slug>_Wikipedia_English_text.txt`
- `<Slug>_Wikipedia_English_text.doc`
- `<Slug>_Wikipedia_English_text.docx`
- `<Slug>_Wikipedia_English_text.pdf`
- `<Slug>_Wikipedia_English_text_body_only_<Voice>.mp3`

Temporary raw HTML, cleaned HTML, and audio chunks are written under `work/wiki-text-audio/`.

## Codex Skill

The `codex-skill/wikipedia-text-audio/` directory contains a Codex skill wrapper for this workflow. Copy it into `~/.codex/skills/` to make it available as `$wikipedia-text-audio`.
