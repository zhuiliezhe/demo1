import markdown
import os

SOURCE_FILE = '/Users/xhh/demo1/project_quotation_analysis.md'
TARGET_FILE = '/Users/xhh/demo1/Project_Quotation_Analysis.doc'

def convert_to_doc():
    if not os.path.exists(SOURCE_FILE):
        print(f"Error: Source file not found: {SOURCE_FILE}")
        return

    with open(SOURCE_FILE, 'r', encoding='utf-8') as f:
        md_content = f.read()

    # Convert to HTML
    html_content = markdown.markdown(md_content, extensions=['tables'])

    # Add Word-friendly CSS and wrapper
    # MsoNormalTable etc helps Word recognize standard styling
    full_doc = f"""<html xmlns:o='urn:schemas-microsoft-com:office:office' xmlns:w='urn:schemas-microsoft-com:office:word' xmlns='http://www.w3.org/TR/REC-html40'>
<head>
    <meta charset="utf-8">
    <title>Project Quotation Analysis</title>
    <style>
        body {{
            font-family: 'Calibri', 'Arial', sans-serif;
            font-size: 11pt;
            line-height: 1.5;
        }}
        h1 {{ font-size: 18pt; color: #2E74B5; border-bottom: 2px solid #2E74B5; padding-bottom: 5px; margin-top: 20px; }}
        h2 {{ font-size: 14pt; color: #2E74B5; margin-top: 15px; margin-bottom: 5px; }}
        h3 {{ font-size: 12pt; color: #1F4D78; font-weight: bold; margin-top: 10px; }}
        table {{ border-collapse: collapse; width: 100%; margin-top: 10px; margin-bottom: 10px; }}
        th {{ background-color: #D9E2F3; border: 1px solid #7B7B7B; padding: 5px; text-align: left; }}
        td {{ border: 1px solid #7B7B7B; padding: 5px; }}
        blockquote {{
            background-color: #f9f9f9;
            border-left: 5px solid #ccc;
            margin: 10px 0;
            padding: 10px;
        }}
        .code {{ font-family: 'Consolas', monospace; background-color: #eee; padding: 2px; }}
    </style>
</head>
<body>
    {html_content}
</body>
</html>
"""

    with open(TARGET_FILE, 'w', encoding='utf-8') as f:
        f.write(full_doc)

    print(f"Successfully generated Word-compatible file: {TARGET_FILE}")

if __name__ == '__main__':
    convert_to_doc()
