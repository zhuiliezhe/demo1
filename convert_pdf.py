
import markdown
from xhtml2pdf import pisa
import os

source_file = '/Users/xhh/.gemini/antigravity/brain/a5449c07-0ee3-4290-a9bf-bcc392163959/project_business_proposal_zh.md'
output_file = '/Users/xhh/demo1/project_business_proposal_zh.pdf'

def convert_to_pdf(source_path, output_path):
    print(f"Reading {source_path}...")
    with open(source_path, 'r', encoding='utf-8') as f:
        text = f.read()

    # Convert MD to HTML
    print("Converting Markdown to HTML...")
    html_content = markdown.markdown(text, extensions=['tables', 'fenced_code'])

    # Add style for PDF
    # Note: Chinese support requires checking for fonts.
    # Trying to find a common mac font.
    font_path = "/System/Library/Fonts/PingFang.ttc"
    font_css = ""
    if os.path.exists(font_path):
        font_css = f"""
            @font-face {{
                font-family: "PingFang";
                src: url("{font_path}");
            }}
            body {{
                font-family: "PingFang", sans-serif;
            }}
        """
    else:
        # Fallback to Arial Unicode if possible or just standard
        font_css = """
            body { font-family: sans-serif; }
        """

    full_html = f"""
    <html>
    <head>
    <meta http-equiv="Content-Type" content="text/html; charset=utf-8">
    <style>
        {font_css}
        img {{
            max-width: 100%;
            height: auto;
        }}
        table {{
            border-collapse: collapse;
            width: 100%;
        }}
        th, td {{
            border: 1px solid #ddd;
            padding: 8px;
        }}
        th {{
            background-color: #f2f2f2;
        }}
        h1, h2, h3 {{
            color: #333;
        }}
    </style>
    </head>
    <body>
    {html_content}
    </body>
    </html>
    """
    
    # Save HTML debug
    with open('/Users/xhh/demo1/debug_output.html', 'w', encoding='utf-8') as f:
        f.write(full_html)

    # Convert to PDF
    print(f"Generating PDF to {output_path}...")
    with open(output_path, "wb") as result_file:
        pisa_status = pisa.CreatePDF(
            full_html,
            dest=result_file,
            encoding='utf-8'
        )

    if pisa_status.err:
        print(f"Error: {pisa_status.err}")
    else:
        print("Success!")

if __name__ == "__main__":
    convert_to_pdf(source_file, output_file)
