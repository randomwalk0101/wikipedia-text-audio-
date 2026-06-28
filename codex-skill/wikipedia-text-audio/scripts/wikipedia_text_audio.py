import argparse
import html
import re
import shutil
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path
from urllib.parse import quote, unquote, urlparse, urlunparse

from bs4 import BeautifulSoup, Tag


SCRIPT_DIR = Path(__file__).resolve().parent
ROOT = Path.cwd()
OUT = ROOT / "outputs"
WORK = ROOT / "work" / "wiki-text-audio"
DEFAULT_VOICE = "auto"
ENGLISH_VOICE = "en-US-JennyNeural"
CHINESE_VOICE = "zh-CN-XiaoxiaoNeural"
DEFAULT_MAX_CHARS = 4200
STOP_IDS = {"See_also", "References", "Further_reading", "External_links"}
STOP_HEADINGS = {
    "See also",
    "References",
    "Further reading",
    "External links",
    "参见",
    "參見",
    "注释",
    "註釋",
    "参考文献",
    "參考文獻",
    "参考资料",
    "參考資料",
    "外部链接",
    "外部連結",
}


def slug_from_url(url: str) -> str:
    name = Path(urlparse(url).path).name or "Wikipedia_Article"
    name = unquote(name)
    name = re.sub(r"[^\w \-\u4e00-\u9fff]+", "", name, flags=re.UNICODE)
    name = re.sub(r"\s+", "_", name).strip("_")
    return name or "Wikipedia_Article"


def title_from_slug(slug: str) -> str:
    return slug.replace("_", " ")


def language_from_url(url: str) -> str:
    host = urlparse(url).netloc.lower()
    if host.startswith("zh."):
        return "zh"
    return "en"


def voice_for_url(url: str, requested_voice: str) -> str:
    if requested_voice != "auto":
        return requested_voice
    return CHINESE_VOICE if language_from_url(url) == "zh" else ENGLISH_VOICE


def article_stem(slug: str, language: str) -> str:
    label = "Chinese" if language == "zh" else "English"
    return f"{slug}_Wikipedia_{label}_text"


def clean_text(value: str) -> str:
    value = value.replace("\xa0", " ")
    value = re.sub(r"\[[^\]]*\]", "", value)
    value = re.sub(r"\s+", " ", value).strip()
    value = re.sub(r"\s+([,.;:?!])", r"\1", value)
    value = re.sub(r"([\(\[])\s+", r"\1", value)
    value = re.sub(r"\s+([\)\]])", r"\1", value)
    value = re.sub(r"\s+'s\b", "'s", value)
    value = re.sub(r"(\d)\s+%", r"\1%", value)
    value = re.sub(r"\s+([，。！？；：、）】》])", r"\1", value)
    value = re.sub(r"([（【《，。！？；：、])\s+", r"\1", value)
    value = re.sub(r"(?<=[\u4e00-\u9fff])\s+(?=[\u4e00-\u9fff])", "", value)
    return value


def fetch_html(url: str) -> str:
    parsed = urlparse(url)
    safe_path = quote(unquote(parsed.path), safe="/:%")
    safe_query = quote(unquote(parsed.query), safe="=&?/:%")
    headers = {"User-Agent": "wikipedia-text-audio/1.0 (https://github.com/randomwalk0101/wikipedia-text-audio)"}
    safe_url = urlunparse((parsed.scheme, parsed.netloc, safe_path, parsed.params, safe_query, parsed.fragment))
    req = urllib.request.Request(safe_url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=45) as response:
            return response.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as exc:
        if exc.code != 403:
            raise

    title = Path(parsed.path).name
    api_path = f"/api/rest_v1/page/html/{quote(unquote(title), safe='')}"
    api_url = urlunparse((parsed.scheme, parsed.netloc, api_path, "", "", ""))
    api_req = urllib.request.Request(api_url, headers=headers)
    with urllib.request.urlopen(api_req, timeout=45) as response:
        return response.read().decode("utf-8", errors="replace")

def remove_unwanted(root: Tag) -> None:
    selectors = [
        "table",
        "figure",
        "img",
        "picture",
        "video",
        "audio",
        "map",
        "sup",
        "style",
        "script",
        "noscript",
        ".mw-editsection",
        ".reference",
        ".reflist",
        ".navbox",
        ".metadata",
        ".ambox",
        ".hatnote",
        ".shortdescription",
        ".thumb",
        ".gallery",
        ".mw-empty-elt",
        ".sistersitebox",
        ".portalbox",
        ".printfooter",
        ".catlinks",
        "#toc",
    ]
    for selector in selectors:
        for node in root.select(selector):
            node.decompose()


def should_stop_at_heading(node: Tag, text: str) -> bool:
    heading_id = node.get("id")
    if heading_id in STOP_IDS:
        return True
    normalized = text.strip().replace("[编辑]", "").replace("[編輯]", "").strip()
    return normalized in STOP_HEADINGS


def iter_body_blocks(content: Tag):
    for node in content.descendants:
        if not isinstance(node, Tag):
            continue
        if node.name in {"h2", "h3", "h4"}:
            text = clean_text(node.get_text(" ", strip=True))
            if should_stop_at_heading(node, text):
                break
            if text and text not in {"Contents"}:
                yield ("heading", int(node.name[1]), text)
        elif node.name == "p":
            if node.find_parent(["table", "figure"]):
                continue
            text = clean_text(node.get_text(" ", strip=True))
            if text:
                yield ("paragraph", 0, text)
        elif node.name == "li":
            if node.find_parent(["table", "figure", "nav"]):
                continue
            parent = node.parent
            if parent and parent.name in {"ol", "ul"}:
                text = clean_text(node.get_text(" ", strip=True))
                if text and (len(text.split()) > 3 or len(text) > 12):
                    yield ("list", 0, text)


def build_text_and_html(url: str, out_dir: Path, work_dir: Path) -> tuple[str, str, Path, Path]:
    language = language_from_url(url)
    slug = slug_from_url(url)
    stem = article_stem(slug, language)
    title = title_from_slug(slug)
    raw = fetch_html(url)
    work_dir.mkdir(parents=True, exist_ok=True)
    (work_dir / f"{slug}.raw.html").write_text(raw, encoding="utf-8")

    soup = BeautifulSoup(raw, "html.parser")
    title_node = soup.select_one("#firstHeading")
    if title_node:
        title = clean_text(title_node.get_text(" ", strip=True))
    content = soup.select_one("#mw-content-text .mw-content-ltr") or soup.select_one("#mw-content-text")
    if content is None:
        raise RuntimeError(f"Could not find Wikipedia article body for {url}")

    remove_unwanted(content)
    blocks = list(iter_body_blocks(content))

    txt_lines = [title, url, ""]
    html_parts = [
        "<!doctype html><html><head><meta charset='utf-8'>",
        f"<title>{html.escape(title)} - Wikipedia Article Text</title>",
        "<style>body{font-family:Helvetica,Arial,sans-serif;line-height:1.45;max-width:760px;margin:36px auto;color:#111}"
        "h1{font-size:28px}h2{font-size:22px;margin-top:28px}h3{font-size:18px;margin-top:22px}"
        "p{margin:0 0 11px}.source{color:#555;font-size:12px}</style>",
        "</head><body>",
        f"<h1>{html.escape(title)}</h1>",
        f"<p class='source'>{html.escape(url)}</p>",
    ]

    seen = set()
    for kind, level, text in blocks:
        key = (kind, level, text)
        if key in seen:
            continue
        seen.add(key)
        if kind == "heading":
            txt_lines.extend(["", text, ""])
            tag = "h2" if level == 2 else "h3"
            html_parts.append(f"<{tag}>{html.escape(text)}</{tag}>")
        elif kind == "paragraph":
            txt_lines.append(text)
            html_parts.append(f"<p>{html.escape(text)}</p>")
        elif kind == "list":
            txt_lines.append(f"- {text}")
            html_parts.append(f"<p>{html.escape('- ' + text)}</p>")

    html_parts.append("</body></html>")
    txt_path = out_dir / f"{stem}.txt"
    html_path = work_dir / f"{stem}.html"
    txt_path.write_text("\n".join(txt_lines).strip() + "\n", encoding="utf-8")
    html_path.write_text("\n".join(html_parts), encoding="utf-8")
    return slug, stem, txt_path, html_path


def pdf_python() -> str:
    return sys.executable


def convert_docs(stem: str, html_path: Path, out_dir: Path) -> None:
    subprocess.run(
        ["textutil", "-convert", "docx", "-output", str(out_dir / f"{stem}.docx"), str(html_path)],
        check=True,
    )
    subprocess.run(
        ["textutil", "-convert", "doc", "-output", str(out_dir / f"{stem}.doc"), str(html_path)],
        check=True,
    )
    subprocess.run(
        [
            pdf_python(),
            str(SCRIPT_DIR / "make_article_pdf.py"),
            str(out_dir / f"{stem}.txt"),
            str(out_dir / f"{stem}.pdf"),
        ],
        check=True,
    )


def run(args: list[str]) -> None:
    subprocess.run(args, check=True)


def build_chunks(txt_path: Path, max_chars: int) -> list[str]:
    lines = txt_path.read_text(encoding="utf-8").splitlines()[2:]
    paragraphs = [line.strip() for line in lines if line.strip()]
    chunks = []
    current = []
    length = 0
    for para in paragraphs:
        extra = len(para) + 2
        if current and length + extra > max_chars:
            chunks.append("\n\n".join(current))
            current = [para]
            length = extra
        else:
            current.append(para)
            length += extra
    if current:
        chunks.append("\n\n".join(current))
    return chunks


def synthesize_audio(slug: str, stem: str, txt_path: Path, out_dir: Path, work_dir: Path, voice: str, max_chars: int) -> Path:
    if not shutil.which("edge-tts"):
        raise RuntimeError("edge-tts is required for audio generation.")
    if not shutil.which("ffmpeg"):
        raise RuntimeError("ffmpeg is required to concatenate audio chunks.")
    parts_dir = work_dir / "audio_parts" / slug
    parts_dir.mkdir(parents=True, exist_ok=True)
    chunks = build_chunks(txt_path, max_chars)
    part_files = []
    for index, chunk in enumerate(chunks, start=1):
        text_file = parts_dir / f"part_{index:03d}.txt"
        media_file = parts_dir / f"part_{index:03d}.mp3"
        text_file.write_text(chunk, encoding="utf-8")
        if not media_file.exists() or media_file.stat().st_size == 0:
            run(["edge-tts", "--voice", voice, "--file", str(text_file), "--write-media", str(media_file)])
        part_files.append(media_file)

    concat_file = parts_dir / "concat.txt"
    concat_file.write_text("".join(f"file '{part.resolve()}'\n" for part in part_files), encoding="utf-8")
    final = out_dir / f"{stem}_body_only_{voice}.mp3"
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_file), "-c", "copy", str(final)])
    print(f"AUDIO {slug} chunks={len(chunks)} {final}", flush=True)
    return final


def prompt_for_urls() -> list[str]:
    print("Paste one or more Wikipedia article links.")
    print("Use one link per line, then press Enter on an empty line to start.")
    urls = []
    while True:
        line = input("Wikipedia URL: ").strip()
        if not line:
            break
        urls.extend(part.strip() for part in re.split(r"[\s,，]+", line) if part.strip())
    return urls


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("urls", nargs="*", help="Wikipedia article URL(s). If omitted, the script prompts for links interactively.")
    parser.add_argument("--skip-audio", action="store_true")
    parser.add_argument("--only-audio", action="store_true")
    parser.add_argument("--voice", default=DEFAULT_VOICE, help="Use 'auto' to choose en-US-JennyNeural for English and zh-CN-XiaoxiaoNeural for Chinese.")
    parser.add_argument("--max-chars", type=int, default=DEFAULT_MAX_CHARS)
    parser.add_argument("--out-dir", type=Path, default=OUT)
    parser.add_argument("--work-dir", type=Path, default=WORK)
    args = parser.parse_args()
    if not args.urls:
        args.urls = prompt_for_urls()
    if not args.urls:
        parser.error("No Wikipedia URLs provided.")

    args.out_dir.mkdir(parents=True, exist_ok=True)
    args.work_dir.mkdir(parents=True, exist_ok=True)

    for url in args.urls:
        voice = voice_for_url(url, args.voice)
        if args.only_audio:
            slug = slug_from_url(url)
            stem = article_stem(slug, language_from_url(url))
            txt_path = args.out_dir / f"{stem}.txt"
            if not txt_path.exists() and language_from_url(url) == "zh":
                txt_path = args.out_dir / f"{slug}_Wikipedia_English_text.txt"
            if not txt_path.exists():
                raise FileNotFoundError(txt_path)
            synthesize_audio(slug, stem, txt_path, args.out_dir, args.work_dir, voice, args.max_chars)
        else:
            slug, stem, txt_path, html_path = build_text_and_html(url, args.out_dir, args.work_dir)
            convert_docs(stem, html_path, args.out_dir)
            if not args.skip_audio:
                synthesize_audio(slug, stem, txt_path, args.out_dir, args.work_dir, voice, args.max_chars)
        print(f"DONE {slug}", flush=True)


if __name__ == "__main__":
    main()
