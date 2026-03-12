# PtoolKit Makefile
# テスト実行とカバレッジレポート生成の自動化

.PHONY: help test test-verbose coverage clean install

# デフォルトターゲット
help:
	@echo "PtoolKit 利用可能なコマンド:"
	@echo ""
	@echo "  make test        - テストを実行"
	@echo "  make test-verbose - 詳細出力でテストを実行"
	@echo "  make coverage    - テスト実行 + カバレッジレポート生成"
	@echo "  make clean       - 生成ファイルをクリーンアップ"
	@echo "  make install     - パッケージをインストール"
	@echo ""

# テスト実行
test:
	@echo "テストを実行中..."
	python -m pytest

# 詳細出力でテスト実行
test-verbose:
	@echo "詳細出力でテストを実行中..."
	python -m pytest -v

# カバレッジレポート生成
coverage: test
	@echo "カバレッジレポートを生成中..."
	python generate_coverage_report.py
	@echo "カバレッジレポートが生成されました: htmlcov/index.html"

# クリーンアップ
clean:
	@echo "生成ファイルをクリーンアップ中..."
	rm -rf htmlcov/
	rm -rf .pytest_cache/
	rm -rf __pycache__/
	rm -rf PtoolKit/__pycache__/
	rm -rf PtoolKit/PtoolKit/__pycache__/
	rm -rf PtoolKit/PtoolKit/tests/__pycache__/
	rm -rf .coverage
	rm -rf coverage.xml
	rm -rf coverage.json
	@echo "クリーンアップが完了しました"

# パッケージインストール
install:
	@echo "パッケージをインストール中..."
	pip install -e .

# 開発環境セットアップ
setup: install
	@echo "開発環境をセットアップ中..."
	pip install -r requirements.txt
	@echo "開発環境のセットアップが完了しました"

# 完全なテスト実行（推奨）
all: clean coverage
	@echo "完全なテスト実行が完了しました"
