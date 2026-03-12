from setuptools import setup, find_packages

# パッケージは PtoolKit/PtoolKit/ 以下。pip install -e . でどこからでも from PtoolKit import 可能に
setup(
    name="PtoolKit",
    version="1.0.0",
    package_dir={"": "PtoolKit"},
    packages=find_packages(where="PtoolKit"),
    package_data={
        'PtoolKit': [
            'dll/*.dll',
            'dll/*.h',
            'dll/*.so',
            'macros/*.tacl',
        ],
    },
    # PtoolKit 本体（RECEIVE, TsmpServer, Enscribe 等）は追加依存なし。PDF 変換はオプション
    install_requires=[],
    extras_require={
        'pdf': [  # bin/pdf_to_markdown.py および pdf2md コマンド用（必要な場合のみ）
            'PyPDF2',
            'pdf2image',
            'pytesseract',
        ],
    },
    author="The Japan Research Institute, Limited",
    description="NonStop ServerのPATHMONサーバーとの通信を行うためのPythonパッケージ",
    long_description="""
    PtoolKitは、NonStop ServerのPATHMONサーバーとの通信を行うためのPythonパッケージです。
    
    主な機能：
    - PATHSENDプロトコルを使用したサーバー通信
    - エラー情報の取得と管理
    - タイムアウト設定
    - PDFマニュアルのマークダウン変換
    
    このパッケージは、NonStop Serverとの効率的な通信を実現し、
    開発者がより簡単にPATHMONサーバーとの連携を行えるようにします。
    """,
    long_description_content_type="text/markdown",
    python_requires=">=3.6",
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "Topic :: System :: Networking",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.6",
        "Programming Language :: Python :: 3.7",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Operating System :: Microsoft :: Windows",
        "License :: OSI Approved :: MIT License",
    ],
    keywords="nonstop, pathmon, pathsend, tandem, guardian",
    project_urls={
        "Documentation": "https://github.com/jri-authorization/PtoolKit/docs",
        "Source": "https://github.com/jri-authorization/PtoolKit",
        "Tracker": "https://github.com/jri-authorization/PtoolKit/issues",
    },
    entry_points={
        'console_scripts': [
            'pdf2md=bin.pdf_to_markdown:main',  # PDFからマークダウンへの変換コマンド
        ],
    },
    include_package_data=True,
    zip_safe=False,  # DLLを使用するため、zip形式での配布は不可
)
