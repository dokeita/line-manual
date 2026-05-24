"""設計フェーズのADRを記録するスクリプト。

スマートフォンガイドの設計決定をADRとして保存する。
"""

import sys
from pathlib import Path

# プロジェクトルートをパスに追加
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.workflow import get_next_adr_number, save_adr


def record_section_structure_adr() -> Path:
    """セクション構成の設計決定をADRとして記録する。"""
    number = get_next_adr_number()

    path = save_adr(
        number=number,
        title="セクション構成の順序決定",
        phase="設計",
        context=(
            "高齢者向けスマートフォン操作ガイドを作成するにあたり、"
            "学習内容をどのような順序で提示するかを決定する必要があった。"
            "対象者はスマートフォン初心者の高齢者であり、"
            "情報の提示順序が学習効果に大きく影響する。"
        ),
        decision=(
            "以下の5セクション構成を固定順序で採用する:\n"
            "  0. はじめに（安心のルール）\n"
            "  1. スマホの基本操作（タッチジェスチャー、ナビゲーション、画面設定）\n"
            "  2. アプリの基本操作（開く/閉じる、メッセージ、電話、通知）\n"
            "  3. 困ったとき（トラブルシューティング）\n"
            "  4. ハンズオン（練習メニュー）"
        ),
        reason=(
            "1. 安全ルールを最初に提示することで、学習中の誤操作リスクを軽減する\n"
            "2. デバイスの基本操作（タッチ、スワイプ等）を先に学ぶことで、"
            "アプリ操作の前提知識を確保する\n"
            "3. 基本操作→アプリ操作の順序は「具体的な道具の持ち方→使い方」という"
            "自然な学習順序に従う\n"
            "4. トラブルシューティングは基本・アプリ操作を学んだ後に配置することで、"
            "問題の文脈を理解した上で対処法を学べる\n"
            "5. ハンズオンを最後に配置することで、全知識を統合した実践練習が可能になる"
        ),
        result=(
            "バリデーター（src/validator.py）にセクション順序チェック（BASIC_BEFORE_APP）を実装し、"
            "この順序に違反するSpec_JSONを拒否する仕組みを導入した。"
            "これにより、資料の構成品質が自動的に保証される。"
        ),
    )

    return path


if __name__ == "__main__":
    saved_path = record_section_structure_adr()
    print(f"ADR saved: {saved_path}")
