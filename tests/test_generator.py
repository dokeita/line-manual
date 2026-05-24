"""PPTX生成のプロパティテストとユニットテスト."""

import tempfile
import pytest
from hypothesis import given, settings, assume, HealthCheck
from hypothesis import strategies as st
from pptx import Presentation
from pathlib import Path

from src.generator import create_presentation


# --- Hypothesis Strategies ---

# 日本語テキスト用の文字セット
jp_text = st.text(
    alphabet=st.characters(
        whitelist_categories=("L", "N", "P", "S"),
        whitelist_characters="あいうえおかきくけこさしすせそたちつてとなにぬねのはひふへほまみむめもやゆよらりるれろわをん",
    ),
    min_size=1,
    max_size=50,
)

# body用のリスト戦略（1〜7項目）
body_list_strategy = st.lists(jp_text, min_size=1, max_size=7)

# body用の文字列戦略
body_str_strategy = jp_text

# contentスライドデータ生成（bodyがリスト）
content_slide_with_list_body = st.fixed_dictionaries({
    "layout": st.just("content"),
    "title": jp_text,
    "body": body_list_strategy,
})

# contentスライドデータ生成（bodyが文字列）
content_slide_with_str_body = st.fixed_dictionaries({
    "layout": st.just("content"),
    "title": jp_text,
    "body": body_str_strategy,
})

# Design_Config戦略
design_strategy = st.fixed_dictionaries({
    "font_name": st.sampled_from(["Meiryo", "MS Gothic", "Yu Gothic", "Arial", "Hiragino Sans"]),
    "title_size": st.integers(min_value=18, max_value=72),
    "body_size": st.integers(min_value=12, max_value=48),
})

# notes付きスライドデータ生成
slide_with_notes = st.fixed_dictionaries({
    "layout": st.just("content"),
    "title": jp_text,
    "body": body_list_strategy,
    "notes": jp_text,
})


# --- Property 6: PPTX生成の入出力保存（body内容） ---

@pytest.mark.property
@given(slides=st.lists(content_slide_with_list_body, min_size=1, max_size=5))
@settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
def test_property6_body_list_content_preserved(slides, tmp_path):
    """Property 6: bodyがリストの場合、PPTX内のテキストが入力と一致する。

    **Validates: Requirements 9.3, 9.4**
    """
    with tempfile.NamedTemporaryFile(suffix=".pptx", dir=tmp_path, delete=False) as f:
        output_path = f.name
    create_presentation(slides, output_path)

    prs = Presentation(output_path)
    assert len(prs.slides) == len(slides)

    for slide, input_data in zip(prs.slides, slides):
        # contentスライドのbodyはplaceholders[1]に格納される
        if len(slide.placeholders) > 1:
            tf = slide.placeholders[1].text_frame
            actual_lines = [para.text for para in tf.paragraphs]
            expected_lines = input_data["body"]
            assert actual_lines == expected_lines


@pytest.mark.property
@given(slides=st.lists(content_slide_with_str_body, min_size=1, max_size=5))
@settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
def test_property6_body_str_content_preserved(slides, tmp_path):
    """Property 6: bodyが文字列の場合、PPTX内のテキストが入力と一致する。

    **Validates: Requirements 9.3, 9.4**
    """
    with tempfile.NamedTemporaryFile(suffix=".pptx", dir=tmp_path, delete=False) as f:
        output_path = f.name
    create_presentation(slides, output_path)

    prs = Presentation(output_path)
    assert len(prs.slides) == len(slides)

    for slide, input_data in zip(prs.slides, slides):
        if len(slide.placeholders) > 1:
            tf = slide.placeholders[1].text_frame
            actual_text = tf.paragraphs[0].text
            assert actual_text == input_data["body"]


# --- Property 7: PPTX生成のデザイン設定適用 ---

@pytest.mark.property
@given(design=design_strategy)
@settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
def test_property7_design_config_applied(design, tmp_path):
    """Property 7: Design_Configのフォント名・サイズが全スライドに適用される。

    **Validates: Requirements 9.2**
    """
    slides_data = [
        {"layout": "content", "title": "テスト", "body": ["項目1", "項目2"]},
    ]
    with tempfile.NamedTemporaryFile(suffix=".pptx", dir=tmp_path, delete=False) as f:
        output_path = f.name
    create_presentation(slides_data, output_path, design)

    prs = Presentation(output_path)
    from pptx.util import Pt

    for slide in prs.slides:
        # タイトルのフォント確認
        if slide.shapes.title:
            tf = slide.shapes.title.text_frame
            for para in tf.paragraphs:
                for run in para.runs:
                    if run.font.name is not None:
                        assert run.font.name == design["font_name"]
                    if run.font.size is not None:
                        assert run.font.size == Pt(design["title_size"])

        # bodyのフォント確認
        if len(slide.placeholders) > 1:
            tf = slide.placeholders[1].text_frame
            for para in tf.paragraphs:
                if para.font.name is not None:
                    assert para.font.name == design["font_name"]
                if para.font.size is not None:
                    assert para.font.size == Pt(design["body_size"])


# --- Property 8: スピーカーノートの保存 ---

@pytest.mark.property
@given(slides=st.lists(slide_with_notes, min_size=1, max_size=5))
@settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
def test_property8_notes_preserved(slides, tmp_path):
    """Property 8: notesフィールドの内容がPPTXのノートに保存される。

    **Validates: Requirements 9.5, 9.6**
    """
    with tempfile.NamedTemporaryFile(suffix=".pptx", dir=tmp_path, delete=False) as f:
        output_path = f.name
    create_presentation(slides, output_path)

    prs = Presentation(output_path)
    assert len(prs.slides) == len(slides)

    for slide, input_data in zip(prs.slides, slides):
        notes_text = slide.notes_slide.notes_text_frame.text
        assert input_data["notes"] in notes_text


# --- Task 6.4: PPTX生成のユニットテスト ---

class TestPptxGeneration:
    """PPTX生成のユニットテスト."""

    def test_valid_pptx_output(self, tmp_path):
        """有効なPPTXファイルが出力されることを確認する。

        **Validates: Requirements 9.1**
        """
        slides_data = [
            {"layout": "title", "title": "テストタイトル", "body": "サブタイトル"},
            {"layout": "content", "title": "内容", "body": ["項目1", "項目2"]},
        ]
        output_path = str(tmp_path / "output.pptx")
        result = create_presentation(slides_data, output_path)

        # ファイルが存在する
        assert Path(result).exists()
        # python-pptxで開ける（有効なPPTXファイル）
        prs = Presentation(result)
        assert len(prs.slides) == 2

    def test_pptx_file_in_subdirectory(self, tmp_path):
        """サブディレクトリへの出力が正常に動作することを確認する。

        **Validates: Requirements 9.1**
        """
        slides_data = [
            {"layout": "title", "title": "テスト", "body": "テスト"},
        ]
        output_path = str(tmp_path / "sub" / "dir" / "output.pptx")
        result = create_presentation(slides_data, output_path)

        assert Path(result).exists()
        prs = Presentation(result)
        assert len(prs.slides) == 1

    def test_design_config_font_name(self, tmp_path):
        """Design_Configのfont_nameが適用されることを確認する。

        **Validates: Requirements 9.2**
        """
        slides_data = [
            {"layout": "content", "title": "テスト", "body": ["項目1"]},
        ]
        design = {"font_name": "Meiryo", "title_size": 32, "body_size": 18}
        output_path = str(tmp_path / "font_test.pptx")
        create_presentation(slides_data, output_path, design)

        prs = Presentation(output_path)
        slide = prs.slides[0]

        # タイトルのフォント名確認
        tf = slide.shapes.title.text_frame
        for para in tf.paragraphs:
            for run in para.runs:
                assert run.font.name == "Meiryo"

    def test_design_config_title_size(self, tmp_path):
        """Design_Configのtitle_sizeが適用されることを確認する。

        **Validates: Requirements 9.2**
        """
        from pptx.util import Pt

        slides_data = [
            {"layout": "content", "title": "テスト", "body": ["項目1"]},
        ]
        design = {"font_name": "Meiryo", "title_size": 40, "body_size": 20}
        output_path = str(tmp_path / "size_test.pptx")
        create_presentation(slides_data, output_path, design)

        prs = Presentation(output_path)
        slide = prs.slides[0]

        tf = slide.shapes.title.text_frame
        for para in tf.paragraphs:
            for run in para.runs:
                assert run.font.size == Pt(40)

    def test_design_config_body_size(self, tmp_path):
        """Design_Configのbody_sizeが適用されることを確認する。

        **Validates: Requirements 9.2**
        """
        from pptx.util import Pt

        slides_data = [
            {"layout": "content", "title": "テスト", "body": ["項目1", "項目2"]},
        ]
        design = {"font_name": "Meiryo", "title_size": 32, "body_size": 24}
        output_path = str(tmp_path / "body_size_test.pptx")
        create_presentation(slides_data, output_path, design)

        prs = Presentation(output_path)
        slide = prs.slides[0]

        tf = slide.placeholders[1].text_frame
        for para in tf.paragraphs:
            if para.font.size is not None:
                assert para.font.size == Pt(24)
