"""
修复所有账单通知模板，添加正确的占位符并应用样式（统一字体大小、占位符下划线）
"""
from docx import Document
from docx.shared import Pt, RGBColor
from docx.enum.text import WD_UNDERLINE
import os
import re

# Standard font size for body text (Si Hao ~ 14pt)
STANDARD_FONT_SIZE = Pt(14)

def apply_formatting(para, text=None):
    """
    Clears existing runs in the paragraph and repopulates them based on 'text'.
    Applies standard font size to all runs.
    Applies single underline to runs matching the placeholder pattern {{ ... }}.
    If text is None, it uses the existing paragraph text but re-formats it.
    """
    if text is None:
        text = para.text
    
    # regex to capture placeholders
    # Group capture () keeps the delimiter in the split list
    parts = re.split(r'(\{\{.*?\}\})', text)
    
    # Clear existing runs
    for run in para.runs:
        run._element.getparent().remove(run._element) # Remove parsing xml avoids leaving empty runs
    
    # Rebuild runs
    for part in parts:
        if not part:
            continue
            
        run = para.add_run(part)
        run.font.size = STANDARD_FONT_SIZE
        # Optional: Set font name if needed, e.g., run.font.name = 'FangSong'
        
        # Check if placeholder
        if part.strip().startswith('{{') and part.strip().endswith('}}'):
            run.font.underline = WD_UNDERLINE.SINGLE
            # highlight somewhat? No, simple underline as requested.

def fix_template(template_path, template_type):
    """修复模板，将空白替换为占位符，并统一格式"""
    print(f"\n修复模板: {template_path}")
    doc = Document(template_path)
    fixed_count = 0
    
    # Collect all places to process: body paragraphs + table paragraphs
    all_paragraphs = list(doc.paragraphs)
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                all_paragraphs.extend(cell.paragraphs)
    
    for para in all_paragraphs:
        text = para.text
        if not text.strip():
            continue
            
        new_text = None
        
        # ========== 通用替换 ==========
        
        # 客户名称 - 各种格式
        if '尊敬的' in text and '：' in text and '{{' not in text:
            new_text = '尊敬的{{ customer_name }}：'
        
        # 违约金通知单开头
        if text.strip().startswith('：') and '{{' not in text:
            new_text = '{{ customer_name }}：'
        
        # ========== 缴费通知单 ==========
        
        if template_type in ['rent_notice', 'property_notice']:
            # 物业费通知单表格内容
            if '商户名称' in text and '合同面积' in text and '{{' not in text:
                new_text = '商户名称：{{ customer_name }} 合同面积：{{ area }}平方米 本期缴款方式：{{ payment_method }} 收费标准：{{ unit_price }}元/平方米/月'
            
            if '本次应缴日期' in text and '{{' not in text:
                new_text = '本次应缴日期：{{ deadline }} 本次应缴期间：{{ period }}'
            
            if '月物业费' in text and '元' in text and len(text) < 50 and '{{' not in text:
                new_text = '月物业费：{{ amount_total }}元'
            
            if '本期应缴物业费' in text and '{{' not in text:
                new_text = '本期应缴物业费：{{ amount_total }}元（大写：{{ amount_cn }}）'
            
            if '单位名称：' in text and '账' in text and '{{' not in text:
                new_text = '单位名称：{{ company_name }} 账号：{{ bank_account }} 开户行：{{ bank_name }}'
            
            if '客户签字：' in text and '签字时间' in text and '{{' not in text:
                new_text = '客户签字：{{ sign_date }} 签字时间：{{ today_cn }}'
            
            # 租金通知单
            if '【上期租金缴费截止日期】' in text and '{{' not in text:
                new_text = '【上期租金缴费截止日期】：{{ date_1 }}。【本期租金缴费日期】：{{ date_2 }}。'
            
            if '即自' in text and '贵方应缴租金共计' in text and '{{' not in text:
                new_text = '即自{{ period }}，贵方应缴租金共计：{{ amount_total }}元（大写：{{ amount_cn }}）。'
            
            if '签收日期：' in text and '通知日期：' in text and '{{' not in text:
                new_text = '签收日期：{{ sign_date }}  通知日期：{{ today_cn }}'
        
        # ========== 违约告知书 ==========
        
        if template_type in ['rent_breach', 'property_breach']:
            if '我司已于' in text and '向贵方送达' in text and '{{' not in text:
                fee_type = '房租' if template_type == 'rent_breach' else '物业费'
                new_text = f'我司已于{{{{ notice_date }}}}向贵方送达《{fee_type}缴费通知单》，相关事宜贵方已知悉，但贵方未按照通知的时间缴纳相应费用，已构成违约情况。根据合同约定，现将具体事宜告知如下：'
            
            if '贵方应于' in text and '清缴完所欠' in text and '{{' not in text:
                fee_type = '租金' if template_type == 'rent_breach' else '物业费'
                new_text = f'3、贵方应于{{{{ payment_deadline }}}}下午 17：00 前，清缴完所欠{fee_type}{{{{ amount_total }}}}元。'
        
        # ========== 违约金通知单 ==========
        
        if template_type in ['rent_penalty', 'property_penalty']:
            if '我司于' in text and '向贵方送达' in text and '缴费通知单' in text and '{{' not in text:
                fee_type = '房租' if template_type == 'rent_penalty' else '物业费'
                new_text = f'我司于{{{{ date_1 }}}}向贵方送达《{fee_type}缴费通知单》，相关事宜贵方已知悉，但贵方未按照通知的时间缴纳相应费用。'
            
            if '我司向贵方送达《违约情况告知书》' in text and '{{' not in text:
                fee_type = '房租' if template_type == 'rent_penalty' else '物业费'
                new_text = f'{{{{ date_2 }}}}我司向贵方送达《违约情况告知书》，告知贵方应于{{{{ payment_deadline }}}}下午17：00前清缴完所欠{fee_type}。'
            
            if '贵方于' in text and '缴纳我司' in text and '{{' not in text:
                fee_type = '房租费用' if template_type == 'rent_penalty' else '物业费'
                new_text = f'贵方于{{{{ pay_date_1 }}}}缴纳我司{fee_type}{{{{ amount_1 }}}}元，于{{{{ pay_date_2 }}}}清缴欠付我司{fee_type}{{{{ amount_2 }}}}元。'
            
            if '期间共产生违约金金额为' in text and '{{' not in text:
                new_text = '但根据合同约定，贵方已构成实际违约，{{ violation_period }}期间共产生违约金金额为{{ penalty_amount }}元（大写：{{ penalty_cn }}），请贵方尽快缴纳违约金。'
            
            if '项目部' in text and '年' in text and '月' in text and '日' in text and '{{' not in text:
                new_text = '睿思空间 项目部 {{ today_cn }}'
        
        # Apply formatting (either with new text or existing text)
        # Note: If new_text occurred, it fixes the placeholder logic.
        # Even if NO new_text, checking if '{{' is in text allows us to format existing placeholders.
        # The user said "All template body text size inconsistent", so we should apply standard size to ALL body text.
        # BUT we must be careful not to ruin headings.
        # Headings usually have concise text. Body text is longer.
        # Or, we can just trust the user's "Body text" request and apply to everything that isn't a likely title.
        # Simple heuristic: If it has '{{' OR if it was one of the replaced lines, we definitely format it.
        # For other lines, if we force 14pt, we might shrink the title.
        # Safe bet: Only format lines with placeholders OR lines we just fixed.
        
        should_format = False
        if new_text:
            text = new_text
            should_format = True
            fixed_count += 1
            print(f'  Fixed content: {text[:40]}...')
        elif '{{' in text:
             should_format = True
             print(f'  Formatting existing placeholder: {text[:40]}...')
        
        if should_format:
            apply_formatting(para, text)

    doc.save(template_path)
    print(f'  处理完成，已保存!')

# 修复所有模板
templates = [
    ('media/templates/租金缴费通知单_带占位符.docx', 'rent_notice'),
    ('media/templates/物业费缴费通知单_带占位符.docx', 'property_notice'),
    ('media/templates/租金违约情况告知书_带占位符.docx', 'rent_breach'),
    ('media/templates/物业费违约情况告知书_带占位符.docx', 'property_breach'),
    ('media/templates/租金违约金通知单_带占位符.docx', 'rent_penalty'),
    ('media/templates/物业费违约金通知单_带占位符.docx', 'property_penalty'),
]

for path, ttype in templates:
    if os.path.exists(path):
        fix_template(path, ttype)
    else:
        print(f"模板不存在: {path}")

print("\n\n所有模板修复完成!")
