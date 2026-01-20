
import markdown
import os

source_file = '/Users/xhh/.gemini/antigravity/brain/a5449c07-0ee3-4290-a9bf-bcc392163959/project_business_proposal_zh.md'
output_file = '/Users/xhh/demo1/project_business_proposal_zh.html'

def convert_to_html(source_path, output_path):
    print(f"Reading {source_path}...")
    with open(source_path, 'r', encoding='utf-8') as f:
        text = f.read()

    # Convert MD to HTML
    print("Converting Markdown to HTML...")
    # Using extra extensions for better rendering
    html_content = markdown.markdown(text, extensions=['tables', 'fenced_code', 'toc'])

    full_html = f"""
    <!DOCTYPE html>
    <html>
    <head>
    <meta http-equiv="Content-Type" content="text/html; charset=utf-8">
    <title>Business Proposal</title>
    <style>
        body {{
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", sans-serif;
            line-height: 1.6;
            max-width: 900px;
            margin: 0 auto;
            padding: 40px;
            color: #333;
        }}
        img {{
            max-width: 100%;
            height: auto;
            border-radius: 8px;
            box-shadow: 0 4px 12px rgba(0,0,0,0.1);
            margin: 20px 0;
        }}
        table {{
            border-collapse: collapse;
            width: 100%;
            margin: 20px 0;
        }}
        th, td {{
            border: 1px solid #ddd;
            padding: 12px;
            text-align: left;
        }}
        th {{
            background-color: #f8f9fa;
        }}
        h1 {{ border-bottom: 2px solid #eee; padding-bottom: 10px; }}
        h2 {{ border-bottom: 1px solid #eee; padding-bottom: 10px; margin-top: 40px; }}
        blockquote {{
            border-left: 4px solid #ddd;
            padding-left: 16px;
            margin-left: 0;
            color: #666;
        }}
        code {{
            background: #f4f4f4;
            padding: 2px 5px;
            border-radius: 4px;
        }}
    </style>
    </head>
    <body>
    {html_content}
    </body>
    </html>
    """
    
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(full_html)
    
    print(f"Success! Saved to {output_path}")

if __name__ == "__main__":
    convert_to_html(source_file, output_file)
