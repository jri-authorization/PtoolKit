# 貢献ガイド (Contributing Guide)

PtoolKitプロジェクトへの貢献をありがとうございます！このガイドでは、プロジェクトへの貢献方法について説明します。

## 目次

- [開発環境のセットアップ](#開発環境のセットアップ)
- [GitHub Flowワークフロー](#github-flowワークフロー)
- [ブランチ戦略](#ブランチ戦略)
- [プルリクエストの作成](#プルリクエストの作成)
- [テスト](#テスト)
- [リリースプロセス](#リリースプロセス)

## 開発環境のセットアップ

### 前提条件

- Python 3.6+
- Git
- HPE NonStopサーバー環境

### セットアップ手順

1. リポジトリをフォーク
2. ローカルにクローン
   ```bash
   git clone https://github.com/jri-authorization/PtoolKit.git
   cd PtoolKit
   ```

3. **Manualファイルの配置**（必要な場合のみ）
   
   ```bash
   # manualフォルダを作成
   mkdir manual
   
   # 必要なマニュアルをダウンロードして配置
   
   # PDFをMarkdownに変換（AI読み込み用）
   # 基本的な変換（全ページ）
   python bin/pdf_to_markdown.py manual/manual.pdf manual/md/manual.md
   
   # ページ範囲を指定して変換
   python bin/pdf_to_markdown.py manual/manual.pdf manual/md/manual.md --start-page 1 --end-page 50
   
   # 変換モードを指定（auto, direct, ocr, simple）
   python bin/pdf_to_markdown.py manual/manual.pdf manual/md/manual.md --mode ocr
   
   # 複数ファイルの一括変換
   python bin/pdf_to_markdown.py manual/
   ```

4. 依存関係をインストール
   ```bash
   pip install -r requirements.txt
   pip install -e .
   ```

5. テストを実行
   ```bash
   python -m pytest
   ```

## GitHub Flowワークフロー

このプロジェクトはGitHub Flowワークフローを使用しています。

### ブランチ戦略

- **`main`**: メインブランチ（安定版）
- 修正や機能追加がある場合は、都度ブランチを切って作業します

### ブランチの命名規則

- 機能開発: `feature/機能名` (例: `feature/add-logging`)
- バグ修正: `fix/修正内容` (例: `fix/memory-leak`)
- ドキュメント更新: `docs/更新内容` (例: `docs/update-readme`)

## 開発フロー

### 1. 新機能の開発

```bash
# mainブランチから開始
git checkout main
git pull origin main

# 機能ブランチを作成
git checkout -b feature/your-feature-name

# 開発作業...

# コミット
git add .
git commit -m "feat: 機能の説明"

# プッシュ
git push origin feature/your-feature-name
```

### 2. バグ修正

```bash
# mainブランチから開始
git checkout main
git pull origin main

# 修正ブランチを作成
git checkout -b fix/your-fix-description

# 修正作業...

# コミット
git add .
git commit -m "fix: 修正内容の説明"

# プッシュ
git push origin fix/your-fix-description
```

## プルリクエストの作成

### プルリクエストの作成手順

1. GitHubでプルリクエストを作成
2. 用意されているテンプレートを使用
3. 変更内容を詳細に記述
4. 関連するイシューをリンク

### プルリクエストの要件

- [ ] テストが全て通る
- [ ] コードカバレッジが95%以上
- [ ] スキップされたテストがない
- [ ] ドキュメントが更新されている
- [ ] コミットメッセージが適切

### コミットメッセージ

[Conventional Commits](https://www.conventionalcommits.org/)に準拠：

```
<type>(<scope>): <description>

[optional body]

[optional footer(s)]
```

**Type例:**
- `feat`: 新機能
- `fix`: バグ修正
- `docs`: ドキュメント更新
- `style`: コードスタイル修正
- `refactor`: リファクタリング
- `test`: テスト追加・修正
- `chore`: その他の変更

## テスト

### テスト実行

```bash
# 全テスト実行
python -m pytest

# 詳細出力
python -m pytest -v

# カバレッジ付き
python -m pytest --cov=PtoolKit
```

### テスト要件

- 新機能には必ずテストを追加
- カバレッジは95%以上を維持
- スキップされたテストは許容されません
- テストは独立して実行可能であること

## リリースプロセス

このプロジェクトは[セマンティックバージョニング](https://semver.org/lang/ja/)（Semantic Versioning）に従ってバージョン管理を行います。

### バージョン形式

バージョンは `MAJOR.MINOR.PATCH` の形式で表記します：

- **MAJOR**: 破壊的変更（APIの変更など）
- **MINOR**: 新機能の追加（後方互換性を保つ）
- **PATCH**: バグ修正（後方互換性を保つ）

### 1. バージョン更新

- `setup.py`のバージョンを更新
- `CHANGELOG.md`を更新

### 2. タグの作成

```bash
# mainブランチでタグを作成
git checkout main
git tag -a v1.2.0 -m "Release v1.2.0"
git push origin v1.2.0
```

### 3. リリースの作成

- GitHubの「Releases」ページでリリースを作成
- タグとリリースノートを設定
- ビルドアーティファクトをアップロード

### 4. バージョンアップの指針

- **PATCH (0.0.X)**: バグ修正、ドキュメント更新
- **MINOR (0.X.0)**: 新機能追加、既存機能の改善
- **MAJOR (X.0.0)**: 破壊的変更、APIの大幅な変更

## イシューの報告

バグを発見した場合や機能要望がある場合は、GitHubのイシュートラッカーで報告してください。

### バグ報告

- 再現手順を詳細に記述
- 期待される動作と実際の動作を明記
- 環境情報（OS、Pythonバージョンなど）を含める

### 機能要望

- 機能の目的と用途を説明
- 実装案があれば提案
- 関連するイシューがあればリンク

## ライセンス

このプロジェクトはMITライセンスの下で公開されています。貢献するコードも同じライセンスの下で公開されることに同意してください。

皆様の貢献をお待ちしています！
