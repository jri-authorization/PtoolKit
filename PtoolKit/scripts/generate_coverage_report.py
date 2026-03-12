#!/usr/bin/env python3
"""
Custom coverage report generator for PtoolKit
Generates a clean HTML report with only the target files
"""

import os
import sys
import subprocess
import json
from pathlib import Path

def get_coverage_data():
    """Get coverage data from coverage.py"""
    # Check if .coveragerc exists, if not use default settings
    rcfile_args = []
    if os.path.exists('.coveragerc'):
        rcfile_args = ['--rcfile=.coveragerc']
    
    # Run coverage to get JSON data
    result = subprocess.run([
        sys.executable, '-m', 'coverage', 'json'
    ] + rcfile_args, stdout=subprocess.PIPE, stderr=subprocess.PIPE, universal_newlines=True)
    
    if result.returncode != 0:
        print(f"Error running coverage: {result.stderr}")
        return None
    
    # Read the JSON data
    if not os.path.exists('coverage.json'):
        print("Error: coverage.json not found")
        return None
        
    with open('coverage.json', 'r') as f:
        return json.load(f)

def generate_html_report():
    """Generate custom HTML report"""
    coverage_data = get_coverage_data()
    if not coverage_data:
        return
    
    # Target files (only the 7 main Python files)
    # Check both possible paths in coverage data (Windows uses backslashes)
    target_files = [
        'PtoolKit/PtoolKit/current.py',
        'PtoolKit/PtoolKit/enscribe.py', 
        'PtoolKit/PtoolKit/process.py',
        'PtoolKit/PtoolKit/receive.py',
        'PtoolKit/PtoolKit/sqlmp.py',
        'PtoolKit/PtoolKit/tacl_tool.py',
        'PtoolKit/PtoolKit/tsmp_server.py'
    ]
    
    # Windows path versions (with backslashes)
    windows_target_files = [
        'PtoolKit\\PtoolKit\\current.py',
        'PtoolKit\\PtoolKit\\enscribe.py', 
        'PtoolKit\\PtoolKit\\process.py',
        'PtoolKit\\PtoolKit\\receive.py',
        'PtoolKit\\PtoolKit\\sqlmp.py',
        'PtoolKit\\PtoolKit\\tacl_tool.py',
        'PtoolKit\\PtoolKit\\tsmp_server.py'
    ]
    
    # Also check for files without the PtoolKit/PtoolKit prefix
    alternative_files = [
        'current.py',
        'enscribe.py', 
        'process.py',
        'receive.py',
        'sqlmp.py',
        'tacl_tool.py',
        'tsmp_server.py'
    ]
    
    # Create htmlcov directory
    os.makedirs('htmlcov', exist_ok=True)
    
    # Find actual files in coverage data
    actual_files = []
    all_target_files = target_files + windows_target_files + alternative_files
    
    for file_path in all_target_files:
        if file_path in coverage_data['files']:
            if file_path not in actual_files:  # Avoid duplicates
                actual_files.append(file_path)
                print(f"Found: {file_path}")
    
    # Check if we found all expected files
    expected_count = 7
    if len(actual_files) < expected_count:
        print(f"Warning: Only found {len(actual_files)} files, expected {expected_count}")
        print("Available files in coverage data:")
        for key in coverage_data['files'].keys():
            print(f"  {key}")
    else:
        print(f"Successfully found all {len(actual_files)} files")
    
    # Generate main index.html
    generate_index_html(coverage_data, actual_files)
    
    # Generate individual file reports
    for file_path in actual_files:
        print(f"Generating report for {file_path}")
        generate_file_html(coverage_data['files'][file_path], file_path)
    
    # Copy CSS and JS files from coverage
    copy_coverage_assets()
    
    print("Custom coverage report generated in htmlcov/")

def generate_index_html(coverage_data, actual_files):
    """Generate the main index.html file"""
    total_statements = 0
    total_missing = 0
    file_data = []
    
    for file_path in actual_files:
        if file_path in coverage_data['files']:
            file_info = coverage_data['files'][file_path]
            statements = file_info['summary']['num_statements']
            missing = file_info['summary']['missing_lines']
            coverage_percent = file_info['summary']['percent_covered']
            
            total_statements += statements
            total_missing += missing
            
            file_data.append({
                'path': file_path,
                'name': os.path.basename(file_path),
                'statements': statements,
                'missing': missing,
                'coverage': coverage_percent
            })
    
    overall_coverage = ((total_statements - total_missing) / total_statements * 100) if total_statements > 0 else 0
    
    html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>PtoolKit Coverage Report</title>
    <link rel="stylesheet" href="style.css" type="text/css">
</head>
<body>
    <header>
        <div class="content">
            <h1>PtoolKit Coverage Report</h1>
            <div class="coverage-summary">
                <span class="coverage-percent">{overall_coverage:.1f}%</span>
                <span class="coverage-details">
                    {total_statements - total_missing} / {total_statements} statements covered
                </span>
            </div>
        </div>
    </header>
    
    <main>
        <div class="content">
            <h2>Target Files</h2>
            <p class="description">
                Coverage report for PtoolKit core Python files (7 files)
            </p>
            
            <table class="coverage-table">
                <thead>
                    <tr>
                        <th>File</th>
                        <th>Statements</th>
                        <th>Missing</th>
                        <th>Coverage</th>
                    </tr>
                </thead>
                <tbody>"""
    
    for file_info in file_data:
        coverage_class = "high" if file_info['coverage'] >= 90 else "medium" if file_info['coverage'] >= 80 else "low"
        html_content += f"""
                    <tr>
                        <td><a href="{file_info['name'].replace('.py', '.html')}">{file_info['name']}</a></td>
                        <td>{file_info['statements']}</td>
                        <td>{file_info['missing']}</td>
                        <td><span class="coverage-{coverage_class}">{file_info['coverage']:.1f}%</span></td>
                    </tr>"""
    
    html_content += """
                </tbody>
            </table>
            
            <div class="legend">
                <h3>Coverage Legend</h3>
                <ul>
                    <li><span class="coverage-high">90%+</span> - Excellent coverage</li>
                    <li><span class="coverage-medium">80-89%</span> - Good coverage</li>
                    <li><span class="coverage-low">&lt;80%</span> - Needs improvement</li>
                </ul>
            </div>
        </div>
    </main>
</body>
</html>"""
    
    with open('htmlcov/index.html', 'w', encoding='utf-8') as f:
        f.write(html_content)

def generate_file_html(file_data, file_path):
    """Generate individual file HTML report"""
    filename = os.path.basename(file_path)
    html_filename = filename.replace('.py', '.html')
    
    statements = file_data['summary']['num_statements']
    missing = file_data['summary']['missing_lines']
    coverage_percent = file_data['summary']['percent_covered']
    
    # Read the actual file content
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()
    except FileNotFoundError:
        print(f"Warning: Could not read file {file_path}")
        lines = []
    
    html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{filename} - Coverage Report</title>
    <link rel="stylesheet" href="style.css" type="text/css">
</head>
<body>
    <header>
        <div class="content">
            <h1><a href="index.html">← Back to Index</a> {filename}</h1>
            <div class="coverage-summary">
                <span class="coverage-percent">{coverage_percent:.1f}%</span>
                <span class="coverage-details">
                    {statements - missing} / {statements} statements covered
                </span>
            </div>
        </div>
    </header>
    
    <main>
        <div class="content">
            <h2>Source Code</h2>
            <div class="source-code">"""
    
    for i, line in enumerate(lines, 1):
        line_num = str(i).rjust(3)
        line_content = line.rstrip()
        
        # Check if line is missing coverage
        is_missing = i in file_data.get('missing_lines', [])
        line_class = "missing" if is_missing else "covered" if line_content.strip() else "empty"
        
        html_content += f"""
                <div class="line {line_class}">
                    <span class="line-number">{line_num}</span>
                    <span class="line-content">{line_content}</span>
                </div>"""
    
    html_content += """
            </div>
        </div>
    </main>
</body>
</html>"""
    
    with open(f'htmlcov/{html_filename}', 'w', encoding='utf-8') as f:
        f.write(html_content)

def copy_coverage_assets():
    """Copy CSS and other assets from coverage"""
    # Generate a simple CSS file
    css_content = """/* PtoolKit Coverage Report Styles */
body {
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    margin: 0;
    padding: 0;
    background-color: #f5f5f5;
    color: #333;
}

header {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    padding: 2rem 0;
    box-shadow: 0 2px 10px rgba(0,0,0,0.1);
}

.content {
    max-width: 1200px;
    margin: 0 auto;
    padding: 0 2rem;
}

h1 {
    margin: 0 0 1rem 0;
    font-size: 2.5rem;
    font-weight: 300;
}

h1 a {
    color: white;
    text-decoration: none;
    font-size: 1rem;
    margin-right: 1rem;
}

.coverage-summary {
    display: flex;
    align-items: center;
    gap: 1rem;
}

.coverage-percent {
    font-size: 3rem;
    font-weight: bold;
    text-shadow: 0 2px 4px rgba(0,0,0,0.3);
}

.coverage-details {
    font-size: 1.2rem;
    opacity: 0.9;
}

main {
    padding: 2rem 0;
}

h2 {
    color: #444;
    margin-bottom: 1rem;
    font-weight: 400;
}

.description {
    color: #666;
    margin-bottom: 2rem;
    font-size: 1.1rem;
}

.coverage-table {
    width: 100%;
    border-collapse: collapse;
    background: white;
    border-radius: 8px;
    overflow: hidden;
    box-shadow: 0 2px 10px rgba(0,0,0,0.1);
}

.coverage-table th,
.coverage-table td {
    padding: 1rem;
    text-align: left;
    border-bottom: 1px solid #eee;
}

.coverage-table th {
    background-color: #f8f9fa;
    font-weight: 600;
    color: #555;
}

.coverage-table tr:hover {
    background-color: #f8f9fa;
}

.coverage-table a {
    color: #667eea;
    text-decoration: none;
    font-weight: 500;
}

.coverage-table a:hover {
    text-decoration: underline;
}

.coverage-high {
    color: #28a745;
    font-weight: bold;
}

.coverage-medium {
    color: #ffc107;
    font-weight: bold;
}

.coverage-low {
    color: #dc3545;
    font-weight: bold;
}

.legend {
    margin-top: 2rem;
    padding: 1.5rem;
    background: white;
    border-radius: 8px;
    box-shadow: 0 2px 10px rgba(0,0,0,0.1);
}

.legend h3 {
    margin-top: 0;
    color: #444;
}

.legend ul {
    list-style: none;
    padding: 0;
}

.legend li {
    padding: 0.5rem 0;
    display: flex;
    align-items: center;
    gap: 0.5rem;
}

.source-code {
    background: white;
    border-radius: 8px;
    overflow: hidden;
    box-shadow: 0 2px 10px rgba(0,0,0,0.1);
    font-family: 'Monaco', 'Menlo', 'Ubuntu Mono', monospace;
    font-size: 14px;
    line-height: 1.5;
}

.line {
    display: flex;
    min-height: 1.5em;
}

.line-number {
    background-color: #f8f9fa;
    color: #666;
    padding: 0 1rem;
    border-right: 1px solid #eee;
    user-select: none;
    min-width: 3rem;
    text-align: right;
}

.line-content {
    padding: 0 1rem;
    flex: 1;
    white-space: pre;
}

.line.missing {
    background-color: #ffe6e6;
}

.line.missing .line-number {
    background-color: #ffcccc;
    color: #d63384;
    font-weight: bold;
}

.line.covered {
    background-color: #e6ffe6;
}

.line.empty {
    background-color: #f8f9fa;
}

.line.empty .line-content {
    color: #999;
}
"""
    
    with open('htmlcov/style.css', 'w', encoding='utf-8') as f:
        f.write(css_content)

if __name__ == "__main__":
    generate_html_report()
