# NonStop Server Python Toolkit

## 概要

PtoolKitは、HPE NonStopサーバー向けの開発ツールキットです。プロセス間通信、EnscribeファイルIO、TACL操作などのNonStop環境での開発を支援するPythonライブラリを提供します。

## プロジェクト構造

```
PtoolKit/
├── PtoolKit/                    # メインライブラリディレクトリ
│   ├── PtoolKit/               # Pythonライブラリの実装
│   │   ├── dll/                # C言語で実装されたDLLソースコード
│   │   ├── macros/             # ライブラリが使用するTACLマクロファイル
│   │   ├── examples/           # 使用例
│   │   ├── tests/              # テストコード
│   │   ├── *.py                # メインライブラリファイル
│   ├── build/                  # 共有ライブラリのビルドスクリプト
│   ├── htmlcov/                # カバレッジレポート（HTML、gitignore対象）
│   └── scripts/                # カバレッジ生成スクリプト
├── bin/                        # PDFをマークダウンへ変換するスクリプト
├── docs/                       # APIリファレンス
├── manual/                     # NonStop公式マニュアル (必要に応じてローカル開発環境のみ作成)
├── setup.py                    # パッケージ設定
├── requirements.txt            # 依存関係
└── README.md                   # このファイル
```

## インストール

1. **プロジェクトの取得**:
   ```bash
   git clone https://github.com/jri-authorization/PtoolKit.git
   cd PtoolKit
   ```

2. **NonStopサーバーへのアップロード**:
   - FTP等を使用してNonStopサーバーにプロジェクト全体をアップロード
   - アップロード先: 任意のディレクトリ（例: `/home/user/PtoolKit`）

## ビルド方法

1. **ビルド実行**:
   ```bash
   cd PtoolKit/PtoolKit/build
   chmod +x build_jriext.sh
   ./build_jriext.sh
   ```


2. **結果確認**:
   - `PtoolKit/PtoolKit/dll/jriext.so`が生成されます

## 使用方法

### インストール（推奨: どこからでも利用可能になります）

**setup.py があるディレクトリ（プロジェクトルート）**で次を実行してください。

```bash
# 例: リポジトリを clone した場合
git clone https://github.com/jri-authorization/PtoolKit.git
cd PtoolKit              # setup.py があるフォルダへ移動
pip3 install -e .
```

- PtoolKit 本体（RECEIVE, TsmpServer, Process, Enscribe 等）の利用には**追加の Python パッケージは不要**です。
- **PDF を Markdown に変換する**（`bin/pdf_to_markdown.py` や `pdf2md` コマンド）機能だけを使う場合は、次で PDF 用の依存関係を追加できます。
  ```bash
  pip3 install -e ".[pdf]"
  ```

インストール後は**任意のディレクトリ**から PtoolKit を利用できます。

```python
from PtoolKit import RECEIVE, TsmpServer, Process, Enscribe, Current, SQLMP, TACL

receive = RECEIVE()
receive.open()
# ...
receive.close()
```

**NonStop 上で jriext.so を使う場合**は、サーバーにプロジェクトを配置したうえで `build_jriext.sh` を実行して共有ライブラリをビルドしてください（[ビルド方法](#ビルド方法)参照）。

詳細な使用方法は、APIリファレンス（`docs/index.html`）を参照してください。

## Manual取得について

### Manual取得・変換手順
HPEマニュアルは以下の方法でマークダウン形式へ変換できます。AIエディタなどで使用する場合に利用してください。：

1. 必要なマニュアルをダウンロード
2. `manual/`フォルダを作成し、ダウンロードしたファイルを配置
3. PDFをMarkdownに変換（AI読み込み用）  
   **注意**: PDF 変換を使う場合は、事前に `pip3 install -e ".[pdf]"` で PDF 用の依存関係をインストールしてください。
   ```bash
   # 基本的な変換（全ページ）
   python bin/pdf_to_markdown.py manual/manual.pdf manual/md/manual.md
   
   # ページ範囲を指定して変換
   python bin/pdf_to_markdown.py manual/manual.pdf manual/md/manual.md --start-page 1 --end-page 50
   
   # 変換モードを指定（auto, direct, ocr, simple）
   python bin/pdf_to_markdown.py manual/manual.pdf manual/md/manual.md --mode ocr
   
   # 複数ファイルの一括変換（スクリプト実行）
   python bin/pdf_to_markdown.py manual/
   ```
4. 変換されたMarkdownファイルは`manual/md/`フォルダに生成されます

## 開発環境

### 必要な環境
- Python3
- HPE NonStopサーバー環境
- TACL/Guardian環境
- c89コンパイラ（jriext.soビルド用）

### テスト実行

#### 実行するディレクトリ
**setup.py があるディレクトリ（プロジェクトルート）**で pytest を実行してください。  
（インストール時と同じディレクトリです。）

#### 必要なライブラリ
テスト実行前に、次のライブラリをインストールしてください。

```bash
pip3 install pytest
```

カバレッジレポートも取得する場合：

```bash
pip3 install pytest pytest-cov
```

一括で入れる場合（`requirements.txt` にテスト用依存も含まれています）：

```bash
pip3 install -r requirements.txt
```

#### テスト実行
```bash
# setup.py があるディレクトリで実行
python3 -m pytest -v
```

#### カスタムカバレッジレポートの生成
テスト実行後、より詳細なカスタムカバレッジレポートを生成するには：

```bash
# 1. まずテストを実行してカバレッジデータを生成（pytest-cov 要インストール）
python3 -m pytest -v --cov=PtoolKit --cov-report=xml:coverage.xml

# 2. カスタムカバレッジレポートの生成
python3 PtoolKit/scripts/generate_coverage_report.py
```

#### カバレッジレポートの確認
- **HTMLレポート**: `htmlcov/index.html`をWebブラウザで開く
- **詳細レポート**: 各ファイルの詳細なカバレッジ情報を確認可能

## ライセンス

Copyright (c) 2026 The Japan Research Institute, Limited.  
最終更新: 2026年  
このプロジェクトはMITライセンスの下で公開されています。