"""バリデーターのプロパティベーステスト."""

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from src.validator import validate_spec


# 正しいセクション順序
CANONICAL_SECTIONS = [
    "安心のルール",
    "スマホの基本操作",
    "アプリの基本操作",
    "困ったとき",
    "ハンズオン練習",
]


def _build_spec_from_sections(sections: list[str]) -> dict:
    """セクションリストから有効なSpec_JSONを構築する.

    タイトルスライドと各セクション（section + content）を含む最小限のspecを生成する。
    """
    slides = [
        {"layout": "title", "title": "テスト", "body": "テスト用"},
    ]
    for section_title in sections:
        slides.append({"layout": "section", "title": section_title})
        slides.append({"layout": "content", "title": section_title, "body": ["項目1"]})
    return {
        "output": "output/test.pptx",
        "design": {
            "font_name": "Meiryo",
            "title_size": 32,
            "body_size": 18,
        },
        "slides": slides,
    }


@pytest.mark.property
@given(section_order=st.permutations(list(range(5))))
@settings(max_examples=200)
def test_property_1_section_order_consistency(section_order: list[int]):
    """Property 1: セクション順序の整合性.

    任意のセクション順列に対して:
    - 正規の順序（安心のルール → 基本操作 → アプリの基本操作 → 困ったとき → ハンズオン）
      の場合はバリデーションが通過する
    - 「基本操作」が「アプリ」より後に配置される順列では BASIC_BEFORE_APP エラーが発生する

    **Validates: Requirements 1.1, 1.4, 6.1, 8.1**
    """
    # 順列に基づいてセクションを並べ替え
    permuted_sections = [CANONICAL_SECTIONS[i] for i in section_order]
    spec = _build_spec_from_sections(permuted_sections)
    result = validate_spec(spec)

    # 「基本操作」(アプリを含まない) と「アプリ」のインデックスを取得
    basic_idx = None
    app_idx = None
    for idx, title in enumerate(permuted_sections):
        if "基本操作" in title and "アプリ" not in title:
            if basic_idx is None:
                basic_idx = idx
        if "アプリ" in title:
            if app_idx is None:
                app_idx = idx

    if basic_idx is not None and app_idx is not None and basic_idx >= app_idx:
        # 基本操作がアプリより後 → BASIC_BEFORE_APP エラーが発生すべき
        assert not result.is_valid, (
            f"基本操作(idx={basic_idx})がアプリ(idx={app_idx})より後なのに"
            f"バリデーションが通過しました: {permuted_sections}"
        )
        # エラーメッセージに該当する内容が含まれることを確認
        error_text = " ".join(result.errors)
        assert "基本操作" in error_text or "アプリ" in error_text, (
            f"BASIC_BEFORE_APP関連のエラーメッセージが見つかりません: {result.errors}"
        )
    else:
        # 正規の順序（基本操作がアプリより前）→ セクション順序関連のエラーなし
        # 他のバリデーションルール（必須セクション存在等）はすべて満たされているはず
        assert result.is_valid, (
            f"正しい順序なのにバリデーションが失敗しました: "
            f"{permuted_sections}, errors={result.errors}"
        )


@pytest.mark.property
@given(num_items=st.integers(min_value=1, max_value=20))
@settings(max_examples=200)
def test_property_2_bullet_item_count_limit(num_items: int):
    """Property 2: 箇条書き項目数の上限.

    任意のcontentレイアウトのスライドにおいて:
    - body配列の要素数が7を超える場合、バリデーターはそのSpec_JSONを拒否する
    - body配列の要素数が7以下の場合、箇条書き項目数に関するエラーは発生しない

    **Validates: Requirements 2.3**
    """
    # ランダムな数の箇条書き項目を生成
    body_items = [f"項目{i + 1}" for i in range(num_items)]

    # 有効なspecを構築（箇条書き項目数以外は全て正しい）
    spec = {
        "output": "output/test.pptx",
        "design": {
            "font_name": "Meiryo",
            "title_size": 32,
            "body_size": 18,
        },
        "slides": [
            {"layout": "title", "title": "テスト", "body": "テスト用"},
            {"layout": "section", "title": "安心のルール"},
            {"layout": "content", "title": "安心", "body": ["項目1"]},
            {"layout": "section", "title": "スマホの基本操作"},
            {"layout": "content", "title": "基本操作", "body": body_items},
            {"layout": "section", "title": "アプリの基本操作"},
            {"layout": "content", "title": "アプリ", "body": ["項目1"]},
            {"layout": "section", "title": "困ったとき"},
            {"layout": "content", "title": "トラブル", "body": ["項目1"]},
            {"layout": "section", "title": "ハンズオン練習"},
            {"layout": "content", "title": "練習", "body": ["□ 項目1"]},
        ],
    }

    result = validate_spec(spec)

    if num_items > 7:
        # 7項目超 → MAX_BULLET_ITEMS エラーが発生すべき
        assert not result.is_valid, (
            f"箇条書きが{num_items}項目あるのにバリデーションが通過しました"
        )
        error_text = " ".join(result.errors)
        assert "箇条書き" in error_text or "項目" in error_text, (
            f"箇条書き項目数に関するエラーメッセージが見つかりません: {result.errors}"
        )
    else:
        # 7項目以下 → 箇条書き項目数に関するエラーは発生しない
        error_text = " ".join(result.errors)
        assert "箇条書き" not in error_text and "多すぎます" not in error_text, (
            f"箇条書きが{num_items}項目（上限以下）なのに"
            f"箇条書き関連のエラーが発生しました: {result.errors}"
        )


@pytest.mark.property
@given(
    body_size=st.integers(min_value=1, max_value=50),
    title_size=st.integers(min_value=1, max_value=80),
)
@settings(max_examples=200)
def test_property_3_design_min_size_validation(body_size: int, title_size: int):
    """Property 3: デザイン設定の下限値検証.

    任意のDesign_Configに対して:
    - body_sizeが18未満の場合、バリデーターはそのSpec_JSONを拒否する（本文フォントサイズエラー）
    - title_sizeが32未満の場合、バリデーターはそのSpec_JSONを拒否する（タイトルフォントサイズエラー）
    - 両方が基準値以上の場合、デザイン設定に関するエラーは発生しない

    **Validates: Requirements 3.1, 3.2**
    """
    # 有効なspecを構築（デザイン設定以外は全て正しい）
    spec = {
        "output": "output/test.pptx",
        "design": {
            "font_name": "Meiryo",
            "title_size": title_size,
            "body_size": body_size,
        },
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

    result = validate_spec(spec)
    error_text = " ".join(result.errors)

    if body_size < 18:
        # body_size基準未満 → 本文フォントサイズエラーが発生すべき
        assert not result.is_valid, (
            f"body_size={body_size}（基準18未満）なのにバリデーションが通過しました"
        )
        assert "本文フォントサイズ" in error_text or "body_size" in error_text, (
            f"body_sizeに関するエラーメッセージが見つかりません: {result.errors}"
        )

    if title_size < 32:
        # title_size基準未満 → タイトルフォントサイズエラーが発生すべき
        assert not result.is_valid, (
            f"title_size={title_size}（基準32未満）なのにバリデーションが通過しました"
        )
        assert "タイトルフォントサイズ" in error_text or "title_size" in error_text, (
            f"title_sizeに関するエラーメッセージが見つかりません: {result.errors}"
        )

    if body_size >= 18 and title_size >= 32:
        # 両方基準値以上 → デザイン設定に関するエラーは発生しない
        assert "フォントサイズ" not in error_text, (
            f"body_size={body_size}, title_size={title_size}（両方基準以上）なのに"
            f"フォントサイズ関連のエラーが発生しました: {result.errors}"
        )
        assert result.is_valid, (
            f"body_size={body_size}, title_size={title_size}（両方基準以上）なのに"
            f"バリデーションが失敗しました: {result.errors}"
        )


@pytest.mark.property
@given(
    items_with_arrow=st.lists(
        st.text(min_size=1, max_size=30).map(lambda t: t.replace("→", "") + " → 完了"),
        min_size=1,
        max_size=5,
    ),
    items_without_arrow=st.lists(
        st.text(
            alphabet=st.characters(blacklist_characters="→"),
            min_size=1,
            max_size=30,
        ),
        min_size=1,
        max_size=5,
    ),
)
@settings(max_examples=200)
def test_property_4_troubleshoot_arrow_notation(
    items_with_arrow: list[str], items_without_arrow: list[str]
):
    """Property 4: トラブルシューティング手順の矢印記法.

    任意のトラブルシューティングセクション内のcontentスライドにおいて、
    操作手順を示すbody要素には「→」が含まれること。
    - 「→」を含むbody要素のみの場合、矢印関連の警告は発生しない
    - 「→」を含まないbody要素がある場合、矢印関連の警告が発生する

    **Validates: Requirements 7.2**
    """
    # 「→」を含むアイテムのみでspecを構築
    spec_with_arrows = {
        "output": "output/test.pptx",
        "design": {
            "font_name": "Meiryo",
            "title_size": 32,
            "body_size": 18,
        },
        "slides": [
            {"layout": "title", "title": "テスト", "body": "テスト用"},
            {"layout": "section", "title": "安心のルール"},
            {"layout": "content", "title": "安心", "body": ["項目1"]},
            {"layout": "section", "title": "スマホの基本操作"},
            {"layout": "content", "title": "基本操作", "body": ["項目1"]},
            {"layout": "section", "title": "アプリの基本操作"},
            {"layout": "content", "title": "アプリ", "body": ["項目1"]},
            {"layout": "section", "title": "困ったとき"},
            {"layout": "content", "title": "トラブル", "body": items_with_arrow},
            {"layout": "section", "title": "ハンズオン練習"},
            {"layout": "content", "title": "練習", "body": ["□ 項目1"]},
        ],
    }

    result_with_arrows = validate_spec(spec_with_arrows)

    # 「→」を含むアイテムのみ → 矢印関連の警告は発生しない
    arrow_warnings = [w for w in result_with_arrows.warnings if "→" in w]
    assert len(arrow_warnings) == 0, (
        f"全てのbody要素に「→」が含まれているのに矢印関連の警告が発生しました: "
        f"{arrow_warnings}"
    )

    # 「→」を含まないアイテムでspecを構築
    spec_without_arrows = {
        "output": "output/test.pptx",
        "design": {
            "font_name": "Meiryo",
            "title_size": 32,
            "body_size": 18,
        },
        "slides": [
            {"layout": "title", "title": "テスト", "body": "テスト用"},
            {"layout": "section", "title": "安心のルール"},
            {"layout": "content", "title": "安心", "body": ["項目1"]},
            {"layout": "section", "title": "スマホの基本操作"},
            {"layout": "content", "title": "基本操作", "body": ["項目1"]},
            {"layout": "section", "title": "アプリの基本操作"},
            {"layout": "content", "title": "アプリ", "body": ["項目1"]},
            {"layout": "section", "title": "困ったとき"},
            {"layout": "content", "title": "トラブル", "body": items_without_arrow},
            {"layout": "section", "title": "ハンズオン練習"},
            {"layout": "content", "title": "練習", "body": ["□ 項目1"]},
        ],
    }

    result_without_arrows = validate_spec(spec_without_arrows)

    # 「→」を含まないアイテム → 矢印関連の警告が発生すべき
    arrow_warnings_missing = [w for w in result_without_arrows.warnings if "→" in w]
    assert len(arrow_warnings_missing) == len(items_without_arrow), (
        f"「→」を含まないbody要素が{len(items_without_arrow)}個あるのに"
        f"矢印関連の警告が{len(arrow_warnings_missing)}個しか発生しませんでした: "
        f"items={items_without_arrow}, warnings={result_without_arrows.warnings}"
    )


@pytest.mark.property
@given(
    items_with_checkbox=st.lists(
        st.text(min_size=1, max_size=30).map(lambda t: "□ " + t.replace("□", "")),
        min_size=1,
        max_size=5,
    ),
    items_without_checkbox=st.lists(
        st.text(
            alphabet=st.characters(blacklist_characters="□"),
            min_size=1,
            max_size=30,
        ),
        min_size=1,
        max_size=5,
    ),
)
@settings(max_examples=200)
def test_property_5_handson_checklist_format(
    items_with_checkbox: list[str], items_without_checkbox: list[str]
):
    """Property 5: ハンズオン練習項目のチェックリスト形式.

    任意のハンズオンセクション内の練習項目スライドにおいて、
    body配列の各練習項目は「□」で始まること。
    - 「□」で始まるbody要素のみの場合、チェックリスト関連の警告は発生しない
    - 「□」で始まらないbody要素がある場合、チェックリスト関連の警告が発生する

    **Validates: Requirements 8.2**
    """
    # 「□」で始まるアイテムのみでspecを構築
    spec_with_checkbox = {
        "output": "output/test.pptx",
        "design": {
            "font_name": "Meiryo",
            "title_size": 32,
            "body_size": 18,
        },
        "slides": [
            {"layout": "title", "title": "テスト", "body": "テスト用"},
            {"layout": "section", "title": "安心のルール"},
            {"layout": "content", "title": "安心", "body": ["項目1"]},
            {"layout": "section", "title": "スマホの基本操作"},
            {"layout": "content", "title": "基本操作", "body": ["項目1"]},
            {"layout": "section", "title": "アプリの基本操作"},
            {"layout": "content", "title": "アプリ", "body": ["項目1"]},
            {"layout": "section", "title": "困ったとき"},
            {"layout": "content", "title": "トラブル", "body": ["手順 → 完了"]},
            {"layout": "section", "title": "ハンズオン練習"},
            {"layout": "content", "title": "練習", "body": items_with_checkbox},
        ],
    }

    result_with_checkbox = validate_spec(spec_with_checkbox)

    # 「□」で始まるアイテムのみ → チェックリスト関連の警告は発生しない
    checkbox_warnings = [w for w in result_with_checkbox.warnings if "□" in w]
    assert len(checkbox_warnings) == 0, (
        f"全てのbody要素が「□」で始まっているのにチェックリスト関連の警告が発生しました: "
        f"{checkbox_warnings}"
    )

    # 「□」で始まらないアイテムでspecを構築
    spec_without_checkbox = {
        "output": "output/test.pptx",
        "design": {
            "font_name": "Meiryo",
            "title_size": 32,
            "body_size": 18,
        },
        "slides": [
            {"layout": "title", "title": "テスト", "body": "テスト用"},
            {"layout": "section", "title": "安心のルール"},
            {"layout": "content", "title": "安心", "body": ["項目1"]},
            {"layout": "section", "title": "スマホの基本操作"},
            {"layout": "content", "title": "基本操作", "body": ["項目1"]},
            {"layout": "section", "title": "アプリの基本操作"},
            {"layout": "content", "title": "アプリ", "body": ["項目1"]},
            {"layout": "section", "title": "困ったとき"},
            {"layout": "content", "title": "トラブル", "body": ["手順 → 完了"]},
            {"layout": "section", "title": "ハンズオン練習"},
            {"layout": "content", "title": "練習", "body": items_without_checkbox},
        ],
    }

    result_without_checkbox = validate_spec(spec_without_checkbox)

    # 「□」で始まらないアイテム → チェックリスト関連の警告が発生すべき
    checkbox_warnings_missing = [w for w in result_without_checkbox.warnings if "□" in w]
    assert len(checkbox_warnings_missing) == len(items_without_checkbox), (
        f"「□」で始まらないbody要素が{len(items_without_checkbox)}個あるのに"
        f"チェックリスト関連の警告が{len(checkbox_warnings_missing)}個しか発生しませんでした: "
        f"items={items_without_checkbox}, warnings={result_without_checkbox.warnings}"
    )


# ============================================================
# ユニットテスト（具体例ベース）
# ============================================================


class TestTitleSlideExists:
    """タイトルスライド存在チェック（要件1.2）."""

    def test_missing_title_slide_causes_error(self, valid_spec):
        """タイトルスライドがない場合、バリデーションエラーが発生する."""
        # タイトルスライドを除去（先頭のlayout=="title"を別のレイアウトに変更）
        valid_spec["slides"][0] = {
            "layout": "content",
            "title": "テスト",
            "body": ["項目1"],
        }
        result = validate_spec(valid_spec)
        assert not result.is_valid
        error_text = " ".join(result.errors)
        assert "タイトルスライド" in error_text

    def test_valid_spec_has_title_slide(self, valid_spec):
        """有効なspecにはタイトルスライドがあり、エラーが発生しない."""
        result = validate_spec(valid_spec)
        assert result.is_valid
        error_text = " ".join(result.errors)
        assert "タイトルスライド" not in error_text


class TestSectionSlideExists:
    """セクション区切り存在チェック（要件1.3）."""

    def test_section_slides_exist_in_valid_spec(self, valid_spec):
        """有効なspecにはlayout=="section"のスライドが存在する."""
        section_slides = [
            s for s in valid_spec["slides"] if s.get("layout") == "section"
        ]
        assert len(section_slides) > 0, "valid_specにsectionスライドが含まれていない"
        result = validate_spec(valid_spec)
        assert result.is_valid

    def test_section_slides_separate_major_topics(self, valid_spec):
        """セクションスライドが主要トピックを区切っている."""
        section_titles = [
            s["title"] for s in valid_spec["slides"] if s.get("layout") == "section"
        ]
        # 必須セクションが含まれていることを確認
        assert any("安心" in t for t in section_titles)
        assert any("基本操作" in t for t in section_titles)
        assert any("アプリ" in t for t in section_titles)
        assert any("困った" in t for t in section_titles)
        assert any("ハンズオン" in t or "練習" in t for t in section_titles)


class TestFontNameValidation:
    """フォント名チェック（要件3.3）."""

    def test_wrong_font_name_causes_error(self, valid_spec):
        """不正なフォント名の場合、バリデーションエラーが発生する."""
        valid_spec["design"]["font_name"] = "Gothic"
        result = validate_spec(valid_spec)
        assert not result.is_valid
        error_text = " ".join(result.errors)
        assert "フォント名" in error_text or "font_name" in error_text

    def test_meiryo_font_passes_validation(self, valid_spec):
        """Meiryoフォントの場合、フォント名に関するエラーは発生しない."""
        assert valid_spec["design"]["font_name"] == "Meiryo"
        result = validate_spec(valid_spec)
        assert result.is_valid
        error_text = " ".join(result.errors)
        assert "フォント名" not in error_text


class TestMissingSectionsError:
    """必須セクション欠落時のエラー報告."""

    def test_missing_safety_section_causes_error(self, valid_spec):
        """「安心」セクションが欠落している場合、エラーが発生する."""
        # 「安心」を含むsectionスライドとその後のcontentを除去
        valid_spec["slides"] = [
            s
            for s in valid_spec["slides"]
            if not (s.get("layout") == "section" and "安心" in s.get("title", ""))
        ]
        result = validate_spec(valid_spec)
        assert not result.is_valid
        error_text = " ".join(result.errors)
        assert "安心" in error_text

    def test_missing_troubleshoot_section_causes_error(self, valid_spec):
        """「困った」セクションが欠落している場合、エラーが発生する."""
        valid_spec["slides"] = [
            s
            for s in valid_spec["slides"]
            if not (s.get("layout") == "section" and "困った" in s.get("title", ""))
        ]
        result = validate_spec(valid_spec)
        assert not result.is_valid
        error_text = " ".join(result.errors)
        assert "困った" in error_text

    def test_missing_handson_section_causes_error(self, valid_spec):
        """「ハンズオン」セクションが欠落している場合、エラーが発生する."""
        valid_spec["slides"] = [
            s
            for s in valid_spec["slides"]
            if not (
                s.get("layout") == "section"
                and ("ハンズオン" in s.get("title", "") or "練習" in s.get("title", ""))
            )
        ]
        result = validate_spec(valid_spec)
        assert not result.is_valid
        error_text = " ".join(result.errors)
        assert "ハンズオン" in error_text or "練習" in error_text

    def test_all_required_sections_present_passes(self, valid_spec):
        """全ての必須セクションが存在する場合、バリデーションが通過する."""
        result = validate_spec(valid_spec)
        assert result.is_valid
        assert len(result.errors) == 0
