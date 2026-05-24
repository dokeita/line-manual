# 実装計画: smartphone-guide-for-seniors

## 概要

高齢者向けスマートフォン操作ガイドのPowerPoint資料を、JSON仕様から自動生成する機能を実装する。既存の`src/generator.py`と`src/workflow.py`を活用し、新たにバリデーター（`src/validator.py`）とSpec_JSON（`specs/smartphone-guide.json`）を作成する。

実装は以下の順序で進める:
1. プロジェクト構造のセットアップとテスト環境構築
2. バリデーターの実装
3. Spec_JSONの作成
4. 統合テストとPPTX生成確認

## タスク

- [x] 1. プロジェクト構造のセットアップ
  - [x] 1.1 テスト依存パッケージの追加とディレクトリ作成
    - `pyproject.toml`に`pytest`と`hypothesis`をdev依存として追加
    - `tests/`ディレクトリと`tests/conftest.py`を作成
    - `specs/`ディレクトリを作成
    - pytestの設定（マーカー`property`の登録）を`pyproject.toml`に追加
    - _Requirements: 9.1_

- [x] 2. バリデーターの実装
  - [x] 2.1 `src/validator.py`のコア実装
    - `ValidationResult`データクラスを定義（`is_valid`, `errors`, `warnings`）
    - `validate_spec(spec: dict) -> ValidationResult`関数を実装
    - バリデーションルール:
      - `MAX_BULLET_ITEMS`: contentスライドのbody配列要素数 ≤ 7
      - `MIN_BODY_SIZE`: design.body_size ≥ 18
      - `MIN_TITLE_SIZE`: design.title_size ≥ 32
      - `FONT_FAMILY`: design.font_name == "Meiryo"
      - `HAS_TITLE_SLIDE`: slides[0].layout == "title"
      - `HAS_SAFETY_SECTION`: セクションタイトルに「安心」を含むものが存在
      - `HAS_TROUBLESHOOT`: セクションタイトルに「困った」を含むものが存在
      - `HAS_HANDSON`: セクションタイトルに「ハンズオン」or「練習」を含むものが存在
      - `BASIC_BEFORE_APP`: 基本操作セクションがアプリ操作セクションより前
    - エラーは全て収集してから一括報告する（最初のエラーで中断しない）
    - エラーメッセージは日本語で対処方法を含める
    - _Requirements: 1.1, 1.4, 2.3, 3.1, 3.2, 3.3, 6.1, 7.1, 8.1_

  - [x] 2.2 Property 1のプロパティテスト: セクション順序の整合性
    - **Property 1: セクション順序の整合性**
    - ランダムなセクション順列を生成し、正しい順序のみバリデーション通過を確認
    - **Validates: Requirements 1.1, 1.4, 6.1, 8.1**

  - [x] 2.3 Property 2のプロパティテスト: 箇条書き項目数の上限
    - **Property 2: 箇条書き項目数の上限**
    - ランダムな長さのbody配列を生成し、7超でバリデーション拒否を確認
    - **Validates: Requirements 2.3**

  - [x] 2.4 Property 3のプロパティテスト: デザイン設定の下限値検証
    - **Property 3: デザイン設定の下限値検証**
    - ランダムなフォントサイズ値を生成し、基準未満で拒否を確認
    - **Validates: Requirements 3.1, 3.2**

  - [x] 2.5 Property 4のプロパティテスト: トラブルシューティング手順の矢印記法
    - **Property 4: トラブルシューティング手順の矢印記法**
    - トラブルシューティング用テキストを生成し、「→」の存在を検証
    - **Validates: Requirements 7.2**

  - [x] 2.6 Property 5のプロパティテスト: ハンズオン練習項目のチェックリスト形式
    - **Property 5: ハンズオン練習項目のチェックリスト形式**
    - ハンズオン用テキストを生成し、「□」接頭辞を検証
    - **Validates: Requirements 8.2**

  - [x] 2.7 バリデーターのユニットテスト
    - タイトルスライド存在チェック（要件1.2）
    - セクション区切り存在チェック（要件1.3）
    - フォント名チェック（要件3.3）
    - 必須セクション欠落時のエラー報告
    - _Requirements: 1.2, 1.3, 3.3, 6.1, 7.1, 8.1_

- [x] 3. チェックポイント - バリデーターのテスト確認
  - すべてのテストが通ることを確認し、不明点があればユーザーに質問する。

- [x] 4. Spec_JSONの作成
  - [x] 4.1 `specs/smartphone-guide.json`の作成
    - 既存の`spec.json`と同一フォーマットで作成
    - セクション構成（順序固定）:
      - 0: はじめに（安心のルール）
      - 1: スマホの基本操作（タッチジェスチャー、ナビゲーション、画面設定）
      - 2: アプリの基本操作（開く/閉じる、メッセージ、電話、通知）
      - 3: 困ったとき（トラブルシューティング）
      - 4: ハンズオン（練習メニュー）
    - コンテンツ要件:
      - 平易な日本語、専門用語には括弧で説明
      - 各contentスライドの箇条書きは7項目以下
      - オノマトペを用いた動作表現（「ちょんと押す」「スーッと動かす」等）
      - iPhone/Androidの手順を区別
      - トラブルシューティングは矢印（→）で操作の流れを表現
      - ハンズオンは「□」接頭辞のチェックリスト形式
      - 安全警告には「⚠️」絵文字を使用
      - blankスライドにはスクリーンキャプチャ挿入箇所をnotesで指示
      - 締めくくりスライドに励ましメッセージ
    - Design_Config: font_name="Meiryo", title_size=32, body_size=18
    - _Requirements: 1.1, 1.2, 1.3, 1.4, 1.5, 2.1, 2.2, 2.3, 2.4, 2.5, 3.1, 3.2, 3.3, 4.1, 4.2, 4.3, 4.4, 4.5, 5.1, 5.2, 5.3, 5.4, 5.5, 6.1, 6.2, 6.3, 6.4, 6.5, 7.1, 7.2, 7.3, 7.4, 8.1, 8.2, 8.3, 8.4_

  - [x] 4.2 Spec_JSONのバリデーション実行
    - 作成した`specs/smartphone-guide.json`に対して`validate_spec()`を実行
    - バリデーションエラーがあれば修正
    - _Requirements: 1.1, 2.3, 3.1, 3.2, 3.3_

  - [x] 4.3 Spec_JSONのコンテンツユニットテスト
    - ジェスチャーコンテンツ（タップ等のキーワード）の存在確認（要件4.1-4.3）
    - blankスライドのnotesフィールド存在確認（要件4.5）
    - 安全警告の⚠️絵文字確認（要件6.5）
    - 締めくくりスライドの励ましメッセージ確認（要件8.4）
    - _Requirements: 4.1, 4.2, 4.3, 4.5, 6.5, 8.4_

- [x] 5. チェックポイント - Spec_JSONの検証確認
  - すべてのテストが通ることを確認し、不明点があればユーザーに質問する。

- [x] 6. PPTX生成のプロパティテストとユニットテスト
  - [x] 6.1 Property 6のプロパティテスト: PPTX生成の入出力保存（body内容）
    - **Property 6: PPTX生成の入出力保存（body内容）**
    - ランダムなスライドデータを生成し、PPTXのテキスト内容が入力と一致することを確認
    - **Validates: Requirements 9.3, 9.4**

  - [x] 6.2 Property 7のプロパティテスト: PPTX生成のデザイン設定適用
    - **Property 7: PPTX生成のデザイン設定適用**
    - ランダムなDesign_Configを生成し、フォント名・サイズが適用されることを確認
    - **Validates: Requirements 9.2**

  - [x] 6.3 Property 8のプロパティテスト: スピーカーノートの保存
    - **Property 8: スピーカーノートの保存**
    - ランダムなnotes文字列を生成し、PPTXのノートに含まれることを確認
    - **Validates: Requirements 9.5, 9.6**

  - [x] 6.4 PPTX生成のユニットテスト
    - 有効なPPTXファイルが出力されることの確認（要件9.1）
    - Design_Config設定の適用確認（要件9.2）
    - _Requirements: 9.1, 9.2_

- [x] 7. ADRのプロパティテストとユニットテスト
  - [x] 7.1 Property 9のプロパティテスト: ADR保存のラウンドトリップ
    - **Property 9: ADR保存のラウンドトリップ**
    - ランダムなADRパラメータを生成し、保存→読み込みで内容が保持されることを確認
    - **Validates: Requirements 10.1, 10.2, 10.3**

  - [x] 7.2 Property 10のプロパティテスト: ADR連番の正確性
    - **Property 10: ADR連番の正確性**
    - ランダムなADR番号セットを生成し、`get_next_adr_number()`が最大番号+1を返すことを確認
    - **Validates: Requirements 10.4**

- [x] 8. 統合: PPTX生成の実行とADR記録
  - [x] 8.1 生成スクリプトの作成
    - `specs/smartphone-guide.json`からPPTXを生成するエントリーポイントを作成
    - バリデーション→生成のフローを実装（バリデーション失敗時はエラー報告して中断）
    - `generate_from_spec("specs/smartphone-guide.json")`を呼び出して`output/スマホガイド.pptx`を出力
    - _Requirements: 9.1, 9.2_

  - [x] 8.2 ADR記録の実装
    - 設計フェーズの決定をADRとして記録（セクション構成の決定等）
    - `save_adr()`を使用して`docs/adr/`に保存
    - _Requirements: 10.1, 10.2, 10.3, 10.4_

  - [x] 8.3 統合テスト
    - バリデーション→生成の一連のフローが正常に動作することを確認
    - 無効なSpec_JSONでバリデーションエラーが正しく報告されることを確認
    - _Requirements: 9.1, 1.1_

- [x] 9. 最終チェックポイント - 全テスト通過確認
  - すべてのテストが通ることを確認し、不明点があればユーザーに質問する。

## 備考

- `*`マーク付きのタスクはオプションであり、MVP実装時にはスキップ可能
- 各タスクは特定の要件にトレースされており、要件カバレッジを確保
- チェックポイントで段階的に品質を検証
- プロパティテストは正当性プロパティ（設計書で定義）を検証する
- ユニットテストは具体的なエッジケースと例を検証する
