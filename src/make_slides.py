"""スライド生成CLIモジュール。

使い方:
    uv run python -m src.make_slides spec.json
    uv run python -m src.make_slides spec.json --output output/custom.pptx
"""

import argparse
from src.workflow import generate_from_spec


def main():
    parser = argparse.ArgumentParser(description="JSON仕様からPPTXスライドを生成する")
    parser.add_argument("spec", help="スライド仕様JSONファイルのパス")
    args = parser.parse_args()

    output = generate_from_spec(args.spec)
    print(f"生成完了: {output}")


if __name__ == "__main__":
    main()
