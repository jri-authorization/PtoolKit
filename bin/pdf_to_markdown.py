#!/usr/bin/env python3
"""
PDFファイルをマークダウン形式に変換するスクリプト。

機能:
- 直接テキスト抽出（PyPDF2）
- OCR処理（pdf2image + pytesseract）
- 複数の変換モード
- ログ機能
- ページ範囲指定

Requirements:
    pip install PyPDF2 pdf2image pytesseract pillow
"""

import os
import sys
import argparse
from typing import List, Optional, Tuple
import PyPDF2
from pdf2image import convert_from_path
import pytesseract
from PIL import Image
import re

class PDFToMarkdownConverter:
    """PDFファイルをマークダウンに変換するクラス"""

    def __init__(self, input_path: str, output_path: str, 
                 start_page: Optional[int] = None, end_page: Optional[int] = None,
                 mode: str = "auto", enable_logging: bool = True):
        """
        初期化メソッド

        Args:
            input_path (str): 入力PDFファイルのパス
            output_path (str): 出力マークダウンファイルのパス
            start_page (Optional[int]): 開始ページ番号
            end_page (Optional[int]): 終了ページ番号
            mode (str): 変換モード ("auto", "direct", "ocr", "simple")
            enable_logging (bool): ログ機能の有効/無効
        """
        self.input_path = input_path
        self.output_path = output_path
        self.start_page = start_page
        self.end_page = end_page
        self.mode = mode
        self.enable_logging = enable_logging
        self.temp_dir = "temp_images"

    def log(self, message: str) -> None:
        """
        ログ出力メソッド
        
        コンソールとファイルの両方にログを出力します。
        ログファイルは manual/md/pdf_conversion.log に保存されます。
        
        Args:
            message (str): 出力するログメッセージ
        """
        if self.enable_logging:
            print(f"[LOG] {message}")
            try:
                # ログディレクトリが存在しない場合は作成
                os.makedirs(os.path.dirname('manual/md/'), exist_ok=True)
                with open('manual/md/pdf_conversion.log', 'a', encoding='utf-8') as f:
                    f.write(f"[LOG] {message}\n")
            except Exception as e:
                print(f"[ERROR] Failed to write log: {e}")

    def create_temp_dir(self) -> None:
        """
        一時的な画像保存用ディレクトリを作成
        
        OCR処理で使用する一時画像ファイルを保存するための
        ディレクトリを作成します。既に存在する場合は何もしません。
        """
        if not os.path.exists(self.temp_dir):
            os.makedirs(self.temp_dir)

    def cleanup_temp_dir(self) -> None:
        """
        一時ディレクトリとファイルの削除
        
        OCR処理で作成された一時画像ファイルとディレクトリを
        完全に削除します。処理の最後に必ず呼び出してください。
        """
        if os.path.exists(self.temp_dir):
            for file in os.listdir(self.temp_dir):
                os.remove(os.path.join(self.temp_dir, file))
            os.rmdir(self.temp_dir)

    def extract_text_direct(self) -> List[str]:
        """
        直接テキスト抽出（PyPDF2のみ使用）

        Returns:
            List[str]: 各ページのテキスト
        """
        self.log("Using direct text extraction (PyPDF2)")
        text_pages = []
        
        try:
            with open(self.input_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                total_pages = len(pdf_reader.pages)
                self.log(f"Total pages in PDF: {total_pages}")
                
                start = self.start_page - 1 if self.start_page else 0
                end = self.end_page if self.end_page else total_pages
                
                self.log(f"Processing pages {start+1} to {end}")
                
                for i in range(start, end):
                    try:
                        text = pdf_reader.pages[i].extract_text()
                        if text and text.strip():
                            text_pages.append(text)
                            self.log(f"Page {i+1}: {len(text)} characters extracted")
                        else:
                            self.log(f"Page {i+1}: No text extracted")
                    except Exception as e:
                        self.log(f"Error extracting page {i+1}: {e}")
                        
        except Exception as e:
            self.log(f"Error reading PDF: {e}")
            
        self.log(f"Direct extraction: {len(text_pages)} pages of text")
        return text_pages

    def extract_text_ocr(self) -> List[str]:
        """
        OCRを使用したテキスト抽出

        Returns:
            List[str]: 各ページのテキスト
        """
        self.log("Using OCR text extraction")
        text_pages = []
        
        try:
            self.create_temp_dir()
            images = convert_from_path(
                self.input_path,
                output_folder=self.temp_dir,
                fmt="png",
                dpi=300,
                first_page=self.start_page,
                last_page=self.end_page
            )
            
            for i, image in enumerate(images):
                try:
                    text = pytesseract.image_to_string(image, lang='jpn+eng')
                    if text and text.strip():
                        text_pages.append(text)
                        self.log(f"OCR Page {i+1}: {len(text)} characters extracted")
                    else:
                        self.log(f"OCR Page {i+1}: No text extracted")
                except Exception as e:
                    self.log(f"OCR Error on page {i+1}: {e}")
                    
        except Exception as e:
            self.log(f"OCR Error: {e}")
        finally:
            self.cleanup_temp_dir()
            
        self.log(f"OCR extraction: {len(text_pages)} pages of text")
        return text_pages

    def process_text_to_markdown(self, text: str) -> str:
        """
        テキストをマークダウン形式に整形

        Args:
            text (str): 入力テキスト

        Returns:
            str: マークダウン形式のテキスト
        """
        self.log("Processing text to markdown format")
        
        # 見出しの処理
        text = re.sub(r'^Chapter\s+(\d+)\s*(.+)$', r'# \1. \2', text, flags=re.MULTILINE)
        text = re.sub(r'^(\d+\.\d+)\s+(.+)$', r'## \1 \2', text, flags=re.MULTILINE)
        
        # リストの処理
        text = re.sub(r'^\s*•\s*(.+)$', r'* \1', text, flags=re.MULTILINE)
        text = re.sub(r'^\s*(\d+)\.\s+(.+)$', r'\1. \2', text, flags=re.MULTILINE)

        # コードブロックの処理
        code_block_pattern = r'(?s)(?<=\n)(?:[ ]{4}|\t).*?(?=\n\S|$)'
        text = re.sub(code_block_pattern, lambda m: f'```\n{m.group().strip()}\n```', text)

        # 表の処理
        lines = text.split('\n')
        in_table = False
        processed_lines = []
        
        for line in lines:
            if '|' in line and not in_table:
                in_table = True
                # ヘッダー区切り行を追加
                header_separator = re.sub(r'[^|]', '-', line)
                processed_lines.append(line)
                processed_lines.append(header_separator)
            else:
                processed_lines.append(line)
                if in_table and '|' not in line:
                    in_table = False

        text = '\n'.join(processed_lines)

        # 余分な空行の削除
        text = re.sub(r'\n{3,}', '\n\n', text)

        return text

    def convert(self) -> bool:
        """
        PDFをマークダウンに変換するメイン処理

        Returns:
            bool: 変換成功/失敗
        """
        try:
            self.log("=== PDF to Markdown Conversion Started ===")
            self.log(f"Input: {self.input_path}")
            self.log(f"Output: {self.output_path}")
            self.log(f"Mode: {self.mode}")
            self.log(f"Pages: {self.start_page} to {self.end_page}")
            
            text_pages = []
            
            # モードに応じた変換処理
            if self.mode == "direct":
                text_pages = self.extract_text_direct()
            elif self.mode == "ocr":
                text_pages = self.extract_text_ocr()
            elif self.mode == "simple":
                text_pages = self.extract_text_direct()
            else:  # auto mode
                # まず直接抽出を試みる
                text_pages = self.extract_text_direct()
                
                # テキスト抽出が失敗した場合、OCRを使用
                if not text_pages or all(not page.strip() for page in text_pages):
                    self.log("Direct extraction failed. Trying OCR...")
                    text_pages = self.extract_text_ocr()

            if not text_pages:
                self.log("No text extracted from PDF")
                return False

            # マークダウン変換
            markdown_pages = []
            for i, page_text in enumerate(text_pages):
                markdown_text = self.process_text_to_markdown(page_text)
                markdown_pages.append(markdown_text)
                self.log(f"Processed page {i+1} to markdown")

            # 結果を結合
            final_markdown = "\n\n".join(markdown_pages)

            # ファイルに保存
            os.makedirs(os.path.dirname(self.output_path), exist_ok=True)
            with open(self.output_path, 'w', encoding='utf-8') as f:
                f.write(final_markdown)

            self.log(f"Conversion completed successfully: {self.output_path}")
            return True

        except Exception as e:
            self.log(f"Exception in conversion: {e}")
            return False

def main():
    parser = argparse.ArgumentParser(
        description='PDFファイルをマークダウンに変換します',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
変換モード:
  auto     - 自動選択（直接抽出→OCR）
  direct   - 直接テキスト抽出のみ（PyPDF2）
  ocr      - OCR処理のみ（pdf2image + pytesseract）
  simple   - 簡易モード（直接抽出、ログ最小）

使用例:
  python pdf_to_markdown.py input.pdf output.md
  python pdf_to_markdown.py input.pdf output.md --mode ocr --start-page 1 --end-page 10
  python pdf_to_markdown.py input.pdf output.md --mode simple --no-logging
        """
    )
    
    parser.add_argument('input_pdf', help='入力PDFファイルのパス')
    parser.add_argument('output_md', help='出力マークダウンファイルのパス')
    parser.add_argument('--start-page', type=int, help='開始ページ番号')
    parser.add_argument('--end-page', type=int, help='終了ページ番号')
    parser.add_argument('--mode', choices=['auto', 'direct', 'ocr', 'simple'], 
                       default='auto', help='変換モード（デフォルト: auto）')
    parser.add_argument('--no-logging', action='store_true', 
                       help='ログ機能を無効にする')
    
    args = parser.parse_args()
    
    # 起動ログ
    if not args.no_logging:
        print("[BOOT] PDF to Markdown converter started")
        print(f"[BOOT] Mode: {args.mode}")
        print(f"[BOOT] Input: {args.input_pdf}")
        print(f"[BOOT] Output: {args.output_md}")
    
    # 変換実行
    converter = PDFToMarkdownConverter(
        args.input_pdf,
        args.output_md,
        args.start_page,
        args.end_page,
        args.mode,
        not args.no_logging
    )
    
    success = converter.convert()
    
    if not args.no_logging:
        print(f"[RESULT] Conversion {'succeeded' if success else 'failed'}")
    
    return 0 if success else 1

if __name__ == "__main__":
    sys.exit(main())
