"""バリデーター - Spec_JSONの検証モジュール."""

from dataclasses import dataclass, field


@dataclass
class ValidationResult:
    """バリデーション結果を格納するデータクラス."""

    is_valid: bool
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


def validate_spec(spec: dict) -> ValidationResult:
    """Spec_JSONを検証し、結果を返す。

    検証項目:
    - コンテンツスライドの箇条書きが7項目以下
    - Design_Configのフォントサイズが基準値以上
    - 必須セクション（安心のルール、トラブルシューティング、ハンズオン）の存在
    - タイトルスライドの存在
    - 基本操作がアプリ操作より前に配置されていること

    Args:
        spec: Spec_JSON辞書

    Returns:
        ValidationResult: 検証結果（成功/失敗とエラーリスト）
    """
    errors: list[str] = []
    warnings: list[str] = []

    design = spec.get("design", {})
    slides = spec.get("slides", [])

    # MIN_BODY_SIZE: design.body_size >= 18
    body_size = design.get("body_size", 0)
    if body_size < 18:
        errors.append(
            f"本文フォントサイズが基準未満です（現在: {body_size}pt、基準: 18pt以上）。"
            "design.body_sizeを18以上に設定してください。"
        )

    # MIN_TITLE_SIZE: design.title_size >= 32
    title_size = design.get("title_size", 0)
    if title_size < 32:
        errors.append(
            f"タイトルフォントサイズが基準未満です（現在: {title_size}pt、基準: 32pt以上）。"
            "design.title_sizeを32以上に設定してください。"
        )

    # FONT_FAMILY: design.font_name == "Meiryo"
    font_name = design.get("font_name", "")
    if font_name != "Meiryo":
        errors.append(
            f"フォント名が不正です（現在: '{font_name}'、期待: 'Meiryo'）。"
            "design.font_nameを'Meiryo'に設定してください。"
        )

    # HAS_TITLE_SLIDE: slides[0].layout == "title"
    if not slides or slides[0].get("layout") != "title":
        errors.append(
            "タイトルスライドがありません。"
            "最初のスライドのlayoutを'title'に設定してください。"
        )

    # MAX_BULLET_ITEMS: contentスライドのbody配列要素数 <= 7
    for i, slide in enumerate(slides):
        if slide.get("layout") == "content":
            body = slide.get("body")
            if isinstance(body, list) and len(body) > 7:
                errors.append(
                    f"スライド{i + 1}の箇条書きが多すぎます（現在: {len(body)}項目、上限: 7項目）。"
                    "内容を分割して7項目以下にしてください。"
                )

    # セクションタイトルの収集（layout=="section"のスライドのtitle）
    section_titles = []
    section_indices = []
    for i, slide in enumerate(slides):
        if slide.get("layout") == "section":
            section_titles.append(slide.get("title", ""))
            section_indices.append(i)

    # HAS_SAFETY_SECTION: セクションタイトルに「安心」を含むものが存在
    has_safety = any("安心" in title for title in section_titles)
    if not has_safety:
        errors.append(
            "「安心」を含むセクションがありません。"
            "安全に関するルールのセクション（例: '安心のルール'）を追加してください。"
        )

    # HAS_TROUBLESHOOT: セクションタイトルに「困った」を含むものが存在
    has_troubleshoot = any("困った" in title for title in section_titles)
    if not has_troubleshoot:
        errors.append(
            "「困った」を含むセクションがありません。"
            "トラブルシューティングセクション（例: '困ったとき'）を追加してください。"
        )

    # HAS_HANDSON: セクションタイトルに「ハンズオン」or「練習」を含むものが存在
    has_handson = any(
        "ハンズオン" in title or "練習" in title for title in section_titles
    )
    if not has_handson:
        errors.append(
            "「ハンズオン」または「練習」を含むセクションがありません。"
            "ハンズオン練習セクション（例: 'ハンズオン練習'）を追加してください。"
        )

    # ARROW_IN_TROUBLESHOOT: トラブルシューティングセクション内のbody要素に「→」が含まれること
    in_troubleshoot = False
    for i, slide in enumerate(slides):
        if slide.get("layout") == "section":
            # 「困った」を含むセクションに入ったらフラグON、次のセクションでOFF
            if "困った" in slide.get("title", ""):
                in_troubleshoot = True
            else:
                in_troubleshoot = False
        elif slide.get("layout") == "content" and in_troubleshoot:
            body = slide.get("body")
            if isinstance(body, list):
                for item in body:
                    if isinstance(item, str) and "→" not in item:
                        warnings.append(
                            f"スライド{i + 1}のトラブルシューティング手順に矢印（→）がありません: "
                            f"'{item}'。操作の流れを「→」で示してください。"
                        )

    # CHECKLIST_IN_HANDSON: ハンズオンセクション内のbody要素が「□」で始まること
    in_handson = False
    for i, slide in enumerate(slides):
        if slide.get("layout") == "section":
            title = slide.get("title", "")
            if "ハンズオン" in title or "練習" in title:
                in_handson = True
            else:
                in_handson = False
        elif slide.get("layout") == "content" and in_handson:
            body = slide.get("body")
            if isinstance(body, list):
                for item in body:
                    if isinstance(item, str) and not item.startswith("□"):
                        warnings.append(
                            f"スライド{i + 1}のハンズオン練習項目にチェックボックス（□）がありません: "
                            f"'{item}'。練習項目は「□」で始めてください。"
                        )

    # BASIC_BEFORE_APP: 基本操作セクションがアプリ操作セクションより前
    basic_index = None
    app_index = None
    for idx, title in zip(section_indices, section_titles):
        if "基本操作" in title and "アプリ" not in title:
            if basic_index is None:
                basic_index = idx
        if "アプリ" in title:
            if app_index is None:
                app_index = idx

    if basic_index is not None and app_index is not None:
        if basic_index >= app_index:
            errors.append(
                "「基本操作」セクションが「アプリ」セクションより後に配置されています。"
                "基本操作セクションをアプリ操作セクションより前に移動してください。"
            )
    elif basic_index is None and app_index is not None:
        warnings.append(
            "「基本操作」セクションが見つかりません。"
            "基本操作セクションの追加を検討してください。"
        )

    is_valid = len(errors) == 0
    return ValidationResult(is_valid=is_valid, errors=errors, warnings=warnings)
