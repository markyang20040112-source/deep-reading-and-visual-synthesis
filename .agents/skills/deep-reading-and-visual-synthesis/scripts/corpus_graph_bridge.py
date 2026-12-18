"""
corpus_graph_bridge.py
Phase 1 Optional Black-Box Bridge for Massive Multi-Document / Codebase Graph Indexing.

External Integration Notice:
This module wraps the optional third-party CLI tool Graphify
(https://github.com/Graphify-Labs/graphify, Apache-2.0 License, by Graphify Labs)
via subprocess calls using only Python standard library modules.
It contains NO upstream Graphify source code and performs NO modifications to it.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

EXTERNAL_LLM_ENV_KEYS = (
    "GEMINI_API_KEY",
    "GOOGLE_API_KEY",
    "OPENAI_API_KEY",
    "ANTHROPIC_API_KEY",
    "DEEPSEEK_API_KEY",
    "MOONSHOT_API_KEY",
    "OLLAMA_BASE_URL",
)

IGNORED_DIRS = frozenset({
    ".git",
    "node_modules",
    "__pycache__",
    "dist",
    "build",
    ".venv",
    "venv",
    ".ruff_cache",
    "00_graphify_index",
    "graphify-out",
})

CODE_EXTENSIONS = frozenset({
    ".py", ".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs",
    ".go", ".rs", ".java", ".kt", ".scala", ".c", ".h", ".cpp", ".hpp",
    ".cs", ".rb", ".php", ".swift", ".lua", ".zig", ".ps1", ".sh",
    ".sql", ".ex", ".exs", ".jl", ".r", ".dart", ".pas",
})

DOC_EXTENSIONS = frozenset({
    ".md", ".txt", ".rst", ".pdf", ".docx", ".pptx", ".xlsx", ".html", ".htm",
})

MEDIA_EXTENSIONS = frozenset({
    ".png", ".jpg", ".jpeg", ".webp", ".mp3", ".mp4", ".wav", ".m4a",
})

SUPPORTED_QUERY_MODES = frozenset({
    "query",
    "path",
    "explain",
    "def",
    "callers",
    "callees",
    "chain",
    "importers",
    "outline",
})

DEFAULT_MIN_FILE_THRESHOLD = 15
DEFAULT_MIN_WORD_THRESHOLD = 100_000


def resolve_session_graph_dir(session_dir: str | Path) -> Path:
    """Resolve and physically lock all Graphify outputs under `<session_dir>/00_graphify_index`."""
    return Path(session_dir).expanduser().resolve() / "00_graphify_index"


def _detect_external_llm_env_vars() -> list[str]:
    """Return names (never values) of configured external LLM or Ollama env vars."""
    return [k for k in EXTERNAL_LLM_ENV_KEYS if (os.environ.get(k) or "").strip()]


def check_graphify_env() -> dict[str, Any]:
    """Inspect local Graphify CLI availability and external LLM readiness without installing anything."""
    cli_path = shutil.which("graphify")
    uv_path = shutil.which("uv")
    detected_envs = _detect_external_llm_env_vars()
    return {
        "installed": bool(cli_path),
        "cli_path": cli_path,
        "uv_available": bool(uv_path),
        "python_executable": sys.executable,
        "detected_llm_env_vars": detected_envs,
        "has_external_llm": bool(detected_envs),
        "default_policy": "not_recommended_unless_massive_corpus",
        "recommended_install_cmds": {
            "code_only": "uv tool install graphifyy  # or: pip install graphifyy",
            "docs_and_chinese": 'uv tool install "graphifyy[pdf,chinese]"  # or: pip install "graphifyy[pdf,chinese]"',
        },
        "upstream_repo": "https://github.com/Graphify-Labs/graphify",
    }


def assess_corpus_scale(
    source_dir: str | Path,
    min_files: int = DEFAULT_MIN_FILE_THRESHOLD,
    min_words: int = DEFAULT_MIN_WORD_THRESHOLD,
) -> dict[str, Any]:
    """Scan corpus scale to decide whether optional Graphify indexing is warranted."""
    root = Path(source_dir).expanduser().resolve()
    if not root.exists():
        return {
            "exists": False,
            "source_dir": str(root),
            "total_files": 0,
            "code_files": 0,
            "doc_files": 0,
            "media_files": 0,
            "estimated_words": 0,
            "is_code_dominant": False,
            "recommends_graphify": False,
            "reasons": ["source_dir does not exist"],
        }

    code_files = 0
    doc_files = 0
    media_files = 0
    other_files = 0
    estimated_words = 0

    candidates = [root] if root.is_file() else []
    if root.is_dir():
        for dirpath, dirnames, filenames in os.walk(root):
            dirnames[:] = [d for d in dirnames if d not in IGNORED_DIRS]
            for fname in filenames:
                candidates.append(Path(dirpath) / fname)

    for fp in candidates:
        ext = fp.suffix.lower()
        if ext in CODE_EXTENSIONS:
            code_files += 1
        elif ext in DOC_EXTENSIONS:
            doc_files += 1
        elif ext in MEDIA_EXTENSIONS:
            media_files += 1
        else:
            other_files += 1
            continue

        if ext in CODE_EXTENSIONS or ext in {".md", ".txt", ".rst", ".html", ".htm"}:
            try:
                text = fp.read_text(encoding="utf-8", errors="ignore")
                ascii_words = len(text.split())
                cjk_chars = sum(1 for ch in text if "\u4e00" <= ch <= "\u9fff")
                estimated_words += max(ascii_words, cjk_chars)
            except OSError:
                pass
        elif ext == ".pdf":
            try:
                # Conservative heuristic: ~400 words per 10 KB of PDF stream when not parsed yet
                estimated_words += max(500, int(fp.stat().st_size / 25))
            except OSError:
                pass

    relevant_files = code_files + doc_files + media_files
    reasons: list[str] = []
    if relevant_files >= min_files:
        reasons.append(f"file_count={relevant_files} >= {min_files}")
    if estimated_words >= min_words:
        reasons.append(f"estimated_words~={estimated_words} >= {min_words}")
    if code_files >= min_files:
        reasons.append(f"codebase_files={code_files} >= {min_files}")

    return {
        "exists": True,
        "source_dir": str(root),
        "total_files": relevant_files + other_files,
        "code_files": code_files,
        "doc_files": doc_files,
        "media_files": media_files,
        "estimated_words": estimated_words,
        "is_code_dominant": code_files > 0 and code_files >= (doc_files + media_files),
        "recommends_graphify": bool(reasons),
        "reasons": reasons,
    }


def _subprocess_env(graph_dir: Path) -> dict[str, str]:
    """Return environment dict pinning GRAPHIFY_OUT strictly inside session graph_dir."""
    env = os.environ.copy()
    env["GRAPHIFY_OUT"] = str(graph_dir)
    env.setdefault("PYTHONUTF8", "1")
    return env


def _not_installed_response(graph_dir: Path, env_info: dict[str, Any]) -> dict[str, Any]:
    return {
        "status": "NOT_INSTALLED",
        "graph_dir": str(graph_dir),
        "message": (
            "本機尚未安裝 `graphify` CLI（一般閱讀預設不建議安裝）。"
            "若本次確實有超大量語料或整座程式碼庫建圖需求，可依需求自行安裝官方 PyPI 套件，"
            "或直接退回 deep-reading 原生 `00_drive_source_files/` 總索引模式。"
        ),
        "recommended_install_cmds": env_info["recommended_install_cmds"],
        "upstream_repo": env_info["upstream_repo"],
    }


def build_session_graph(
    source_dir: str | Path,
    session_dir: str | Path,
    code_only: bool = False,
    backend: str | None = None,
    no_viz: bool = False,
    timeout: int = 600,
) -> dict[str, Any]:
    """Build knowledge graph inside `<session_dir>/00_graphify_index` via external `graphify` CLI."""
    src_path = Path(source_dir).expanduser().resolve()
    session_path = Path(session_dir).expanduser().resolve()
    graph_dir = resolve_session_graph_dir(session_path)
    env_info = check_graphify_env()

    if not env_info["installed"]:
        return _not_installed_response(graph_dir, env_info)

    if not code_only and not backend and not env_info["has_external_llm"]:
        return {
            "status": "EXTERNAL_LLM_RECOMMENDED",
            "graph_dir": str(graph_dir),
            "message": (
                "偵測到需語意萃取大量文件，但本機尚未設定外部 API Key 或 Ollama。"
                "為避免狂燒目前 AI 工具對話流量，建議優先設定外部 API Key（如 GEMINI_API_KEY）或本機 Ollama；"
                "若明確同意改用目前 AI 工具額度，可改呼 `plan_semantic_chunks` 分批萃取，或退回原生總索引。"
            ),
            "supported_env_vars": list(EXTERNAL_LLM_ENV_KEYS),
        }

    graph_dir.mkdir(parents=True, exist_ok=True)
    cmd = [env_info["cli_path"], "extract", str(src_path), "--out", str(session_path)]
    if code_only:
        cmd.append("--code-only")
    if backend:
        cmd.extend(["--backend", backend])
    if no_viz:
        cmd.append("--no-viz")

    proc = subprocess.run(
        cmd,
        env=_subprocess_env(graph_dir),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout,
        check=False,
    )

    graph_json = graph_dir / "graph.json"
    report_md = graph_dir / "GRAPH_REPORT.md"
    return {
        "status": "OK" if proc.returncode == 0 and graph_json.is_file() else "ERROR",
        "returncode": proc.returncode,
        "graph_dir": str(graph_dir),
        "graph_json": str(graph_json) if graph_json.is_file() else None,
        "report_md": str(report_md) if report_md.is_file() else None,
        "stdout_tail": proc.stdout[-1500:] if proc.stdout else "",
        "stderr_tail": proc.stderr[-1500:] if proc.stderr else "",
    }


def plan_semantic_chunks(
    source_dir: str | Path,
    session_dir: str | Path,
    max_files_per_chunk: int = 12,
    max_chars_per_chunk: int = 40_000,
) -> dict[str, Any]:
    """
    Partition non-code files into bounded chunks for Track B (current AI assistant)
    and write `<session_dir>/00_graphify_index/.chunks/chunk_plan.json` for cost review.
    """
    src_path = Path(source_dir).expanduser().resolve()
    graph_dir = resolve_session_graph_dir(session_dir)
    chunks_dir = graph_dir / ".chunks"
    chunks_dir.mkdir(parents=True, exist_ok=True)

    doc_items: list[tuple[Path, int]] = []
    if src_path.is_dir():
        for dirpath, dirnames, filenames in os.walk(src_path):
            dirnames[:] = sorted(d for d in dirnames if d not in IGNORED_DIRS)
            for fname in sorted(filenames):
                fp = Path(dirpath) / fname
                if fp.suffix.lower() in DOC_EXTENSIONS:
                    try:
                        size_est = fp.stat().st_size
                    except OSError:
                        size_est = 0
                    doc_items.append((fp, size_est))

    chunks: list[dict[str, Any]] = []
    current_files: list[str] = []
    current_chars = 0

    for fp, size_est in doc_items:
        if current_files and (
            len(current_files) >= max_files_per_chunk
            or current_chars + size_est > max_chars_per_chunk
        ):
            idx = len(chunks) + 1
            chunks.append({
                "chunk_id": idx,
                "files": current_files,
                "estimated_bytes": current_chars,
                "output_json": str(chunks_dir / f"chunk_{idx:03d}.json"),
            })
            current_files = []
            current_chars = 0
        current_files.append(str(fp))
        current_chars += size_est

    if current_files:
        idx = len(chunks) + 1
        chunks.append({
            "chunk_id": idx,
            "files": current_files,
            "estimated_bytes": current_chars,
            "output_json": str(chunks_dir / f"chunk_{idx:03d}.json"),
        })

    plan_payload = {
        "source_dir": str(src_path),
        "graph_dir": str(graph_dir),
        "chunks_dir": str(chunks_dir),
        "total_doc_files": len(doc_items),
        "total_chunks": len(chunks),
        "chunk_schema": {
            "nodes": [{"id": "unique_slug", "label": "Display Name", "file_type": "document", "source_file": "path"}],
            "edges": [{"source": "id1", "target": "id2", "relation": "conceptually_related_to", "confidence": "EXTRACTED|INFERRED|AMBIGUOUS", "confidence_score": 0.95}],
            "hyperedges": [],
        },
        "chunks": chunks,
    }
    plan_path = chunks_dir / "chunk_plan.json"
    plan_path.write_text(json.dumps(plan_payload, indent=2, ensure_ascii=False), encoding="utf-8")
    return {
        "status": "OK",
        "plan_path": str(plan_path),
        "total_doc_files": len(doc_items),
        "total_chunks": len(chunks),
        "graph_dir": str(graph_dir),
    }


def _resolve_graphify_python(cli_path: str | None) -> str | None:
    """Resolve the Python interpreter inside the environment where `graphify` is installed."""
    if cli_path:
        cli_p = Path(cli_path)
        sibling_py = cli_p.parent / ("python.exe" if os.name == "nt" else "python")
        if sibling_py.is_file():
            return str(sibling_py)
    if shutil.which("uv"):
        proc = subprocess.run(
            ["uv", "tool", "run", "--from", "graphifyy", "python", "-c", "import sys; print(sys.executable)"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=False,
        )
        cand = (proc.stdout or "").strip().splitlines()
        if proc.returncode == 0 and cand and Path(cand[-1]).is_file():
            return cand[-1]
    return None


def assemble_session_graph(
    source_dir: str | Path,
    session_dir: str | Path,
    directed: bool = False,
) -> dict[str, Any]:
    """Assemble Track B chunk JSONs into `<session_dir>/00_graphify_index/graph.json` and `GRAPH_REPORT.md`."""
    src_path = Path(source_dir).expanduser().resolve()
    graph_dir = resolve_session_graph_dir(session_dir)
    chunks_dir = graph_dir / ".chunks"
    env_info = check_graphify_env()

    if not env_info["installed"]:
        return _not_installed_response(graph_dir, env_info)

    chunk_files = sorted(chunks_dir.glob("chunk_*.json")) if chunks_dir.is_dir() else []
    if not chunk_files:
        return {
            "status": "NO_CHUNKS",
            "graph_dir": str(graph_dir),
            "message": f"在 {chunks_dir} 找不到任何 chunk_*.json 萃取檔。",
        }

    all_nodes: list[dict[str, Any]] = []
    all_edges: list[dict[str, Any]] = []
    all_hyperedges: list[dict[str, Any]] = []
    seen_ids: set[str] = set()
    for cf in chunk_files:
        payload = json.loads(cf.read_text(encoding="utf-8"))
        for node in payload.get("nodes", []):
            node.setdefault("_origin", "semantic")
            nid = node.get("id")
            if nid and nid not in seen_ids:
                seen_ids.add(nid)
                all_nodes.append(node)
        for edge in payload.get("edges", []):
            edge.setdefault("_origin", "semantic")
            all_edges.append(edge)
        all_hyperedges.extend(payload.get("hyperedges", []))

    merged_path = chunks_dir / "merged_extract.json"
    merged_path.write_text(
        json.dumps(
            {
                "nodes": all_nodes,
                "edges": all_edges,
                "hyperedges": all_hyperedges,
                "input_tokens": 0,
                "output_tokens": 0,
            },
            indent=2,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    py_exec = _resolve_graphify_python(env_info["cli_path"])
    if not py_exec:
        return {
            "status": "ERROR",
            "graph_dir": str(graph_dir),
            "message": "找不到 graphify 所屬的 Python 直譯器，無法組裝 graph.json。",
        }

    inline_assemble = (
        "import json; from pathlib import Path; "
        "from graphify.build import build_from_json; "
        "from graphify.cluster import cluster, score_all; "
        "from graphify.analyze import god_nodes, surprising_connections, suggest_questions; "
        "from graphify.report import generate; "
        "from graphify.export import to_json; "
        f"ext = json.loads(Path({str(merged_path)!r}).read_text(encoding='utf-8')); "
        f"G = build_from_json(ext, root={str(src_path)!r}, directed={bool(directed)!r}); "
        "comm = cluster(G); coh = score_all(G, comm); "
        "gods = god_nodes(G); surp = surprising_connections(G, comm); "
        "labels = {c: f'Community {c}' for c in comm}; "
        "qs = suggest_questions(G, comm, labels); "
        f"out_json = Path({str(graph_dir / 'graph.json')!r}); "
        "to_json(G, comm, str(out_json), force=True); "
        "det = {'total_files': len({n.get('source_file','') for n in ext.get('nodes',[]) if n.get('source_file')}), 'files': {}}; "
        f"rep = generate(G, comm, coh, labels, gods, surp, det, {{'input':0,'output':0}}, {str(src_path)!r}, suggested_questions=qs); "
        f"Path({str(graph_dir / 'GRAPH_REPORT.md')!r}).write_text(rep, encoding='utf-8'); "
        "print(f'Graph: {G.number_of_nodes()} nodes, {G.number_of_edges()} edges, {len(comm)} communities')"
    )

    proc = subprocess.run(
        [py_exec, "-c", inline_assemble],
        env=_subprocess_env(graph_dir),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    graph_json = graph_dir / "graph.json"
    report_md = graph_dir / "GRAPH_REPORT.md"
    return {
        "status": "OK" if proc.returncode == 0 and graph_json.is_file() else "ERROR",
        "returncode": proc.returncode,
        "graph_dir": str(graph_dir),
        "graph_json": str(graph_json) if graph_json.is_file() else None,
        "report_md": str(report_md) if report_md.is_file() else None,
        "stdout": proc.stdout.strip(),
        "stderr": proc.stderr.strip(),
    }


def query_session_graph(
    session_dir: str | Path,
    mode: str,
    *args: str,
    budget: int = 2000,
    depth: int = 2,
) -> dict[str, Any]:
    """Query `<session_dir>/00_graphify_index/graph.json` without touching project root."""
    if mode not in SUPPORTED_QUERY_MODES:
        raise ValueError(f"Unsupported query mode '{mode}'. Choose from: {sorted(SUPPORTED_QUERY_MODES)}")

    graph_dir = resolve_session_graph_dir(session_dir)
    graph_json = graph_dir / "graph.json"
    env_info = check_graphify_env()
    if not env_info["installed"]:
        return _not_installed_response(graph_dir, env_info)
    if not graph_json.is_file():
        return {
            "status": "GRAPH_NOT_FOUND",
            "graph_dir": str(graph_dir),
            "message": f"找不到 {graph_json}，請先執行 build_session_graph 或 assemble_session_graph。",
        }

    cmd = [env_info["cli_path"], mode, *args, "--graph", str(graph_json)]
    if mode == "query":
        cmd.extend(["--budget", str(budget), "--depth", str(depth)])

    proc = subprocess.run(
        cmd,
        env=_subprocess_env(graph_dir),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    return {
        "status": "OK" if proc.returncode == 0 else f"EXIT_{proc.returncode}",
        "returncode": proc.returncode,
        "graph_json": str(graph_json),
        "stdout": proc.stdout,
        "stderr": proc.stderr,
    }


def _build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Deep-Reading Optional Corpus Graph Bridge")
    sub = p.add_subparsers(dest="subcmd", required=True)

    sub.add_parser("check", help="Check local graphify CLI and external LLM env readiness")

    ap_assess = sub.add_parser("assess", help="Assess corpus scale before deciding to enable Graphify")
    ap_assess.add_argument("source_dir")
    ap_assess.add_argument("--min-files", type=int, default=DEFAULT_MIN_FILE_THRESHOLD)
    ap_assess.add_argument("--min-words", type=int, default=DEFAULT_MIN_WORD_THRESHOLD)

    ap_build = sub.add_parser("build", help="Run graphify extract pinned to session 00_graphify_index")
    ap_build.add_argument("source_dir")
    ap_build.add_argument("session_dir")
    ap_build.add_argument("--code-only", action="store_true")
    ap_build.add_argument("--backend", default=None)
    ap_build.add_argument("--no-viz", action="store_true")

    ap_plan = sub.add_parser("plan-chunks", help="Partition documents for Track B AI semantic extraction")
    ap_plan.add_argument("source_dir")
    ap_plan.add_argument("session_dir")

    ap_asm = sub.add_parser("assemble", help="Assemble Track B chunk JSONs into graph.json and GRAPH_REPORT.md")
    ap_asm.add_argument("source_dir")
    ap_asm.add_argument("session_dir")
    ap_asm.add_argument("--directed", action="store_true")

    ap_q = sub.add_parser("query", help="Query session graph.json")
    ap_q.add_argument("session_dir")
    ap_q.add_argument("mode", choices=sorted(SUPPORTED_QUERY_MODES))
    ap_q.add_argument("query_args", nargs="*")
    ap_q.add_argument("--budget", type=int, default=2000)
    ap_q.add_argument("--depth", type=int, default=2)
    return p


def main() -> int:
    args = _build_parser().parse_args()
    if args.subcmd == "check":
        res = check_graphify_env()
    elif args.subcmd == "assess":
        res = assess_corpus_scale(args.source_dir, min_files=args.min_files, min_words=args.min_words)
    elif args.subcmd == "build":
        res = build_session_graph(
            args.source_dir,
            args.session_dir,
            code_only=args.code_only,
            backend=args.backend,
            no_viz=args.no_viz,
        )
    elif args.subcmd == "plan-chunks":
        res = plan_semantic_chunks(args.source_dir, args.session_dir)
    elif args.subcmd == "assemble":
        res = assemble_session_graph(args.source_dir, args.session_dir, directed=args.directed)
    else:
        res = query_session_graph(
            args.session_dir,
            args.mode,
            *args.query_args,
            budget=args.budget,
            depth=args.depth,
        )
    print(json.dumps(res, indent=2, ensure_ascii=False))
    return 0 if res.get("status") not in {"ERROR"} else 1


if __name__ == "__main__":
    raise SystemExit(main())
