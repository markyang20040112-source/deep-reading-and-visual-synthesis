"""
Safety-net unit tests for `scripts/corpus_graph_bridge.py`.
Does NOT require `graphifyy` to be installed locally.
"""

from __future__ import annotations

import json
import os
import shutil
import sys
import tempfile
from pathlib import Path
from unittest import mock

TESTS_DIR = Path(__file__).resolve().parent
SKILL_ROOT = TESTS_DIR.parent
SCRIPTS_DIR = SKILL_ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import corpus_graph_bridge as bridge  # type: ignore


def test_1_session_output_isolation() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        session_dir = Path(tmp) / "reading_sessions" / "20261218_demo"
        resolved = bridge.resolve_session_graph_dir(session_dir)
        assert resolved == session_dir.resolve() / "00_graphify_index"
        assert resolved.name == "00_graphify_index"


def test_2_scale_assessment_thresholds() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        small_dir = Path(tmp) / "small"
        small_dir.mkdir()
        for i in range(3):
            (small_dir / f"note_{i}.md").write_text("# Small\nhello world\n", encoding="utf-8")

        res_small = bridge.assess_corpus_scale(small_dir)
        assert res_small["exists"] is True
        assert res_small["doc_files"] == 3
        assert res_small["recommends_graphify"] is False

        big_dir = Path(tmp) / "big"
        big_dir.mkdir()
        for i in range(16):
            (big_dir / f"mod_{i}.py").write_text("def f():\n    return 1\n", encoding="utf-8")

        res_big = bridge.assess_corpus_scale(big_dir)
        assert res_big["code_files"] == 16
        assert res_big["is_code_dominant"] is True
        assert res_big["recommends_graphify"] is True


def test_3_env_check_never_leaks_secret_values() -> None:
    fake_secret = "sk-super-secret-value-12345"
    with mock.patch.dict(os.environ, {"GEMINI_API_KEY": fake_secret}, clear=False):
        with mock.patch.object(shutil, "which", return_value=None):
            info = bridge.check_graphify_env()
            serialized = json.dumps(info, ensure_ascii=False)
            assert info["installed"] is False
            assert info["has_external_llm"] is True
            assert "GEMINI_API_KEY" in info["detected_llm_env_vars"]
            assert fake_secret not in serialized
            assert info["default_policy"] == "not_recommended_unless_massive_corpus"


def test_4_graceful_fallback_when_not_installed() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp) / "src"
        src.mkdir()
        (src / "a.md").write_text("content", encoding="utf-8")
        sess = Path(tmp) / "sess"
        with mock.patch.object(shutil, "which", return_value=None):
            build_res = bridge.build_session_graph(src, sess, code_only=True)
            assert build_res["status"] == "NOT_INSTALLED"
            assert "00_graphify_index" in build_res["graph_dir"]

            query_res = bridge.query_session_graph(sess, "query", "hello")
            assert query_res["status"] == "NOT_INSTALLED"


def test_5_plan_semantic_chunks_writes_under_session() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp) / "docs"
        src.mkdir()
        for i in range(5):
            (src / f"doc_{i}.md").write_text(f"# Doc {i}\n" + ("word " * 100), encoding="utf-8")
        sess = Path(tmp) / "sess"

        plan_res = bridge.plan_semantic_chunks(src, sess, max_files_per_chunk=2, max_chars_per_chunk=100_000)
        assert plan_res["status"] == "OK"
        assert plan_res["total_doc_files"] == 5
        assert plan_res["total_chunks"] == 3
        plan_path = Path(plan_res["plan_path"])
        assert plan_path.is_file()
        assert plan_path.parent.parent == bridge.resolve_session_graph_dir(sess)


def main() -> int:
    tests = [
        test_1_session_output_isolation,
        test_2_scale_assessment_thresholds,
        test_3_env_check_never_leaks_secret_values,
        test_4_graceful_fallback_when_not_installed,
        test_5_plan_semantic_chunks_writes_under_session,
    ]
    passed = 0
    for fn in tests:
        try:
            fn()
            print(f"[PASS] {fn.__name__}")
            passed += 1
        except Exception as exc:
            print(f"[FAIL] {fn.__name__}: {exc}")
    print(f"\nSummary: {passed}/{len(tests)} passed.")
    return 0 if passed == len(tests) else 1


if __name__ == "__main__":
    raise SystemExit(main())
