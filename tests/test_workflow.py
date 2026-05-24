"""ワークフローのプロパティテスト - ADR保存と連番."""

import tempfile
from pathlib import Path
from unittest.mock import patch

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from src.workflow import save_adr, get_next_adr_number


# --- Strategies ---

# ADRパラメータ用のストラテジー
adr_numbers = st.integers(min_value=1, max_value=999)
adr_titles = st.text(
    alphabet=st.characters(whitelist_categories=("L", "N"), whitelist_characters="-_"),
    min_size=1,
    max_size=30,
)
adr_phases = st.sampled_from(["設計", "デザイン", "生成"])
adr_text = st.text(
    alphabet=st.characters(whitelist_categories=("L", "N", "P", "Z"), whitelist_characters="。、\n"),
    min_size=1,
    max_size=200,
)


@pytest.mark.property
@given(
    number=adr_numbers,
    title=adr_titles,
    phase=adr_phases,
    context=adr_text,
    decision=adr_text,
    reason=adr_text,
)
@settings(max_examples=100)
def test_adr_save_roundtrip(number, title, phase, context, decision, reason):
    """Property 9: ADR保存のラウンドトリップ.

    任意の有効なADRパラメータに対して、save_adr()で保存されたファイルを
    読み込むと、テンプレート形式に従い、入力パラメータがすべて含まれていること。

    **Validates: Requirements 10.1, 10.2, 10.3**
    """
    with tempfile.TemporaryDirectory() as tmp_dir:
        tmp_path = Path(tmp_dir)
        with patch("src.workflow.DOCS_DIR", tmp_path):
            # ADRを保存
            result_path = save_adr(
                number=number,
                title=title,
                phase=phase,
                context=context,
                decision=decision,
                reason=reason,
            )

            # ファイルが存在することを確認
            assert result_path.exists(), f"ADRファイルが作成されていない: {result_path}"

            # ファイル内容を読み込み
            content = result_path.read_text(encoding="utf-8")

            # すべてのパラメータが含まれていることを確認
            assert f"ADR-{number:03d}" in content, "ADR番号が含まれていない"
            assert title in content, "タイトルが含まれていない"
            assert phase in content, "フェーズが含まれていない"
            assert context in content, "コンテキストが含まれていない"
            assert decision in content, "決定が含まれていない"
            assert reason in content, "理由が含まれていない"


@pytest.mark.property
@given(
    numbers=st.lists(
        st.integers(min_value=1, max_value=999),
        min_size=1,
        max_size=10,
        unique=True,
    )
)
@settings(max_examples=100)
def test_adr_next_number_accuracy(numbers):
    """Property 10: ADR連番の正確性.

    任意の既存ADRファイルセット（番号が連続とは限らない）に対して、
    get_next_adr_number()は既存の最大番号+1を返すこと。
    ファイルが存在しない場合は1を返すこと。

    **Validates: Requirements 10.4**
    """
    with tempfile.TemporaryDirectory() as tmp_dir:
        tmp_path = Path(tmp_dir)
        with patch("src.workflow.DOCS_DIR", tmp_path):
            # ADRファイルが存在しない場合は1を返す
            assert get_next_adr_number() == 1, "ファイルなしの場合に1を返さない"

            # 指定された番号でADRファイルを作成
            for num in numbers:
                filename = f"{num:03d}-test-adr.md"
                (tmp_path / filename).write_text(f"# ADR-{num:03d}", encoding="utf-8")

            # get_next_adr_number()が最大番号+1を返すことを確認
            expected = max(numbers) + 1
            actual = get_next_adr_number()
            assert actual == expected, f"期待値: {expected}, 実際: {actual}"
