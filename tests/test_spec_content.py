"""Spec_JSONのコンテンツユニットテスト.

specs/smartphone-guide.json の内容が要件を満たしているか検証する。
"""

import json
from pathlib import Path

import pytest

SPEC_PATH = Path(__file__).parent.parent / "specs" / "smartphone-guide.json"


@pytest.fixture
def spec_data():
    """smartphone-guide.json を読み込んで返すフィクスチャ."""
    with open(SPEC_PATH, encoding="utf-8") as f:
        return json.load(f)


@pytest.fixture
def all_body_text(spec_data):
    """全スライドのbodyテキストを結合して返すフィクスチャ."""
    texts = []
    for slide in spec_data["slides"]:
        body = slide.get("body")
        if isinstance(body, list):
            texts.extend(body)
        elif isinstance(body, str):
            texts.append(body)
    return "\n".join(texts)


class TestGestureContent:
    """ジェスチャーコンテンツの存在確認（要件4.1-4.3）."""

    def test_touch_gesture_keywords(self, all_body_text):
        """タッチジェスチャーのキーワードが含まれること（要件4.1）."""
        gesture_keywords = ["タップ", "長押し", "スワイプ", "スクロール", "ピンチ"]
        for keyword in gesture_keywords:
            assert keyword in all_body_text, (
                f"ジェスチャーキーワード「{keyword}」がSpec_JSONに含まれていません"
            )

    def test_navigation_keywords(self, all_body_text):
        """ナビゲーション操作のキーワードが含まれること（要件4.2）."""
        nav_keywords = ["戻る", "ホーム"]
        for keyword in nav_keywords:
            assert keyword in all_body_text, (
                f"ナビゲーションキーワード「{keyword}」がSpec_JSONに含まれていません"
            )

    def test_screen_settings_keywords(self, all_body_text):
        """画面設定のキーワードが含まれること（要件4.3）."""
        settings_keywords = ["明るさ", "文字サイズ"]
        for keyword in settings_keywords:
            assert keyword in all_body_text, (
                f"画面設定キーワード「{keyword}」がSpec_JSONに含まれていません"
            )


class TestBlankSlideNotes:
    """blankスライドのnotesフィールド存在確認（要件4.5）."""

    def test_all_blank_slides_have_notes(self, spec_data):
        """全てのblankスライドにnotesフィールドが存在し空でないこと."""
        blank_slides = [
            (i, slide)
            for i, slide in enumerate(spec_data["slides"])
            if slide.get("layout") == "blank"
        ]
        assert len(blank_slides) > 0, "blankスライドが1つも存在しません"

        for idx, slide in blank_slides:
            notes = slide.get("notes")
            assert notes is not None, (
                f"スライド{idx}（blank）にnotesフィールドがありません"
            )
            assert notes.strip() != "", (
                f"スライド{idx}（blank）のnotesフィールドが空です"
            )


class TestSafetyWarningEmoji:
    """安全警告の⚠️絵文字確認（要件6.5）."""

    def test_safety_section_uses_warning_emoji(self, spec_data):
        """安全セクション内の警告に⚠️絵文字が使用されていること."""
        in_safety_section = False
        safety_warnings_found = False

        for slide in spec_data["slides"]:
            # 安心のルールセクションの開始を検出
            if slide.get("layout") == "section" and "安心" in slide.get("title", ""):
                in_safety_section = True
                continue

            # 次のセクションで安全セクション終了
            if in_safety_section and slide.get("layout") == "section":
                break

            # 安全セクション内のcontentスライドを検証
            if in_safety_section and slide.get("layout") == "content":
                body = slide.get("body", [])
                if isinstance(body, list):
                    warning_items = [
                        item for item in body if "⚠️" in item
                    ]
                    if warning_items:
                        safety_warnings_found = True

        assert safety_warnings_found, (
            "安全セクション内に⚠️絵文字を使用した警告が見つかりません"
        )


class TestClosingSlide:
    """締めくくりスライドの励ましメッセージ確認（要件8.4）."""

    def test_last_slide_has_encouraging_message(self, spec_data):
        """最後のスライドに励ましメッセージが含まれること."""
        last_slide = spec_data["slides"][-1]

        # 最後のスライドのbodyまたはtitleに励ましの表現が含まれるか確認
        slide_text = ""
        if last_slide.get("title"):
            slide_text += last_slide["title"]
        body = last_slide.get("body")
        if isinstance(body, str):
            slide_text += body
        elif isinstance(body, list):
            slide_text += "".join(body)

        # 励ましメッセージのキーワード（いずれかが含まれればOK）
        encouraging_keywords = [
            "大丈夫",
            "おつかれ",
            "お疲れ",
            "がんばり",
            "頑張り",
            "気軽に",
            "いつでも",
            "できる",
            "応援",
        ]
        has_encouragement = any(kw in slide_text for kw in encouraging_keywords)
        assert has_encouragement, (
            f"最後のスライドに励ましメッセージが含まれていません。"
            f"テキスト: {slide_text[:100]}"
        )
