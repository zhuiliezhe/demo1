
import docx
import sys
import re

def fix_docx(input_path, output_path):
    doc = docx.Document(input_path)
    
    # Define replacement rules (Regex pattern to find, and new text)
    rules = [
        (r'尊敬的客户：\s*', '尊敬的客户： {{ customer_name }} '),
        (r'【上期租金缴费截止日期】：\s*年\s*月\s*日', '【上期租金缴费截止日期】： {{ period_start }} '),
        (r'【本期租金缴费日期】：\s*年\s*月\s*日', '【本期租金缴费日期】： {{ period_end }} '),
        (r'即自\s*年\s*月\s*日至\s*年\s*月\s*日', '即自 {{ period_start }} 至 {{ period_end }} '),
        (r'贵方应缴租金共计：\s*元', '贵方应缴租金共计： {{ amount_total }} 元 ({{ amount_cn }}) '),
        (r'通知日期：\s*年\s*月\s*日', '通知日期： {{ today }} '),
        (r'公    司：（盖章）', '公    司： {{ company_name }} （盖章）'),
    ]

    for p in doc.paragraphs:
        for pattern, replacement in rules:
            if re.search(pattern, p.text):
                # Simple replacement for demonstration. 
                # In real scenario, might need to preserve formatting of runs.
                new_text = re.sub(pattern, replacement, p.text)
                p.text = new_text
                print(f"Fixed paragraph: {new_text[:50]}...")

    doc.save(output_path)
    print(f"Saved fixed template to {output_path}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python fix_template.py <input_docx>")
        sys.exit(1)
    
    inp = sys.argv[1]
    out = inp.replace('.docx', '_tagged.docx')
    fix_docx(inp, out)
