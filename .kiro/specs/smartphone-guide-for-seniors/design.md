# 設計書: smartphone-guide-for-seniors

## 概要

高齢者向けスマートフォン操作ガイドのPowerPoint資料を、JSON仕様から自動生成する機能の設計。既存の`src/generator.py`と`src/workflow.py`を活用し、新たなSpec_JSONファイルを作成して`generate_from_spec()`で資料を出力する。

本機能は既存のLINEハンズオン資料（`spec.json`）と同じアーキテクチャを踏襲しつつ、スマートフォンの基本操作全般をカバーする教材を生成する。

### 設計方針

1. **既存アーキテクチャの再利用**: 新規コード追加を最小限にし、JSON仕様の作成に注力する
2. **コンテンツバリデーション**: Spec_JSONが要件（箇条書き上限、フォントサイズ等）を満たすことを検証する仕組みを追加
3. **段階的学習構造**: 基本操作→アプリ操作→トラブルシューティング→ハンズオンの順序を厳守

## アーキテクチャ

```mermaid
flowchart TD
    A[smartphone-guide.json<br/>Spec_JSON] --> B[validate_spec]
    B --> C{バリデーション<br/>OK?}
    C -->|Yes| D[generate_from_spec]
    C -->|No| E[エラーレポート]
    D --> F[output/スマホガイド.pptx]
    D --> G[docs/adr/<br/>ADR記録]
```

### コンポーネント構成

```mermaid
graph LR
    subgraph 既存モジュール
        W[src/workflow.py]
        G[src/generator.py]
    end
    subgraph 新規追加
        V[src/validator.py]
        S[specs/smartphone-guide.json]
    end
    S --> V
    V --> W
    W --> G
```

## コンポーネントとインターフェース

### 1. Spec_JSON（`specs/smartphone-guide.json`）

スマートフォンガイドのスライド構成・内容を定義するJSONファイル。

**インターフェース**: 既存の`spec.json`と同一フォーマット

```python
# 型定義（概念的）
SpecJSON = {
    "output": str,           # 出力パス
    "design": DesignConfig,  # デザイン設定
    "slides": list[SlideData]  # スライドリスト
}

DesignConfig = {
    "font_name": str,    # フォント名（"Meiryo"）
    "title_size": int,   # タイトルサイズ（>=32）
    "body_size": int     # 本文サイズ（>=18）
}

SlideData = {
    "layout": str,       # "title" | "content" | "section" | "blank"
    "title": str,        # スライドタイトル
    "body": str | list[str],  # 本文（文字列または配列）
    "notes": str | None  # スピーカーノート（任意）
}
```

### 2. バリデーター（`src/validator.py`）

Spec_JSONが要件を満たしているか検証するモジュール。

**公開インターフェース**:

```python
def validate_spec(spec: dict) -> ValidationResult:
    """Spec_JSONを検証し、結果を返す。

    検証項目:
    - コンテンツスライドの箇条書きが7項目以下
    - Design_Configのフォントサイズが基準値以上
    - 必須セクション（安心のルール、トラブルシューティング、ハンズオン）の存在
    - タイトルスライドの存在
    - セクション区切りの存在
    - 基本操作がアプリ操作より前に配置されていること

    Returns:
        ValidationResult: 検証結果（成功/失敗とエラーリスト）
    """
    ...

@dataclass
class ValidationResult:
    is_valid: bool
    errors: list[str]
    warnings: list[str]
```

### 3. 既存モジュール（変更なし）

- **`src/workflow.py`**: `generate_from_spec(spec_path)` — JSON仕様からPPTX生成
- **`src/generator.py`**: `create_presentation(slides_data, output_path, design)` — PPTX生成コア
- **`src/make_slides.py`**: CLI エントリーポイント

## データモデル

### Spec_JSON構造（smartphone-guide.json）

```json
{
  "output": "output/スマホガイド.pptx",
  "design": {
    "font_name": "Meiryo",
    "title_size": 32,
    "body_size": 18
  },
  "slides": [
    {
      "layout": "title",
      "title": "スマートフォン はじめてガイド",
      "body": "スマホに慣れていない方向け・基本操作から安心して使えるまで"
    }
  ]
}
```

### セクション構成（順序固定）

| 順序 | セクション名 | 対応要件 |
|------|-------------|---------|
| 0 | はじめに（安心のルール） | 要件6 |
| 1 | スマホの基本操作 | 要件4 |
| 2 | アプリの基本操作 | 要件5 |
| 3 | 困ったとき（トラブルシューティング） | 要件7 |
| 4 | ハンズオン（練習メニュー） | 要件8 |

### バリデーションルール

| ルール | 条件 | 対応要件 |
|--------|------|---------|
| MAX_BULLET_ITEMS | body配列の要素数 ≤ 7 | 要件2.3 |
| MIN_BODY_SIZE | design.body_size ≥ 18 | 要件3.1 |
| MIN_TITLE_SIZE | design.title_size ≥ 32 | 要件3.2 |
| FONT_FAMILY | design.font_name == "Meiryo" | 要件3.3 |
| HAS_TITLE_SLIDE | slides[0].layout == "title" | 要件1.2 |
| HAS_SAFETY_SECTION | "安心" in section titles | 要件6.1 |
| HAS_TROUBLESHOOT | "困った" in section titles | 要件7.1 |
| HAS_HANDSON | "ハンズオン" or "練習" in section titles | 要件8.1 |
| BASIC_BEFORE_APP | 基本操作セクションindex < アプリ操作セクションindex | 要件1.4 |

## 正当性プロパティ

*プロパティとは、システムのすべての有効な実行において真であるべき特性や振る舞いのことです。人間が読める仕様と機械で検証可能な正当性保証の橋渡しとなる形式的な記述です。*

### Property 1: セクション順序の整合性

*任意の*有効なSpec_JSONに対して、セクションの出現順序は「安心のルール → 基本操作 → アプリ操作 → トラブルシューティング → ハンズオン」であり、バリデーターはこの順序に違反するSpec_JSONを拒否すること。

**Validates: Requirements 1.1, 1.4, 6.1, 8.1**

### Property 2: 箇条書き項目数の上限

*任意の*contentレイアウトのスライドにおいて、body配列の要素数が7を超える場合、バリデーターはそのSpec_JSONを拒否すること。7以下の場合は受け入れること。

**Validates: Requirements 2.3**

### Property 3: デザイン設定の下限値検証

*任意の*Design_Configに対して、body_sizeが18未満またはtitle_sizeが32未満の場合、バリデーターはそのSpec_JSONを拒否すること。両方が基準値以上の場合は受け入れること。

**Validates: Requirements 3.1, 3.2**

### Property 4: トラブルシューティング手順の矢印記法

*任意の*トラブルシューティングセクション内のcontentスライドにおいて、操作手順を示すbody要素には「→」が含まれること。

**Validates: Requirements 7.2**

### Property 5: ハンズオン練習項目のチェックリスト形式

*任意の*ハンズオンセクション内の練習項目スライドにおいて、body配列の各練習項目は「□」で始まること。

**Validates: Requirements 8.2**

### Property 6: PPTX生成の入出力保存（body内容）

*任意の*有効なスライドデータに対して、`create_presentation()`で生成されたPPTXファイル内の各スライドのテキスト内容は、入力のbody（配列の場合は各要素、文字列の場合はその文字列）と一致すること。

**Validates: Requirements 9.3, 9.4**

### Property 7: PPTX生成のデザイン設定適用

*任意の*有効なDesign_Configに対して、`create_presentation()`で生成されたPPTXファイル内の全スライドのフォント名とフォントサイズは、Design_Configで指定された値と一致すること。

**Validates: Requirements 9.2**

### Property 8: スピーカーノートの保存

*任意の*notesフィールドを持つスライドデータに対して、`create_presentation()`で生成されたPPTXファイル内の対応スライドのノートセクションには、入力のnotes文字列が含まれること。

**Validates: Requirements 9.5, 9.6**

### Property 9: ADR保存のラウンドトリップ

*任意の*有効なADRパラメータ（番号、タイトル、フェーズ、コンテキスト、決定、理由）に対して、`save_adr()`で保存されたファイルを読み込むと、テンプレート形式に従い、入力パラメータがすべて含まれていること。

**Validates: Requirements 10.1, 10.2, 10.3**

### Property 10: ADR連番の正確性

*任意の*既存ADRファイルセット（番号が連続とは限らない）に対して、`get_next_adr_number()`は既存の最大番号+1を返すこと。ファイルが存在しない場合は1を返すこと。

**Validates: Requirements 10.4**

## エラーハンドリング

### バリデーションエラー

| エラー種別 | 発生条件 | 対処 |
|-----------|---------|------|
| `SectionOrderError` | セクション順序が不正 | エラーメッセージで正しい順序を提示 |
| `BulletCountError` | 箇条書きが7項目超 | 該当スライド番号と現在の項目数を報告 |
| `FontSizeError` | フォントサイズが基準未満 | 基準値と現在値を報告 |
| `MissingSectionError` | 必須セクションが欠落 | 欠落セクション名を報告 |
| `MissingTitleError` | タイトルスライドが欠落 | エラーメッセージを報告 |

### 生成エラー

| エラー種別 | 発生条件 | 対処 |
|-----------|---------|------|
| `FileNotFoundError` | Spec_JSONファイルが存在しない | パスを確認するようメッセージ表示 |
| `JSONDecodeError` | JSONの構文エラー | エラー箇所を報告 |
| `KeyError` | 必須フィールドの欠落 | 欠落フィールド名を報告 |
| `PermissionError` | 出力先への書き込み権限なし | 出力パスを確認するようメッセージ表示 |

### エラー処理方針

1. バリデーションエラーは全て収集してから一括報告する（最初のエラーで中断しない）
2. 生成エラーは即座に中断し、明確なエラーメッセージを表示する
3. エラーメッセージは日本語で、対処方法を含める

## テスト戦略

### テストフレームワーク

- **ユニットテスト**: pytest
- **プロパティベーステスト**: Hypothesis（Python用PBTライブラリ）
- **最小実行回数**: プロパティテストは100回以上

### テスト構成

```
tests/
├── test_validator.py      # バリデーターのテスト
├── test_generator.py      # ジェネレーターのテスト
├── test_workflow.py       # ワークフローのテスト
└── conftest.py            # 共通フィクスチャ
```

### プロパティベーステスト

各正当性プロパティに対応するテストを実装する。

| プロパティ | テストファイル | 生成戦略 |
|-----------|--------------|---------|
| Property 1: セクション順序 | test_validator.py | ランダムなセクション順列を生成 |
| Property 2: 箇条書き上限 | test_validator.py | ランダムな長さのbody配列を生成 |
| Property 3: デザイン設定 | test_validator.py | ランダムなフォントサイズ値を生成 |
| Property 4: 矢印記法 | test_validator.py | トラブルシューティング用テキストを生成 |
| Property 5: チェックリスト | test_validator.py | ハンズオン用テキストを生成 |
| Property 6: body保存 | test_generator.py | ランダムなスライドデータを生成 |
| Property 7: デザイン適用 | test_generator.py | ランダムなDesign_Configを生成 |
| Property 8: ノート保存 | test_generator.py | ランダムなnotes文字列を生成 |
| Property 9: ADRラウンドトリップ | test_workflow.py | ランダムなADRパラメータを生成 |
| Property 10: ADR連番 | test_workflow.py | ランダムなADR番号セットを生成 |

### ユニットテスト（具体例ベース）

| テスト対象 | 検証内容 | 対応要件 |
|-----------|---------|---------|
| タイトルスライド存在 | layout=="title"のスライドが先頭にある | 要件1.2 |
| セクション区切り存在 | layout=="section"のスライドが存在する | 要件1.3 |
| フォント名 | font_name=="Meiryo" | 要件3.3 |
| ジェスチャーコンテンツ | タップ等のキーワードが含まれる | 要件4.1-4.3 |
| blankスライドのnotes | layout=="blank"にnotesが存在する | 要件4.5 |
| 安全警告の⚠️ | 警告テキストに⚠️が含まれる | 要件6.5 |
| 締めくくりスライド | 最後のスライドに励ましメッセージ | 要件8.4 |
| PPTX生成成功 | 有効なPPTXファイルが出力される | 要件9.1 |

### テスト実行

```bash
# 全テスト実行
uv run pytest tests/ -v

# プロパティテストのみ
uv run pytest tests/ -v -m property

# ユニットテストのみ
uv run pytest tests/ -v -m "not property"
```

### 依存パッケージ追加

```toml
[project.optional-dependencies]
dev = [
    "pytest>=7.0",
    "hypothesis>=6.0",
]
```

