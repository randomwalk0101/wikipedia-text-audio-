---
name: wikipedia-text-audio
description: Extract clean English or Chinese Wikipedia article body text and generate reusable outputs. Use when the user provides one or more Wikipedia article links and wants article content saved as TXT, DOC, DOCX, PDF, and/or converted to narration audio, especially with Microsoft Edge neural voices such as en-US-JennyNeural for English or zh-CN-XiaoxiaoNeural for Chinese and audio that starts from the article body rather than the title or URL.
---

# Wikipedia Text Audio

## Workflow

Use the bundled script for repeatable Wikipedia article extraction and audio generation:

```bash
python3 ~/.codex/skills/wikipedia-text-audio/scripts/wikipedia_text_audio.py
```

If no URLs are passed on the command line, the script prompts for Wikipedia links interactively. Paste one link per line, then submit an empty line to start processing. URLs can still be passed as positional arguments for automation.

By default the script:

- Fetches each English or Chinese Wikipedia article URL.
- Removes tables, images, galleries, infoboxes, navboxes, reference lists, citation markers, edit controls, and common non-body page furniture.
- Stops before English reference sections such as `See also`, `References`, `Further reading`, and `External links`, and Chinese equivalents such as `参见`, `参考文献`, and `外部链接`.
- Writes cleaned article text to `outputs/<Slug>_Wikipedia_English_text.txt` for English or `outputs/<Slug>_Wikipedia_Chinese_text.txt` for Chinese.
- Converts the cleaned HTML to `.docx` and `.doc` with `textutil`.
- Generates a PDF from the cleaned text.
- Generates body-only MP3 audio with automatic voice selection:
  - `en.wikipedia.org`: `en-US-JennyNeural`
  - `zh.wikipedia.org`: `zh-CN-XiaoxiaoNeural`

The TXT intentionally keeps the first two lines as metadata:

```text
Article Title
https://en.wikipedia.org/wiki/Article

Article body begins here...
```

The audio intentionally skips those first two metadata lines, so narration starts from the first body sentence.

## Useful Options

- `--skip-audio`: generate only TXT, DOC, DOCX, and PDF.
- `--only-audio`: use existing cleaned TXT files in `outputs/` and generate MP3 only.
- `--voice <voice>`: override automatic voice selection. Use `auto` for the default English/Chinese behavior.
- `--out-dir <path>`: write deliverables somewhere other than `./outputs`.
- `--work-dir <path>`: put temporary raw HTML, cleaned HTML, and audio chunks somewhere other than `./work/wiki-text-audio`.
- `--max-chars <n>`: adjust the TTS chunk size; keep around `4200` unless a service limit requires smaller chunks.

## Verification

After running, verify outputs with:

```bash
ls -lh outputs/*_Wikipedia_*_text.{txt,doc,docx,pdf} outputs/*_Wikipedia_*_text_body_only_*.mp3
ffprobe -v error -show_entries format=duration,size:stream=codec_name,sample_rate,channels -of default=nw=1 outputs/*_Wikipedia_*_text_body_only_*.mp3
```

For text cleanup QA, check that the TXT files do not contain citation markers or reference-section text:

```bash
rg -n '\[[0-9]+\]|References|External links|See also|参考文献|外部链接|thumb|File:|\.jpg|\.png| [,.]' outputs/*_Wikipedia_*_text.txt || true
```

If a page has an unusual Wikipedia structure, inspect the raw HTML saved under the work directory and adjust extraction selectors before generating audio.
