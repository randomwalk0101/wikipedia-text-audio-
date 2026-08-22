# Wikipedia Text Audio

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

---

# Wikipedia Text Audio 简体中文说明

这个项目可以从英文或中文维基百科文章中提取干净正文，并生成文档文件和只朗读正文内容的 MP3 音频。

默认流程会把一个或多个维基百科链接转换成：

- 干净正文：`TXT`
- Word 文档：`DOC`、`DOCX`
- 可打印文档：`PDF`
- 旁白音频：`MP3`

文本文件会保留文章标题和原始 URL 作为前两行信息，但生成 MP3 时会自动跳过这两行。音频会直接从正文第一句话开始朗读。

默认语音：

- 英文维基百科 `en.wikipedia.org`：`en-US-JennyNeural`
- 中文维基百科 `zh.wikipedia.org`：`zh-CN-XiaoxiaoNeural`

## 功能特点

- 自动清理表格、信息框、图片、图库、导航框、引用编号、编辑按钮和常见维基页面杂项。
- 自动在 `See also`、`References`、`Further reading`、`External links`、`参考文献`、`外部链接` 等章节前停止。
- 支持一次输入多个维基百科链接。
- 根据维基百科域名自动选择英文或中文 TTS 语音。
- 长文章会自动切分成多个语音片段，再合并成一个 MP3。
- 音频片段会缓存在 `work/` 目录中，中途失败后可以继续运行，不必从头生成。
- 项目内包含 Codex skill 封装：`codex-skill/wikipedia-text-audio/`。

## 环境要求

- 推荐 macOS，因为项目使用 macOS 自带的 `textutil` 来转换 `DOC` 和 `DOCX`。
- Python 3.11 或更新版本。
- `ffmpeg`。
- `requirements.txt` 中列出的 Python 依赖。

## 安装步骤

克隆项目：

```bash
git clone https://github.com/randomwalk0101/wikipedia-text-audio.git
```

进入项目目录：

```bash
cd wikipedia-text-audio
```

创建 Python 虚拟环境：

```bash
python3 -m venv .venv
```

激活虚拟环境：

```bash
source .venv/bin/activate
```

安装 Python 依赖：

```bash
python3 -m pip install -r requirements.txt
```

通过 Homebrew 安装 `ffmpeg`：

```bash
brew install ffmpeg
```

检查必要命令是否可用：

```bash
python3 --version
which textutil
which ffmpeg
```

## 基本用法

启动程序：

```bash
python3 scripts/wikipedia_text_audio.py
```

根据提示粘贴一个维基百科链接：

```text
Wikipedia URL: https://en.wikipedia.org/wiki/Queensland
Wikipedia URL:
```

中文维基百科示例：

```text
Wikipedia URL: https://zh.wikipedia.org/wiki/昆士兰州
Wikipedia URL:
```

如果要批量处理多篇文章，每行粘贴一个链接，最后输入空行结束：

```text
Wikipedia URL: https://en.wikipedia.org/wiki/China
Wikipedia URL: https://zh.wikipedia.org/wiki/中国
Wikipedia URL:
```

也可以直接在命令中传入链接：

```bash
python3 scripts/wikipedia_text_audio.py \
  https://en.wikipedia.org/wiki/China \
  https://en.wikipedia.org/wiki/United_States \
  https://en.wikipedia.org/wiki/Australia
```

只生成文档，不生成音频：

```bash
python3 scripts/wikipedia_text_audio.py --skip-audio
```

然后按提示粘贴链接。

从 `outputs/` 中已有的清理后 TXT 文件生成音频：

```bash
python3 scripts/wikipedia_text_audio.py --only-audio
```

然后按提示粘贴同一个维基百科链接。

指定其他 Microsoft Edge 神经网络语音：

```bash
python3 scripts/wikipedia_text_audio.py --voice en-US-AriaNeural https://en.wikipedia.org/wiki/New_Zealand
```

指定中文语音：

```bash
python3 scripts/wikipedia_text_audio.py --voice zh-CN-XiaoxiaoNeural https://zh.wikipedia.org/wiki/中国
```

把输出写入自定义目录：

```bash
python3 scripts/wikipedia_text_audio.py \
  --out-dir ./my-outputs \
  https://en.wikipedia.org/wiki/Queensland
```

如果长文章生成音频时失败，可以调小 TTS 分块大小：

```bash
python3 scripts/wikipedia_text_audio.py \
  --max-chars 3000 \
  https://en.wikipedia.org/wiki/United_Kingdom
```

## 输出文件

默认输出到 `outputs/`：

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

英文示例：

```text
outputs/Queensland_Wikipedia_English_text.txt
outputs/Queensland_Wikipedia_English_text.doc
outputs/Queensland_Wikipedia_English_text.docx
outputs/Queensland_Wikipedia_English_text.pdf
outputs/Queensland_Wikipedia_English_text_body_only_en-US-JennyNeural.mp3
```

中文示例：

```text
outputs/昆士兰州_Wikipedia_Chinese_text.txt
outputs/昆士兰州_Wikipedia_Chinese_text.doc
outputs/昆士兰州_Wikipedia_Chinese_text.docx
outputs/昆士兰州_Wikipedia_Chinese_text.pdf
outputs/昆士兰州_Wikipedia_Chinese_text_body_only_zh-CN-XiaoxiaoNeural.mp3
```

临时文件目录：

```text
work/wiki-text-audio/
```

## 验证结果

查看生成文件：

```bash
ls -lh outputs/
```

检查音频信息和时长：

```bash
ffprobe -v error \
  -show_entries format=duration,size:stream=codec_name,sample_rate,channels \
  -of default=nw=1 \
  outputs/*_Wikipedia_*_text_body_only_*.mp3
```

检查正文中是否残留常见维基百科杂项：

```bash
rg -n '\[[0-9]+\]|References|External links|See also|参考文献|外部链接|thumb|File:|\.jpg|\.png| [,.]' outputs/*_Wikipedia_*_text.txt || true
```

## 安装 Codex Skill

本仓库包含一个 Codex skill 封装，可以复制到本机 Codex skills 目录：

```bash
mkdir -p ~/.codex/skills
```

```bash
cp -R codex-skill/wikipedia-text-audio ~/.codex/skills/
```

之后可以在 Codex 中这样调用：

```text
Use $wikipedia-text-audio to generate clean TXT, DOC, DOCX, PDF, and body-only MP3 audio from this Wikipedia link: https://en.wikipedia.org/wiki/Queensland
```

中文示例：

```text
Use $wikipedia-text-audio to generate clean TXT, DOC, DOCX, PDF, and body-only Chinese MP3 audio from this Wikipedia link: https://zh.wikipedia.org/wiki/昆士兰州
```

## 注意事项

- MP3 生成依赖 `edge-tts` 调用 Microsoft Edge 在线 TTS 服务，因此生成音频需要网络连接。
- 国家、州、省等长文章可能需要几分钟才能完成语音合成。
- 如果运行中断，重新执行同一个命令即可，已经生成的音频片段会被复用。
- 非 macOS 系统理论上也可以生成 `TXT`、`PDF` 和 `MP3`，但 `DOC`、`DOCX` 转换需要自行替换 macOS 的 `textutil`。

## License

MIT

## Disclaimer

This project is not affiliated with or endorsed by the Wikimedia Foundation.

Wikipedia content is licensed under CC BY-SA 4.0. Users are responsible for complying with the applicable licensing requirements when redistributing generated text or audio.
