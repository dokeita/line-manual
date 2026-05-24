"""スマートフォンガイド生成スクリプト - Spec_JSONからPPTXを生成するエントリーポイント."""

import json
import sys
from pathlib import Path

from src.validator import validate_spec
from src.workflow import generate_from_spec

SPEC_PATH = "specs/smartphone-guide.json"


def main() -> None:
    """Spec_JSONを読み込み、バリデーション後にPPTXを生成する."""
    print(f"📖 仕様ファイルを読み込み中: {SPEC_PATH}")

    # JSONファイルの読み込み
    spec_file = Path(SPEC_PATH)
    if not spec_file.exists():
        print(f"❌ エラー: 仕様ファイルが見つかりません: {SPEC_PATH}")
        sys.exit(1)

    try:
        spec = json.loads(spec_file.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        print(f"❌ エラー: JSONの解析に失敗しました: {e}")
        sys.exit(1)

    # バリデーション実行
    print("🔍 バリデーション実行中...")
    result = validate_spec(spec)

    if not result.is_valid:
        print("❌ バリデーションエラーが見つかりました:")
        for error in result.errors:
            print(f"  • {error}")
        sys.exit(1)

    # 警告の表示
    if result.warnings:
        print("⚠️ 警告:")
        for warning in result.warnings:
            print(f"  • {warning}")

    # PPTX生成
    print("📝 PPTX生成中...")
    output_path = generate_from_spec(SPEC_PATH)
    print(f"✅ 生成完了: {output_path}")


if __name__ == "__main__":
    main()
