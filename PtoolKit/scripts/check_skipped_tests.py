#!/usr/bin/env python3
"""
スキップされたテストを検出・レポートするスクリプト
GitHub Flowでスキップされたテストを許容しない仕組みの一部
"""

import subprocess
import sys
import json
from pathlib import Path
from datetime import datetime

def run_pytest_with_json():
    """pytestをJSON形式で実行し、結果を取得"""
    try:
        result = subprocess.run([
            "python", "-m", "pytest", 
            "--json-report", 
            "--json-report-file=test_results.json",
            "-v"
        ], stdout=subprocess.PIPE, stderr=subprocess.PIPE, universal_newlines=True, cwd=Path.cwd())
        
        return result.returncode, result.stdout, result.stderr
    except Exception as e:
        print(f"❌ pytest実行エラー: {e}")
        return -1, "", str(e)

def analyze_test_results():
    """テスト結果を分析してスキップされたテストを検出"""
    json_file = Path("test_results.json")
    
    if not json_file.exists():
        print("❌ テスト結果ファイルが見つかりません")
        return False
    
    try:
        with open(json_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except Exception as e:
        print(f"❌ JSONファイルの読み込みエラー: {e}")
        return False
    
    # スキップされたテストを検索
    skipped_tests = []
    if 'tests' in data:
        for test in data['tests']:
            if test.get('outcome') == 'skipped':
                skipped_tests.append({
                    'nodeid': test.get('nodeid', 'Unknown'),
                    'reason': test.get('call', {}).get('longrepr', 'No reason provided')
                })
    
    return skipped_tests

def generate_report(skipped_tests):
    """スキップされたテストのレポートを生成"""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    print(f"\n{'='*80}")
    print(f"スキップされたテスト検出レポート - {timestamp}")
    print(f"{'='*80}")
    
    if not skipped_tests:
        print("✅ スキップされたテストは検出されませんでした")
        return True
    else:
        print(f"❌ スキップされたテストが {len(skipped_tests)} 個検出されました:")
        print()
        
        for i, test in enumerate(skipped_tests, 1):
            print(f"{i}. テスト: {test['nodeid']}")
            print(f"   理由: {test['reason']}")
            print()
        
        print("🚫 GitHub Flowではスキップされたテストは許容されません")
        print("   すべてのテストを実行可能な状態にしてください")
        return False

def main():
    """メイン実行関数"""
    print("スキップされたテスト検出スクリプト")
    print("=" * 50)
    
    # 現在のディレクトリを確認
    current_dir = Path.cwd()
    print(f"作業ディレクトリ: {current_dir}")
    
    # pytest.iniの存在確認
    if not Path("pytest.ini").exists():
        print("❌ pytest.iniが見つかりません")
        print("このスクリプトはPtoolKitプロジェクトのルートディレクトリで実行してください")
        sys.exit(1)
    
    print("✅ 設定ファイルが確認できました")
    
    # テストを実行
    print("\n🔍 テストを実行中...")
    exit_code, stdout, stderr = run_pytest_with_json()
    
    if exit_code != 0:
        print("❌ テストの実行に失敗しました")
        if stderr:
            print("エラー出力:")
            print(stderr)
        sys.exit(1)
    
    # スキップされたテストを分析
    print("📊 テスト結果を分析中...")
    skipped_tests = analyze_test_results()
    
    if skipped_tests is False:
        print("❌ テスト結果の分析に失敗しました")
        sys.exit(1)
    
    # レポートを生成
    success = generate_report(skipped_tests)
    
    # 結果に基づいて終了コードを設定
    if not success:
        print(f"\n{'='*80}")
        print("❌ スキップされたテストが検出されたため、ビルドを失敗させます")
        print(f"{'='*80}")
        sys.exit(1)
    else:
        print(f"\n{'='*80}")
        print("✅ すべてのテストが正常に実行されました（スキップなし）")
        print(f"{'='*80}")
        sys.exit(0)

if __name__ == "__main__":
    main()
