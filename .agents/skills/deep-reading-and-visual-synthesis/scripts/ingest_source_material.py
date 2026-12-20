"""
ingest_source_material.py
Phase 1 Stage 0 Black-Box Source Ingestion & Normalization Engine.
Detects input modality (YouTube, web URL, local PDF, local DOCX, CSV, or raw text/Markdown)
and extracts clean, structured Markdown into `00_source_article.md`.

Provides:
- detect_input_modality(source_input: str) -> str
- ingest_url_to_markdown(url: str, output_md_path: Optional[str] = None, timeout: int = 20) -> dict
- ingest_google_doc_to_markdown(url: str, output_md_path: Optional[str] = None, title_override: Optional[str] = None) -> dict
- ingest_google_sheet_to_csv(url: str, output_csv_path: str, sheet_name: Optional[str] = None) -> dict
- ingest_youtube_transcript(url_or_id: str, output_md_path: Optional[str] = None, preferred_langs: tuple = ("zh-TW", "zh-Hant", "zh", "zh-Hans", "en")) -> dict
- ingest_local_document_to_markdown(file_path: str, output_md_path: Optional[str] = None) -> dict
- ingest_to_source_markdown(source_input: str, output_md_path: str, title_override: Optional[str] = None, sheet_name: Optional[str] = None) -> dict
"""

import argparse
import csv
import io
import json
import re
import sys
from contextlib import suppress
from datetime import datetime
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import parse_qs, quote, unquote, urlparse
from urllib.request import Request, urlopen

DEFAULT_USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
)

BLOCKED_PHRASES = (
    "just a moment...",
    "verify you are human",
    "cf-browser-verification",
    "attention required! | cloudflare",
    "enable javascript and cookies to continue",
    "access denied",
)

NOISE_XPATHS = (
    ".//script",
    ".//style",
    ".//noscript",
    ".//svg",
    ".//nav",
    ".//footer",
    ".//aside",
    ".//form",
    ".//*[contains(@class, 'sidebar')]",
    ".//*[contains(@class, 'cookie')]",
    ".//*[contains(@class, 'ads')]",
    ".//*[contains(@class, 'advertisement')]",
    ".//*[contains(@class, 'share-buttons')]",
    ".//*[contains(@class, 'related-posts')]",
)


def _extract_youtube_video_id(text: str) -> str | None:
    """Extract 11-character YouTube video ID from URL or raw ID string."""
    s = text.strip()
    if re.fullmatch(r"[A-Za-z0-9_-]{11}", s):
        return s
    parsed = urlparse(s)
    host = parsed.netloc.lower()
    if not host:
        return None
    if "youtu.be" in host:
        cand = parsed.path.strip("/").split("/")[0]
        return cand if re.fullmatch(r"[A-Za-z0-9_-]{11}", cand) else None
    if "youtube.com" in host or "youtube-nocookie.com" in host:
        if parsed.path == "/watch":
            vid = parse_qs(parsed.query).get("v", [None])[0]
            return vid if vid and re.fullmatch(r"[A-Za-z0-9_-]{11}", vid) else None
        for prefix in ("/shorts/", "/embed/", "/live/", "/v/"):
            if parsed.path.startswith(prefix):
                cand = parsed.path[len(prefix):].split("/")[0]
                return cand if re.fullmatch(r"[A-Za-z0-9_-]{11}", cand) else None
    return None


def _extract_google_doc_id(text: str) -> str | None:
    """Extract document ID from a Google Docs URL."""
    m = re.search(r"https?://docs\.google\.com/document/d/([A-Za-z0-9_-]+)", (text or "").strip())
    return m.group(1) if m else None


def _extract_google_sheet_id(text: str) -> str | None:
    """Extract spreadsheet ID from a Google Sheets URL."""
    m = re.search(r"https?://docs\.google\.com/spreadsheets/d/([A-Za-z0-9_-]+)", (text or "").strip())
    return m.group(1) if m else None


def _is_looker_studio_url(text: str) -> bool:
    """Return True if URL points to Google Looker Studio / Data Studio."""
    s = (text or "").strip().lower()
    if not s.startswith(("http://", "https://")):
        return False
    host = urlparse(s).netloc.lower()
    return host in ("datastudio.google.com", "lookerstudio.google.com")


def detect_input_modality(source_input: str) -> str:
    """
    Sniff input modality before Phase 1 routing.
    Returns one of: 'youtube', 'google_doc', 'google_sheet', 'looker_studio', 'web_url', 'pdf_file', 'docx_file', 'csv_dataset', 'text_or_md'.
    """
    s = (source_input or "").strip()
    if not s:
        return "text_or_md"
    if "\n" not in s and len(s) < 512:
        if _extract_youtube_video_id(s):
            return "youtube"
        if _extract_google_doc_id(s):
            return "google_doc"
        if _extract_google_sheet_id(s):
            return "google_sheet"
        if _is_looker_studio_url(s):
            return "looker_studio"
        lower = s.lower()
        if lower.startswith(("http://", "https://")):
            return "web_url"
        p = Path(s)
        ext = p.suffix.lower()
        if ext == ".pdf":
            return "pdf_file"
        if ext in (".docx", ".doc"):
            return "docx_file"
        if ext in (".csv", ".tsv", ".xlsx", ".xls"):
            return "csv_dataset"
    return "text_or_md"


def _looks_like_google_login_html(text: str) -> bool:
    head = (text or "")[:1200].lower()
    return ("<!doctype html" in head or "<html" in head) and (
        "accounts.google.com" in head or "servicelogin" in head or "sign in" in head
    )


def _extract_links_from_gdoc_html(html_text: str) -> list[str]:
    """Extract and unwrap embedded hyperlinks from Google Docs HTML export."""
    noise_hosts = ("fonts.googleapis.com", "fonts.gstatic.com", "www.w3.org", "schemas.openxmlformats.org")
    seen: set[str] = set()
    cleaned: list[str] = []
    for raw in re.findall(r"""href\s*=\s*["'](https?://[^"']+)["']""", html_text or "", re.IGNORECASE):
        url = raw.replace("&amp;", "&").strip()
        parsed = urlparse(url)
        if parsed.netloc.lower() in ("www.google.com", "google.com") and parsed.path == "/url":
            qs = parse_qs(parsed.query)
            target = (qs.get("q") or qs.get("url") or [None])[0]
            if target:
                url = unquote(target).strip()
                parsed = urlparse(url)
        if not parsed.scheme.startswith("http"):
            continue
        if parsed.netloc.lower() in noise_hosts:
            continue
        if url not in seen:
            seen.add(url)
            cleaned.append(url)
    return cleaned


def ingest_google_doc_to_markdown(
    url: str,
    output_md_path: str | None = None,
    title_override: str | None = None,
    timeout: int = 20,
) -> dict[str, Any]:
    """Fetch a public Google Doc as plain text + unwrap embedded hyperlinks into Markdown."""
    doc_id = _extract_google_doc_id(url)
    if not doc_id:
        return {
            "ok": False,
            "status": "INVALID_URL",
            "modality": "google_doc",
            "error": "無法從網址解析 Google Docs ID。",
        }
    txt_url = f"https://docs.google.com/document/d/{doc_id}/export?format=txt"
    status, body = _http_get_text(txt_url, timeout=timeout)
    if status != 200 or _looks_like_google_login_html(body) or not (body or "").strip():
        return {
            "ok": False,
            "status": "BLOCKED_OR_PRIVATE",
            "modality": "google_doc",
            "doc_id": doc_id,
            "http_status": status,
            "error": "Google Docs 可能未開放「知道連結的人可檢視」或無法存取，請確認權限或改用文字匯入。",
        }

    clean_text = body.lstrip("\ufeff").strip()
    first_line = next((ln.strip() for ln in clean_text.splitlines() if ln.strip()), "")
    title = title_override or (first_line[:80] if first_line else f"Google Doc {doc_id}")

    extracted_links: list[str] = []
    with suppress(Exception):
        html_url = f"https://docs.google.com/document/d/{doc_id}/export?format=html"
        h_status, h_body = _http_get_text(html_url, timeout=timeout)
        if h_status == 200 and not _looks_like_google_login_html(h_body):
            extracted_links = _extract_links_from_gdoc_html(h_body)

    md_body = clean_text
    if extracted_links:
        link_lines = "\n".join(f"- {u}" for u in extracted_links)
        md_body += f"\n\n## 內嵌超連結清單（自動自 Google Docs 提取）\n\n{link_lines}"

    formatted = _format_source_document(title, url, "google_doc", md_body)
    written = _write_output_if_requested(formatted, output_md_path)
    return {
        "ok": True,
        "status": "OK",
        "modality": "google_doc",
        "doc_id": doc_id,
        "title": title,
        "output_path": written,
        "char_count": len(clean_text),
        "extracted_links": extracted_links,
        "markdown": formatted,
    }


def ingest_google_sheet_to_csv(
    url: str,
    output_csv_path: str,
    sheet_name: str | None = None,
    timeout: int = 20,
) -> dict[str, Any]:
    """Export a public Google Sheet (or specific tab) as clean UTF-8-SIG CSV."""
    sheet_id = _extract_google_sheet_id(url)
    if not sheet_id:
        return {
            "ok": False,
            "status": "INVALID_URL",
            "modality": "google_sheet",
            "error": "無法從網址解析 Google Sheets ID。",
        }
    gviz_url = (
        f"https://docs.google.com/spreadsheets/d/{sheet_id}/gviz/tq?tqx=out:csv&sheet={quote(sheet_name)}"
        if sheet_name
        else f"https://docs.google.com/spreadsheets/d/{sheet_id}/export?format=csv"
    )
    status, body = _http_get_text(gviz_url, timeout=timeout)
    if status != 200 or _looks_like_google_login_html(body) or not (body or "").strip():
        return {
            "ok": False,
            "status": "BLOCKED_OR_PRIVATE",
            "modality": "google_sheet",
            "spreadsheet_id": sheet_id,
            "sheet_name": sheet_name,
            "http_status": status,
            "error": "Google Sheets 可能未開放公開檢視或分頁名稱不存在。",
        }

    clean_csv = body.lstrip("\ufeff")
    rows = list(csv.reader(io.StringIO(clean_csv)))
    if not rows:
        return {
            "ok": False,
            "status": "EMPTY_SHEET",
            "modality": "google_sheet",
            "spreadsheet_id": sheet_id,
            "sheet_name": sheet_name,
            "error": "匯出之試算表內容為空。",
        }
    headers = [h.strip() for h in rows[0]]
    out_path = Path(output_csv_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        for r in rows:
            writer.writerow(r)

    return {
        "ok": True,
        "status": "OK",
        "modality": "google_sheet",
        "spreadsheet_id": sheet_id,
        "sheet_name": sheet_name,
        "gviz_csv_url": gviz_url,
        "output_path": str(out_path.resolve()),
        "row_count": max(0, len(rows) - 1),
        "col_count": len(headers),
        "headers": headers,
    }


def _http_get_text(url: str, timeout: int = 20) -> tuple[int, str]:
    """Fetch URL body via `requests` if available, else standard library `urllib`."""
    headers = {
        "User-Agent": DEFAULT_USER_AGENT,
        "Accept": "text/html,application/xhtml+xml,text/markdown,text/plain;q=0.9,*/*;q=0.8",
        "Accept-Language": "zh-TW,zh;q=0.9,en;q=0.8",
    }
    try:
        import requests  # type: ignore

        resp = requests.get(url, headers=headers, timeout=timeout, allow_redirects=True)
        resp.encoding = resp.apparent_encoding or resp.encoding or "utf-8"
        return resp.status_code, resp.text
    except ImportError:
        pass
    except Exception as exc:
        raise RuntimeError(f"HTTP request failed: {exc}") from exc

    req = Request(url, headers=headers)
    try:
        with urlopen(req, timeout=timeout) as resp:
            raw = resp.read()
            charset = resp.headers.get_content_charset() or "utf-8"
            return resp.status, raw.decode(charset, errors="replace")
    except HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace") if exc.fp else ""
        return exc.code, body
    except URLError as exc:
        raise RuntimeError(f"URL open failed: {exc.reason}") from exc


def _clean_whitespace(text: str) -> str:
    return re.sub(r"\s+", " ", text or "").strip()


def _node_inline_text(el: Any) -> str:
    """Extract inline text with basic Markdown formatting for links, code, and emphasis."""
    parts: list[str] = []
    if el.text:
        parts.append(el.text)
    for child in el:
        tag = child.tag.lower() if isinstance(child.tag, str) else ""
        inner = _node_inline_text(child)
        if tag in ("strong", "b") and inner.strip():
            parts.append(f"**{inner.strip()}**")
        elif tag in ("em", "i") and inner.strip():
            parts.append(f"*{inner.strip()}*")
        elif tag == "code" and inner.strip():
            parts.append(f"`{inner.strip()}`")
        elif tag == "a" and inner.strip():
            href = (child.get("href") or "").strip()
            if href.startswith(("http://", "https://")):
                parts.append(f"[{inner.strip()}]({href})")
            else:
                parts.append(inner)
        elif tag == "br":
            parts.append("\n")
        else:
            parts.append(inner)
        if child.tail:
            parts.append(child.tail)
    return "".join(parts)


def _table_to_markdown(table_el: Any) -> str:
    """Convert an HTML <table> element to a GitHub-flavored Markdown table."""
    rows: list[list[str]] = []
    for tr in table_el.xpath(".//tr"):
        cells = [_clean_whitespace(_node_inline_text(td)).replace("|", "\\|") for td in tr.xpath("./th|./td")]
        if any(cells):
            rows.append(cells)
    if not rows:
        return ""
    col_count = max(len(r) for r in rows)
    normalized = [r + [""] * (col_count - len(r)) for r in rows]
    lines = [
        "| " + " | ".join(normalized[0]) + " |",
        "| " + " | ".join(["---"] * col_count) + " |",
    ]
    for r in normalized[1:]:
        lines.append("| " + " | ".join(r) + " |")
    return "\n".join(lines)


def _html_node_to_markdown(node: Any, blocks: list[str]) -> None:
    """Recursively convert block-level HTML elements to clean Markdown blocks."""
    tag = node.tag.lower() if isinstance(node.tag, str) else ""
    if not tag:
        return
    if tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
        txt = _clean_whitespace(_node_inline_text(node))
        if txt:
            blocks.append(f"{'#' * int(tag[1])} {txt}")
        return
    if tag == "p":
        txt = _clean_whitespace(_node_inline_text(node))
        if txt:
            blocks.append(txt)
        return
    if tag == "blockquote":
        txt = _clean_whitespace(" ".join(node.itertext()))
        if txt:
            blocks.append("\n".join(f"> {line}" for line in txt.splitlines() if line.strip()))
        return
    if tag == "pre":
        code = "".join(node.itertext()).strip("\n")
        if code.strip():
            blocks.append(f"```\n{code}\n```")
        return
    if tag in ("ul", "ol"):
        items: list[str] = []
        for idx, li in enumerate(node.xpath("./li"), start=1):
            txt = _clean_whitespace(_node_inline_text(li))
            if txt:
                prefix = f"{idx}." if tag == "ol" else "-"
                items.append(f"{prefix} {txt}")
        if items:
            blocks.append("\n".join(items))
        return
    if tag == "table":
        tbl = _table_to_markdown(node)
        if tbl:
            blocks.append(tbl)
        return
    for child in node:
        _html_node_to_markdown(child, blocks)


def _format_source_document(
    title: str,
    source_ref: str,
    modality_label: str,
    body_markdown: str,
    extra_notice: str | None = None,
) -> str:
    """Wrap extracted content with a uniform Phase 1 `00_source_article.md` header."""
    ts = datetime.now().strftime("%Y-%m-%d %H:%M")
    lines = [
        f"# {title.strip() or '未命名來源素材'}",
        "",
        f"- **原始來源**：{source_ref}",
        f"- **素材型態**：`{modality_label}`",
        f"- **自動擷取時間**：{ts}",
        "",
    ]
    if extra_notice:
        lines.extend([extra_notice.strip(), ""])
    lines.extend(["---", "", body_markdown.strip(), ""])
    return "\n".join(lines)


def _write_output_if_requested(content: str, output_md_path: str | None) -> str | None:
    if not output_md_path:
        return None
    out = Path(output_md_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(content, encoding="utf-8")
    return str(out.resolve())


def _is_safe_public_http_url(url: str) -> bool:
    """Only allow plain public http/https URLs without credentials, local/private hosts, or secret query keys."""
    import ipaddress

    parsed = urlparse((url or "").strip())
    if parsed.scheme not in ("http", "https"):
        return False
    if parsed.username or parsed.password:
        return False
    host = (parsed.hostname or "").lower().rstrip(".")
    if not host or host == "localhost" or host.endswith(".local") or host.endswith(".internal"):
        return False
    try:
        ip = ipaddress.ip_address(host)
        if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved or ip.is_multicast:
            return False
    except ValueError:
        pass
    sensitive_keys = {"token", "key", "api_key", "apikey", "auth", "sig", "signature", "secret", "password", "code"}
    query_keys = {k.lower() for k in parse_qs(parsed.query).keys()}
    if query_keys & sensitive_keys:
        return False
    return True


def _fetch_via_jina_reader(url: str, timeout: int = 20) -> tuple[int, str]:
    """Fetch public JS-rendered page as Markdown via Jina Reader (r.jina.ai) using stdlib urllib."""
    req = Request(
        f"https://r.jina.ai/{url.strip()}",
        headers={
            "User-Agent": DEFAULT_USER_AGENT,
            "Accept": "text/plain, text/markdown;q=0.9",
        },
    )
    try:
        with urlopen(req, timeout=timeout) as resp:
            status = getattr(resp, "status", 200)
            body = resp.read().decode("utf-8", errors="replace")
            return status, body
    except HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace") if hasattr(exc, "read") else ""
        return exc.code, body
    except (URLError, TimeoutError, OSError) as exc:
        raise RuntimeError(str(exc)) from exc


def ingest_url_to_markdown(
    url: str,
    output_md_path: str | None = None,
    timeout: int = 20,
    title_override: str | None = None,
    allow_jina_fallback: bool = True,
) -> dict[str, Any]:
    """
    Fetch a web page (with HackMD raw markdown fast-path) and convert main content to clean Markdown.
    Returns structured status dict; degrades gracefully on HTTP 401/403/429 or anti-bot walls.
    """
    parsed = urlparse(url.strip())
    if parsed.scheme not in ("http", "https"):
        return {
            "ok": False,
            "status": "INVALID_URL",
            "modality": "web_url",
            "error": "僅支援 http:// 或 https:// 網址。",
        }

    # HackMD raw markdown fast-path
    if "hackmd.io" in parsed.netloc.lower() and not parsed.path.endswith("/download"):
        base_hackmd = f"{parsed.scheme}://{parsed.netloc}{parsed.path.rstrip('/')}"
        with suppress(RuntimeError, OSError, ValueError):
            st, md_raw = _http_get_text(f"{base_hackmd}/download", timeout=timeout)
            if st == 200 and md_raw.strip() and "<html" not in md_raw[:300].lower():
                first_h1 = re.search(r"(?m)^#\s+(.+)$", md_raw)
                title = title_override or (first_h1.group(1).strip() if first_h1 else base_hackmd.split("/")[-1])
                formatted = _format_source_document(title, url, "web_url (HackMD)", md_raw)
                written = _write_output_if_requested(formatted, output_md_path)
                return {
                    "ok": True,
                    "status": "OK",
                    "modality": "web_url",
                    "title": title,
                    "output_path": written,
                    "char_count": len(md_raw.strip()),
                    "markdown": formatted,
                }

    try:
        status_code, html_text = _http_get_text(url, timeout=timeout)
    except (RuntimeError, OSError, ValueError) as exc:
        return {
            "ok": False,
            "status": "FETCH_ERROR",
            "modality": "web_url",
            "error": f"網頁連線失敗：{exc}",
        }

    lower_html = html_text.lower()
    if status_code in (401, 403, 429) or any(phrase in lower_html for phrase in BLOCKED_PHRASES):
        return {
            "ok": False,
            "status": "BLOCKED_OR_TOO_SHORT",
            "modality": "web_url",
            "http_status": status_code,
            "error": "目標網頁受反爬蟲或登入牆保護，請直接複製貼上內文。",
        }
    if status_code >= 400:
        return {
            "ok": False,
            "status": "HTTP_ERROR",
            "modality": "web_url",
            "http_status": status_code,
            "error": f"目標網頁回傳錯誤狀態碼 HTTP {status_code}。",
        }

    # Optional trafilatura upgrade when installed
    title = title_override or ""
    body_md = ""
    with suppress(ImportError, RuntimeError, ValueError, OSError):
        import trafilatura  # type: ignore

        extracted = trafilatura.extract(
            html_text,
            output_format="markdown",
            include_tables=True,
            include_links=True,
            with_metadata=False,
        )
        if extracted and len(extracted.strip()) >= 120:
            body_md = extracted.strip()

    from lxml import etree
    from lxml import html as lxml_html

    try:
        doc = lxml_html.fromstring(html_text)
    except (etree.LxmlError, ValueError, TypeError) as exc:
        return {
            "ok": False,
            "status": "PARSE_ERROR",
            "modality": "web_url",
            "error": f"HTML 解析失敗：{exc}",
        }

    if not title:
        title_els = doc.xpath("//meta[@property='og:title']/@content | //title/text()")
        title = _clean_whitespace(title_els[0]) if title_els else parsed.netloc

    if not body_md:
        for xp in NOISE_XPATHS:
            for bad in doc.xpath(xp):
                parent = bad.getparent()
                if parent is not None:
                    parent.remove(bad)

        candidates = doc.xpath("//article | //*[@role='main'] | //main")
        root_node = None
        if candidates:
            root_node = max(candidates, key=lambda el: len(_clean_whitespace(" ".join(el.itertext()))))
        else:
            body_els = doc.xpath("//body")
            root_node = body_els[0] if body_els else doc

        blocks: list[str] = []
        _html_node_to_markdown(root_node, blocks)
        body_md = "\n\n".join(blocks).strip()
        if len(body_md) < 120:
            fallback_txt = "\n\n".join(
                _clean_whitespace(" ".join(p.itertext()))
                for p in root_node.xpath(".//p")
                if _clean_whitespace(" ".join(p.itertext()))
            )
            if len(fallback_txt) > len(body_md):
                body_md = fallback_txt

    fallback_used: str | None = None
    if len(re.sub(r"\s+", "", body_md)) < 120:
        if allow_jina_fallback and status_code == 200 and _is_safe_public_http_url(url):
            with suppress(RuntimeError, OSError, ValueError):
                j_status, j_text = _fetch_via_jina_reader(url, timeout=timeout)
                j_lower = j_text.lower()
                if (
                    j_status == 200
                    and not any(phrase in j_lower for phrase in BLOCKED_PHRASES)
                    and len(re.sub(r"\s+", "", j_text)) >= 120
                ):
                    body_md = j_text.strip()
                    fallback_used = "jina_reader"

    if len(re.sub(r"\s+", "", body_md)) < 120:
        return {
            "ok": False,
            "status": "BLOCKED_OR_TOO_SHORT",
            "modality": "web_url",
            "error": "目標網頁受反爬蟲或登入牆保護，或正文過短（< 120 字），請直接複製貼上內文。",
        }

    formatted = _format_source_document(title, url, "web_url", body_md)
    written = _write_output_if_requested(formatted, output_md_path)
    result: dict[str, Any] = {
        "ok": True,
        "status": "OK",
        "modality": "web_url",
        "title": title,
        "output_path": written,
        "char_count": len(body_md),
        "markdown": formatted,
    }
    if fallback_used:
        result["fallback_used"] = fallback_used
    return result


def _fetch_youtube_oembed(video_id: str) -> tuple[str, str]:
    """Fetch video title and channel name via YouTube oEmbed without API keys."""
    watch_url = f"https://www.youtube.com/watch?v={video_id}"
    oembed_url = f"https://www.youtube.com/oembed?url={quote(watch_url, safe='')}&format=json"
    with suppress(RuntimeError, OSError, json.JSONDecodeError, ValueError):
        status, body = _http_get_text(oembed_url, timeout=10)
        if status == 200:
            data = json.loads(body)
            return str(data.get("title") or "").strip(), str(data.get("author_name") or "").strip()
    return f"YouTube 影片 ({video_id})", ""


def _select_youtube_transcript(transcript_list: Any, preferred_langs: tuple) -> Any:
    """Pick best transcript: manual preferred -> generated preferred -> first available."""
    from youtube_transcript_api._errors import YouTubeTranscriptApiException  # type: ignore

    with suppress(YouTubeTranscriptApiException, LookupError, AttributeError, ValueError):
        return transcript_list.find_manually_created_transcript(list(preferred_langs))
    with suppress(YouTubeTranscriptApiException, LookupError, AttributeError, ValueError):
        return transcript_list.find_generated_transcript(list(preferred_langs))
    for tr in transcript_list:
        return tr
    return None


def _aggregate_transcript_chunks(entries: list[Any], bucket_seconds: int = 60) -> str:
    """Aggregate short caption snippets into readable timestamped paragraphs."""
    paragraphs: list[str] = []
    bucket_start: float | None = None
    bucket_texts: list[str] = []

    def _flush() -> None:
        if bucket_start is None or not bucket_texts:
            return
        total_sec = int(bucket_start)
        mm, ss = divmod(total_sec, 60)
        hh, mm = divmod(mm, 60)
        stamp = f"{hh:02d}:{mm:02d}:{ss:02d}" if hh else f"{mm:02d}:{ss:02d}"
        joined = " ".join(bucket_texts)
        joined = re.sub(r"\s+", " ", joined).strip()
        if joined:
            paragraphs.append(f"**[{stamp}]** {joined}")

    for item in entries:
        text = item.get("text", "") if isinstance(item, dict) else getattr(item, "text", "")
        start = item.get("start", 0.0) if isinstance(item, dict) else getattr(item, "start", 0.0)
        cleaned = _clean_whitespace(str(text).replace("\n", " "))
        if not cleaned:
            continue
        if bucket_start is None:
            bucket_start = float(start)
        if float(start) - bucket_start >= bucket_seconds and bucket_texts:
            _flush()
            bucket_start = float(start)
            bucket_texts = [cleaned]
        else:
            bucket_texts.append(cleaned)

    _flush()
    return "\n\n".join(paragraphs)


def ingest_youtube_transcript(
    url_or_id: str,
    output_md_path: str | None = None,
    preferred_langs: tuple = ("zh-TW", "zh-Hant", "zh", "zh-Hans", "en"),
    title_override: str | None = None,
) -> dict[str, Any]:
    """
    Download YouTube captions/transcript into timestamped Markdown paragraphs.
    Supports both youtube-transcript-api >= 1.x instance methods and legacy classmethods.
    """
    video_id = _extract_youtube_video_id(url_or_id)
    if not video_id:
        return {
            "ok": False,
            "status": "INVALID_YOUTUBE_URL",
            "modality": "youtube",
            "error": "無法解析 YouTube 影片 ID。",
        }

    try:
        from youtube_transcript_api import YouTubeTranscriptApi  # type: ignore
        from youtube_transcript_api._errors import YouTubeTranscriptApiException  # type: ignore
    except ImportError:
        return {
            "ok": False,
            "status": "MISSING_DEPENDENCY",
            "modality": "youtube",
            "error": "尚未安裝 youtube-transcript-api，請執行 `python -m pip install youtube-transcript-api`。",
        }

    try:
        if hasattr(YouTubeTranscriptApi, "list_transcripts"):
            transcript_list = YouTubeTranscriptApi.list_transcripts(video_id)
        else:
            api = YouTubeTranscriptApi()
            transcript_list = api.list(video_id)
        selected = _select_youtube_transcript(transcript_list, preferred_langs)
        if selected is None:
            return {
                "ok": False,
                "status": "NO_TRANSCRIPT",
                "modality": "youtube",
                "error": "此影片沒有任何可用的字幕軌道。",
            }
        raw_entries = list(selected.fetch())
        is_generated = bool(getattr(selected, "is_generated", False))
        lang_code = str(getattr(selected, "language_code", "unknown"))
    except (YouTubeTranscriptApiException, OSError, RuntimeError, ValueError, TypeError) as exc:
        return {
            "ok": False,
            "status": "TRANSCRIPT_FETCH_ERROR",
            "modality": "youtube",
            "error": f"YouTube 字幕擷取失敗：{exc}",
        }

    title, author = _fetch_youtube_oembed(video_id)
    final_title = title_override or (f"{title}（{author}）" if author else title)
    body_md = _aggregate_transcript_chunks(raw_entries, bucket_seconds=60)
    notice = None
    if is_generated:
        notice = (
            "> ⚠️ **【自動生成字幕校準提醒】**：本逐字稿由 YouTube 自動語音辨識生成"
            f"（語言代碼：`{lang_code}`），專有名詞或同音字可能存在誤差，於 Phase 1 蘇格拉底推演時請結合上下文脈絡判讀。"
        )
    watch_url = f"https://www.youtube.com/watch?v={video_id}"
    formatted = _format_source_document(
        final_title,
        watch_url,
        f"youtube (lang={lang_code}, auto_generated={is_generated})",
        body_md,
        extra_notice=notice,
    )
    written = _write_output_if_requested(formatted, output_md_path)
    return {
        "ok": True,
        "status": "OK",
        "modality": "youtube",
        "video_id": video_id,
        "title": final_title,
        "language_code": lang_code,
        "is_generated": is_generated,
        "output_path": written,
        "char_count": len(body_md),
        "markdown": formatted,
    }


def _docx_to_markdown(path: Path) -> str:
    """Convert .docx paragraphs (headings + body) and tables in document order to Markdown."""
    from docx import Document  # type: ignore
    from docx.opc.exceptions import OpcError  # type: ignore
    from docx.oxml.table import CT_Tbl  # type: ignore
    from docx.oxml.text.paragraph import CT_P  # type: ignore
    from docx.table import Table  # type: ignore
    from docx.text.paragraph import Paragraph  # type: ignore

    try:
        doc = Document(str(path))
    except OpcError as exc:
        raise RuntimeError(f"DOCX 檔案讀取失敗：{exc}") from exc
    blocks: list[str] = []

    for child in doc.element.body.iterchildren():
        if isinstance(child, CT_P):
            para = Paragraph(child, doc)
            text = _clean_whitespace(para.text)
            if not text:
                continue
            style_name = (para.style.name or "").lower() if para.style else ""
            m = re.search(r"heading\s*([1-6])", style_name)
            if m:
                blocks.append(f"{'#' * int(m.group(1))} {text}")
            elif "title" in style_name:
                blocks.append(f"# {text}")
            elif "list" in style_name:
                blocks.append(f"- {text}")
            else:
                blocks.append(text)
        elif isinstance(child, CT_Tbl):
            tbl = Table(child, doc)
            rows: list[list[str]] = []
            for row in tbl.rows:
                cells = [_clean_whitespace(c.text).replace("|", "\\|") for c in row.cells]
                if any(cells):
                    rows.append(cells)
            if rows:
                col_count = max(len(r) for r in rows)
                norm = [r + [""] * (col_count - len(r)) for r in rows]
                t_lines = [
                    "| " + " | ".join(norm[0]) + " |",
                    "| " + " | ".join(["---"] * col_count) + " |",
                ]
                for r in norm[1:]:
                    t_lines.append("| " + " | ".join(r) + " |")
                blocks.append("\n".join(t_lines))

    return "\n\n".join(blocks).strip()


def _pdf_to_markdown(path: Path) -> str:
    """Extract PDF into structured Markdown via pymupdf4llm, falling back to pymupdf."""
    with suppress(ImportError, RuntimeError, ValueError, OSError, TypeError):
        import pymupdf4llm  # type: ignore

        md_text = pymupdf4llm.to_markdown(str(path))
        if md_text and md_text.strip():
            return md_text.strip()

    import pymupdf  # type: ignore

    pages: list[str] = []
    with pymupdf.open(str(path)) as pdf:
        for idx, page in enumerate(pdf, start=1):
            txt = page.get_text("text").strip()
            if txt:
                pages.append(f"## Page {idx}\n\n{txt}")
    return "\n\n".join(pages).strip()


def ingest_local_document_to_markdown(
    file_path: str,
    output_md_path: str | None = None,
    title_override: str | None = None,
) -> dict[str, Any]:
    """Convert a local .pdf, .docx, .md, or .txt file into Phase 1 `00_source_article.md`."""
    p = Path(file_path)
    if not p.exists() or not p.is_file():
        return {
            "ok": False,
            "status": "FILE_NOT_FOUND",
            "modality": "local_document",
            "error": f"找不到檔案：{file_path}",
        }

    ext = p.suffix.lower()
    title = title_override or p.stem
    try:
        if ext == ".pdf":
            modality = "pdf_file"
            body_md = _pdf_to_markdown(p)
        elif ext == ".docx":
            modality = "docx_file"
            body_md = _docx_to_markdown(p)
        elif ext in (".md", ".txt"):
            modality = "text_or_md"
            body_md = p.read_text(encoding="utf-8", errors="replace").strip()
        else:
            return {
                "ok": False,
                "status": "UNSUPPORTED_EXTENSION",
                "modality": ext,
                "error": f"不支援的本機文件格式 `{ext}`（支援 `.pdf`、`.docx`、`.md`、`.txt`）。",
            }
    except (OSError, RuntimeError, ValueError, TypeError, KeyError, AttributeError) as exc:
        return {
            "ok": False,
            "status": "DOCUMENT_PARSE_ERROR",
            "modality": ext,
            "error": f"文件解析失敗：{exc}",
        }

    if not body_md:
        return {
            "ok": False,
            "status": "EMPTY_DOCUMENT",
            "modality": modality,
            "error": "文件內容為空或為純掃描影像 PDF（無可選取文字）。",
        }

    formatted = _format_source_document(title, str(p), modality, body_md)
    written = _write_output_if_requested(formatted, output_md_path)
    return {
        "ok": True,
        "status": "OK",
        "modality": modality,
        "title": title,
        "output_path": written,
        "char_count": len(body_md),
        "markdown": formatted,
    }


def ingest_to_source_markdown(
    source_input: str,
    output_md_path: str,
    title_override: str | None = None,
    allow_jina_fallback: bool = True,
    sheet_name: str | None = None,
) -> dict[str, Any]:
    """
    Unified Stage 0 dispatcher: detects modality and extracts clean Markdown (or CSV for Sheets) into `output_md_path`.
    """
    modality = detect_input_modality(source_input)
    if modality == "youtube":
        return ingest_youtube_transcript(source_input, output_md_path=output_md_path, title_override=title_override)
    if modality == "google_doc":
        return ingest_google_doc_to_markdown(source_input, output_md_path=output_md_path, title_override=title_override)
    if modality == "google_sheet":
        out_p = Path(output_md_path)
        if out_p.suffix.lower() == ".csv":
            return ingest_google_sheet_to_csv(source_input, str(out_p), sheet_name=sheet_name)
        csv_target = out_p.with_suffix(".csv")
        csv_res = ingest_google_sheet_to_csv(source_input, str(csv_target), sheet_name=sheet_name)
        if not csv_res.get("ok"):
            return csv_res
        title = title_override or f"Google Sheets 匯出摘要 ({csv_res.get('sheet_name') or '預設分頁'})"
        summary_body = (
            f"- **Spreadsheet ID**：`{csv_res['spreadsheet_id']}`\n"
            f"- **分頁**：`{csv_res.get('sheet_name') or '(預設)'}`\n"
            f"- **匯出 CSV**：`{csv_res['output_path']}`（{csv_res['row_count']} 列 × {csv_res['col_count']} 欄）\n"
            f"- **欄位清單**：{', '.join(f'`{h}`' for h in csv_res['headers'])}\n"
            f"- **活連線 CSV 網址**：{csv_res['gviz_csv_url']}\n"
        )
        formatted = _format_source_document(title, source_input, "google_sheet", summary_body)
        written = _write_output_if_requested(formatted, str(out_p))
        csv_res["summary_md_path"] = written
        csv_res["markdown"] = formatted
        return csv_res
    if modality == "looker_studio":
        title = title_override or "Looker Studio / Data Studio 線上資料源參考"
        body_md = (
            f"此連結為 Google Looker Studio / Data Studio 線上報表或資料源，無法直接匯出為靜態 Markdown。\n\n"
            f"- **原始連結**：{source_input.strip()}\n"
            f"- **建議處理路徑**：請啟用 `phase1_reading/modules/doc_only_and_tracking_protocol.md` 搭配相關說明文件進行設計，並於 Format E 階段參閱 `02_build_bi_studio.md`。\n"
        )
        formatted = _format_source_document(title, source_input.strip(), "looker_studio", body_md)
        written = _write_output_if_requested(formatted, output_md_path)
        return {
            "ok": True,
            "status": "LIVE_BI_REFERENCE",
            "modality": "looker_studio",
            "title": title,
            "output_path": written,
            "char_count": len(body_md),
            "markdown": formatted,
        }
    if modality == "web_url":
        return ingest_url_to_markdown(
            source_input,
            output_md_path=output_md_path,
            title_override=title_override,
            allow_jina_fallback=allow_jina_fallback,
        )
    if modality in ("pdf_file", "docx_file"):
        return ingest_local_document_to_markdown(source_input, output_md_path=output_md_path, title_override=title_override)
    if modality == "csv_dataset":
        return {
            "ok": False,
            "status": "CSV_PASSTHROUGH",
            "modality": "csv_dataset",
            "error": "CSV / 試算表屬於 Mode 2 原始數據集，請原封不動存入 `data/<原檔名>.csv` 並走 `mode2_dataset_codebook_protocol.md`。",
        }

    # text_or_md: either a local .md/.txt file path or direct raw text
    cand = Path(source_input.strip())
    if "\n" not in source_input and len(source_input) < 512 and cand.exists() and cand.is_file():
        return ingest_local_document_to_markdown(str(cand), output_md_path=output_md_path, title_override=title_override)

    title = title_override or "使用者提供之原始文獻素材"
    formatted = _format_source_document(title, "Direct User Input", "text_or_md", source_input.strip())
    written = _write_output_if_requested(formatted, output_md_path)
    return {
        "ok": True,
        "status": "OK",
        "modality": "text_or_md",
        "title": title,
        "output_path": written,
        "char_count": len(source_input.strip()),
        "markdown": formatted,
    }


if __name__ == "__main__":
    with suppress(AttributeError, OSError, ValueError):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")

    parser = argparse.ArgumentParser(description="Stage 0 Black-Box Source Material Ingestor -> 00_source_article.md")
    parser.add_argument("--input", "-i", required=True, help="URL, YouTube link/ID, local .pdf/.docx/.md/.txt path, or text.")
    parser.add_argument("--output", "-o", required=True, help="Target path for 00_source_article.md.")
    parser.add_argument("--title", "-t", default=None, help="Optional title override.")
    parser.add_argument("--sheet-name", default=None, help="Optional Google Sheets tab name for CSV export.")
    args = parser.parse_args()

    res = ingest_to_source_markdown(
        args.input,
        args.output,
        title_override=args.title,
        sheet_name=args.sheet_name,
    )
    summary = {k: v for k, v in res.items() if k != "markdown"}
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    if not res.get("ok"):
        sys.exit(1)
