"""共通フィクスチャとテスト設定."""

import pytest


@pytest.fixture
def valid_design():
    """有効なDesign_Configを返すフィクスチャ."""
    return {
        "font_name": "Meiryo",
        "title_size": 32,
        "body_size": 18,
    }


@pytest.fixture
def valid_spec(valid_design):
    """最小限の有効なSpec_JSONを返すフィクスチャ."""
    return {
        "output": "output/test.pptx",
        "design": valid_design,
        "slides": [
            {"layout": "title", "title": "テスト", "body": "テスト用"},
            {"layout": "section", "title": "安心のルール"},
            {"layout": "content", "title": "安心", "body": ["項目1"]},
            {"layout": "section", "title": "スマホの基本操作"},
            {"layout": "content", "title": "基本操作", "body": ["項目1"]},
            {"layout": "section", "title": "アプリの基本操作"},
            {"layout": "content", "title": "アプリ", "body": ["項目1"]},
            {"layout": "section", "title": "困ったとき"},
            {"layout": "content", "title": "トラブル", "body": ["項目1"]},
            {"layout": "section", "title": "ハンズオン練習"},
            {"layout": "content", "title": "練習", "body": ["□ 項目1"]},
        ],
    }
