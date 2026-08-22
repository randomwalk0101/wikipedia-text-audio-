# Wikipedia Text Audio

[English](README.md) | [简体中文](README.zh-CN.md)

Extract clean English or Chinese Wikipedia article text and generate document files plus body-only narration audio.

The default workflow turns one or more Wikipedia article links into:

- Clean body text: `TXT`
- Word files: `DOC`, `DOCX`
- Printable document: `PDF`
- Narration audio: `MP3`

The text output keeps the article title and URL as the first two metadata lines, but the MP3 skips those lines. Audio starts directly from the first sentence of the article body.

Default voices:

- English Wikipedia (`en.wikipedia.org`): `en-US-JennyNeural`
- Chinese Wikipedia (`zh.wikipedia.org`): `zh-CN-XiaoxiaoNeural`

## Features

- Removes tables, infoboxes, images, galleries, navboxes, reference lists, citation markers, edit controls, and common Wikipedia page furniture.
- Stops before `See also`, `References`, `Further reading`, and `External links`.
- Supports multiple Wikipedia links in one command.
- Automatically chooses an English or Chinese TTS voice from the Wikipedia domain.
- Splits long articles into TTS chunks and concatenates them into one MP3.
- Caches audio chunks under `work/` so interrupted long runs can resume.
- Includes a Codex skill wrapper in `codex-skill/wikipedia-text-audio/`.

## Requirements

- macOS, because `textutil` is used for `DOC` and `DOCX` conversion.
- Python 3.11 or newer.
- `ffmpeg`.
- Python packages listed in `requirements.txt`.

## Install

Clone the project:

```bash
git clone https://github.com/randomwalk0101/wikipedia-text-audio.git
```

Enter the project folder:

```bash
cd wikipedia-text-audio
```

Create a virtual environment:

```bash
python3 -m venv .venv
```

Activate the virtual environment:

```bash
source .venv/bin/activate
```

Install Python dependencies:

```bash
python3 -m pip install -r requirements.txt
```

Install `ffmpeg` with Homebrew:

```bash
brew install ffmpeg
```

Check that required commands are available:

```bash
python3 --version
which textutil
which ffmpeg
```

## Basic Usage

Start the program:

```bash
python3 scripts/wikipedia_text_audio.py
```

When prompted, paste a Wikipedia link:

```text
Wikipedia URL: https://en.wikipedia.org/wiki/Queensland
Wikipedia URL:
```

For a Chinese Wikipedia article, paste a Chinese link:

```text
Wikipedia URL: https://zh.wikipedia.org/wiki/昆士兰州
Wikipedia URL:
```

For multiple articles, paste one link per line, then press Enter on an empty line:

```text
Wikipedia URL: https://en.wikipedia.org/wiki/China
Wikipedia URL: https://zh.wikipedia.org/wiki/中国
Wikipedia URL:
```

You can still pass links directly in the command if you prefer:

```bash
python3 scripts/wikipedia_text_audio.py \
  https://en.wikipedia.org/wiki/China \
  https://en.wikipedia.org/wiki/United_States \
  https://en.wikipedia.org/wiki/Australia
```

Generate documents only, without audio:

```bash
python3 scripts/wikipedia_text_audio.py --skip-audio
```

Then paste the link when prompted.

Generate audio only from an existing cleaned TXT file in `outputs/`:

```bash
python3 scripts/wikipedia_text_audio.py --only-audio
```

Then paste the same Wikipedia link when prompted.

Use another Microsoft Edge neural voice:

```bash
python3 scripts/wikipedia_text_audio.py --voice en-US-AriaNeural https://en.wikipedia.org/wiki/New_Zealand
```

Force a specific Chinese voice:

```bash
python3 scripts/wikipedia_text_audio.py --voice zh-CN-XiaoxiaoNeural https://zh.wikipedia.org/wiki/中国
```

Write outputs to a custom folder:

```bash
python3 scripts/wikipedia_text_audio.py \
  --out-dir ./my-outputs \
  https://en.wikipedia.org/wiki/Queensland
```

Use a smaller TTS chunk size if a long article fails during audio generation:

```bash
python3 scripts/wikipedia_text_audio.py \
  --max-chars 3000 \
  https://en.wikipedia.org/wiki/United_Kingdom
```

## Output Files

Files are written to `outputs/` by default:

```text
outputs/<Slug>_Wikipedia_English_text.txt
outputs/<Slug>_Wikipedia_English_text.doc
outputs/<Slug>_Wikipedia_English_text.docx
outputs/<Slug>_Wikipedia_English_text.pdf
outputs/<Slug>_Wikipedia_English_text_body_only_<Voice>.mp3
outputs/<Slug>_Wikipedia_Chinese_text.txt
outputs/<Slug>_Wikipedia_Chinese_text.doc
outputs/<Slug>_Wikipedia_Chinese_text.docx
outputs/<Slug>_Wikipedia_Chinese_text.pdf
outputs/<Slug>_Wikipedia_Chinese_text_body_only_<Voice>.mp3
```

Example:

```text
outputs/Queensland_Wikipedia_English_text.txt
outputs/Queensland_Wikipedia_English_text.doc
outputs/Queensland_Wikipedia_English_text.docx
outputs/Queensland_Wikipedia_English_text.pdf
outputs/Queensland_Wikipedia_English_text_body_only_en-US-JennyNeural.mp3
```

Chinese example:

```text
outputs/昆士兰州_Wikipedia_Chinese_text.txt
outputs/昆士兰州_Wikipedia_Chinese_text.doc
outputs/昆士兰州_Wikipedia_Chinese_text.docx
outputs/昆士兰州_Wikipedia_Chinese_text.pdf
outputs/昆士兰州_Wikipedia_Chinese_text_body_only_zh-CN-XiaoxiaoNeural.mp3
```

Temporary files are written to:

```text
work/wiki-text-audio/
```

## Verify Results

List generated files:

```bash
ls -lh outputs/
```

Check audio metadata and duration:

```bash
ffprobe -v error \
  -show_entries format=duration,size:stream=codec_name,sample_rate,channels \
  -of default=nw=1 \
  outputs/*_Wikipedia_*_text_body_only_*.mp3
```

Check for common unwanted Wikipedia residue:

```bash
rg -n '\[[0-9]+\]|References|External links|See also|参考文献|外部链接|thumb|File:|\.jpg|\.png| [,.]' outputs/*_Wikipedia_*_text.txt || true
```

## Install The Codex Skill

This repo includes a Codex skill wrapper. Copy it into your Codex skills folder:

```bash
mkdir -p ~/.codex/skills
```

```bash
cp -R codex-skill/wikipedia-text-audio ~/.codex/skills/
```

Then invoke it in Codex with:

```text
Use $wikipedia-text-audio to generate clean TXT, DOC, DOCX, PDF, and body-only MP3 audio from this Wikipedia link: https://en.wikipedia.org/wiki/Queensland
```

Chinese Codex example:

```text
Use $wikipedia-text-audio to generate clean TXT, DOC, DOCX, PDF, and body-only Chinese MP3 audio from this Wikipedia link: https://zh.wikipedia.org/wiki/昆士兰州
```

## Notes

- The MP3 uses Microsoft Edge's online TTS service through `edge-tts`, so audio generation requires network access.
- Long country/state articles can take several minutes to synthesize.
- If a run is interrupted, rerun the same command. Existing audio chunks are reused.
- For non-macOS systems, `TXT`, `PDF`, and `MP3` can work if dependencies are installed, but `DOC` and `DOCX` conversion need a replacement for macOS `textutil`.

## License

MIT

## Disclaimer

This project is not affiliated with or endorsed by the Wikimedia Foundation.

Wikipedia content is licensed under CC BY-SA 4.0. Users are responsible for complying with the applicable licensing requirements when redistributing generated text or audio.
