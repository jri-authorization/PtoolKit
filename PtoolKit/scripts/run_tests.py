#!/usr/bin/env python3
"""
PtoolKit テスト実行スクリプト
テスト実行とカバレッジレポート生成を自動化します
"""

import subprocess
import sys
import os
from pathlib import Path

def run_command(command, description):
    """コマンドを実行し、結果を表示"""
    print(f"\n{'='*60}")
    print(f"実行中: {description}")
    print(f"コマンド: {command}")
    print(f"{'='*60}")
    
    result = subprocess.run(command, shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, universal_newlines=True)
    
    if result.stdout:
        print("STDOUT:")
        print(result.stdout)
    
    if result.stderr:
        print("STDERR:")
        print(result.stderr)
    
    if result.returncode != 0:
        print(f"❌ エラー: {description} が失敗しました (終了コード: {result.returncode})")
        return False
    else:
        print(f"✅ 成功: {description}")
        return True

def check_skipped_tests(output):
    """テスト出力からスキップされたテストを検出"""
    skipped_count = output.count("SKIPPED")
    if skipped_count > 0:
        print(f"\n❌ スキップされたテストが検出されました: {skipped_count} 個")
        print("スキップされたテストの詳細:")
        for line in output.split('\n'):
            if "SKIPPED" in line:
                print(f"  - {line.strip()}")
        return False
    return True

def main():
    """メイン実行関数"""
    print("PtoolKit テスト実行スクリプト")
    print("=" * 60)
    
    # 現在のディレクトリを確認
    current_dir = Path.cwd()
    print(f"作業ディレクトリ: {current_dir}")
    
    # 必要なファイルの存在確認
    required_files = [
        "pytest.ini",
        "generate_coverage_report.py",
        "PtoolKit/PtoolKit/tests"
    ]
    
    for file_path in required_files:
        if not Path(file_path).exists():
            print(f"❌ エラー: 必要なファイル/ディレクトリが見つかりません: {file_path}")
            print("このスクリプトはPtoolKitプロジェクトのルートディレクトリで実行してください。")
            sys.exit(1)
    
    print("✅ 必要なファイルが確認できました")
    
    # テスト実行（スキップされたテストを検出）
    print("\n🔍 テストを実行中（スキップされたテストを検出します）...")
    result = subprocess.run("python -m pytest -v", shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, universal_newlines=True)
    
    # テスト出力を表示
    if result.stdout:
        print("テスト出力:")
        print(result.stdout)
    
    if result.stderr:
        print("エラー出力:")
        print(result.stderr)
    
    # スキップされたテストをチェック
    full_output = result.stdout + result.stderr
    if not check_skipped_tests(full_output):
        print("\n❌ スキップされたテストが検出されました。すべてのテストを実行してください。")
        sys.exit(1)
    
    # テストの実行結果をチェック
    if result.returncode != 0:
        print("\n❌ テストが失敗しました。詳細を確認してください。")
        sys.exit(1)
    
    print("✅ すべてのテストが正常に実行されました（スキップなし）")
    
    # カバレッジレポート生成
    if not run_command("python generate_coverage_report.py", "カバレッジレポート生成"):
        print("\n❌ カバレッジレポートの生成に失敗しました。")
        sys.exit(1)
    
    # 結果表示
    print("\n" + "="*60)
    print("🎉 テスト実行とカバレッジレポート生成が完了しました！")
    print("="*60)
    print(f"カバレッジレポート: {current_dir}/htmlcov/index.html")
    print("ブラウザで開いて確認してください。")
    
    # カバレッジレポートの存在確認
    coverage_file = current_dir / "htmlcov" / "index.html"
    if coverage_file.exists():
        print(f"✅ カバレッジレポートが生成されました: {coverage_file}")
    else:
        print("❌ カバレッジレポートが見つかりません")

if __name__ == "__main__":
    main()
