"""統合テスト - バリデーション→生成の一連のフローを検証."""

import json
from pathlib import Path

import pytest

from src.validator import validate_spec
from src.workflow import generate_from_spec


class TestFullFlowIntegration:
    """バリデーション→生成の一連のフローが正常に動作することを確認.

    Requirements: 9.1, 1.1
    """

    def test_validate_and_generate_from_spec(self, tmp_path, monkeypatch):
        """Spec_JSONの読み込み→バリデーション→PPTX生成の一連のフローが正常に動作すること."""
        # Spec_JSONを読み込み
        spec_file = Path("specs/smartphone-guide.json")
        assert spec_file.exists(), "specs/smartphone-guide.json が存在しません"

        spec = json.loads(spec_file.read_text(encoding="utf-8"))

        # バリデーション実行
        result = validate_spec(spec)
        assert result.is_valid, f"バリデーションエラー: {result.errors}"

        # 出力先をtmp_pathに変更したSpec_JSONを作成
        spec["output"] = str(tmp_path / "スマホガイド.pptx")
        temp_spec_path = tmp_path / "smartphone-guide.json"
        temp_spec_path.write_text(json.dumps(spec, ensure_ascii=False), encoding="utf-8")

        # PPTX生成
        output_path = generate_from_spec(str(temp_spec_path))

        # 出力ファイルの検証
        output_file = Path(output_path)
        assert output_file.exists(), f"PPTXファイルが生成されていません: {output_path}"
        assert output_file.suffix == ".pptx", "出力ファイルの拡張子が.pptxではありません"
        assert output_file.stat().st_size > 0, "PPTXファイルが空です"

    def test_generated_pptx_is_valid(self, tmp_path):
        """生成されたPPTXファイルがpython-pptxで読み込み可能な有効なファイルであること."""
        from pptx import Presentation

        # Spec_JSONを読み込み、出力先を変更
        spec_file = Path("specs/smartphone-guide.json")
        spec = json.loads(spec_file.read_text(encoding="utf-8"))
        spec["output"] = str(tmp_path / "スマホガイド.pptx")
        temp_spec_path = tmp_path / "smartphone-guide.json"
        temp_spec_path.write_text(json.dumps(spec, ensure_ascii=False), encoding="utf-8")

        # 生成
        output_path = generate_from_spec(str(temp_spec_path))

        # python-pptxで読み込めることを確認
        prs = Presentation(output_path)
        assert len(prs.slides) > 0, "スライドが1枚も生成されていません"

        # スライド数がSpec_JSONのslides数と一致
        assert len(prs.slides) == len(spec["slides"]), (
            f"スライド数が一致しません（期待: {len(spec['slides'])}, 実際: {len(prs.slides)}）"
        )


class TestInvalidSpecValidation:
    """無効なSpec_JSONでバリデーションエラーが正しく報告されることを確認."""

    def test_missing_required_sections(self):
        """必須セクションが欠落している場合にエラーが報告されること."""
        invalid_spec = {
            "output": "output/test.pptx",
            "design": {"font_name": "Meiryo", "title_size": 32, "body_size": 18},
            "slides": [
                {"layout": "title", "title": "テスト", "body": "テスト用"},
                {"layout": "content", "title": "内容", "body": ["項目1"]},
            ],
        }

        result = validate_spec(invalid_spec)

        assert not result.is_valid, "必須セクション欠落時にバリデーションが通ってしまった"
        # 安心・困った・ハンズオンの3セクションが欠落
        assert any("安心" in e for e in result.errors), "「安心」セクション欠落エラーがない"
        assert any("困った" in e for e in result.errors), "「困った」セクション欠落エラーがない"
        assert any("ハンズオン" in e or "練習" in e for e in result.errors), (
            "「ハンズオン/練習」セクション欠落エラーがない"
        )

    def test_body_exceeds_seven_items(self):
        """箇条書きが7項目を超える場合にエラーが報告されること."""
        invalid_spec = {
            "output": "output/test.pptx",
            "design": {"font_name": "Meiryo", "title_size": 32, "body_size": 18},
            "slides": [
                {"layout": "title", "title": "テスト", "body": "テスト用"},
                {"layout": "section", "title": "安心のルール"},
                {"layout": "content", "title": "多すぎる項目", "body": [
                    "項目1", "項目2", "項目3", "項目4",
                    "項目5", "項目6", "項目7", "項目8",
                ]},
                {"layout": "section", "title": "スマホの基本操作"},
                {"layout": "section", "title": "アプリの基本操作"},
                {"layout": "section", "title": "困ったとき"},
                {"layout": "section", "title": "ハンズオン練習"},
            ],
        }

        result = validate_spec(invalid_spec)

        assert not result.is_valid, "8項目のbodyでバリデーションが通ってしまった"
        assert any("箇条書き" in e or "多すぎ" in e for e in result.errors), (
            "箇条書き項目数超過のエラーがない"
        )

    def test_invalid_design_config(self):
        """デザイン設定が基準未満の場合にエラーが報告されること."""
        invalid_spec = {
            "output": "output/test.pptx",
            "design": {"font_name": "Gothic", "title_size": 24, "body_size": 12},
            "slides": [
                {"layout": "title", "title": "テスト", "body": "テスト用"},
                {"layout": "section", "title": "安心のルール"},
                {"layout": "section", "title": "スマホの基本操作"},
                {"layout": "section", "title": "アプリの基本操作"},
                {"layout": "section", "title": "困ったとき"},
                {"layout": "section", "title": "ハンズオン練習"},
            ],
        }

        result = validate_spec(invalid_spec)

        assert not result.is_valid, "不正なデザイン設定でバリデーションが通ってしまった"
        assert any("本文フォントサイズ" in e for e in result.errors), (
            "本文フォントサイズエラーがない"
        )
        assert any("タイトルフォントサイズ" in e for e in result.errors), (
            "タイトルフォントサイズエラーがない"
        )
        assert any("フォント名" in e for e in result.errors), "フォント名エラーがない"

    def test_multiple_errors_collected(self):
        """複数のエラーが一括で収集・報告されること."""
        invalid_spec = {
            "output": "output/test.pptx",
            "design": {"font_name": "Gothic", "title_size": 20, "body_size": 10},
            "slides": [
                # タイトルスライドなし（最初がcontent）
                {"layout": "content", "title": "内容", "body": [
                    "1", "2", "3", "4", "5", "6", "7", "8",
                ]},
            ],
        }

        result = validate_spec(invalid_spec)

        assert not result.is_valid
        # 複数のエラーが収集されていること（最初のエラーで中断していない）
        assert len(result.errors) >= 3, (
            f"エラーが十分に収集されていません（{len(result.errors)}件のみ）"
        )
