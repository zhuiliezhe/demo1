"""
完整修复物业费缴费通知单模板（表格格式）
添加所有缺失的占位符
"""
from docx import Document

doc = Document('media/templates/物业费缴费通知单_带占位符.docx')

# 修复表格中的占位符
for table in doc.tables:
    for row_idx, row in enumerate(table.rows):
        for cell_idx, cell in enumerate(row.cells):
            text = cell.text.strip()
            
            # 调试输出
            if text:
                print(f"Row {row_idx}, Cell {cell_idx}: '{text[:30]}'")
            
            # 商户名称
            if cell_idx == 1 and '商户名称' in row.cells[0].text:
                for para in cell.paragraphs:
                    for run in para.runs:
                        run.text = ''
                    if para.runs:
                        para.runs[0].text = '{{ customer_name }}'
                    else:
                        para.add_run('{{ customer_name }}')
                print('  -> Fixed: 商户名称')
            
            # 合同面积（平方米）
            if text == '平方米' or (cell_idx == 3 and '合同面积' in row.cells[2].text):
                for para in cell.paragraphs:
                    for run in para.runs:
                        run.text = ''
                    if para.runs:
                        para.runs[0].text = '{{ area }}平方米'
                    else:
                        para.add_run('{{ area }}平方米')
                print('  -> Fixed: 合同面积')
            
            # 本期缴款方式
            if cell_idx == 1 and '本期缴款方式' in row.cells[0].text:
                for para in cell.paragraphs:
                    for run in para.runs:
                        run.text = ''
                    if para.runs:
                        para.runs[0].text = '{{ payment_frequency }}'
                    else:
                        para.add_run('{{ payment_frequency }}')
                print('  -> Fixed: 本期缴款方式')
            
            # 收费标准
            if '元/平方米/月' in text:
                for para in cell.paragraphs:
                    for run in para.runs:
                        run.text = ''
                    if para.runs:
                        para.runs[0].text = '{{ unit_price }}元/平方米/月'
                    else:
                        para.add_run('{{ unit_price }}元/平方米/月')
                print('  -> Fixed: 收费标准')
            
            # 本次应缴日期
            if cell_idx == 1 and '本次应缴日期' in row.cells[0].text:
                for para in cell.paragraphs:
                    for run in para.runs:
                        run.text = ''
                    if para.runs:
                        para.runs[0].text = '{{ deadline }}'
                    else:
                        para.add_run('{{ deadline }}')
                print('  -> Fixed: 本次应缴日期')
            
            # 本次应缴期间
            if cell_idx == 3 and '本次应缴期间' in row.cells[2].text:
                for para in cell.paragraphs:
                    for run in para.runs:
                        run.text = ''
                    if para.runs:
                        para.runs[0].text = '{{ period }}'
                    else:
                        para.add_run('{{ period }}')
                print('  -> Fixed: 本次应缴期间')
            
            # 月物业费金额
            if cell_idx == 1 and '月物业费' in row.cells[0].text:
                for para in cell.paragraphs:
                    for run in para.runs:
                        run.text = ''
                    if para.runs:
                        para.runs[0].text = '{{ amount_total }}元'
                    else:
                        para.add_run('{{ amount_total }}元')
                print('  -> Fixed: 月物业费')
            
            # 本期应缴物业费
            if '本期应缴物业费' in text:
                for para in cell.paragraphs:
                    for run in para.runs:
                        run.text = ''
                    if para.runs:
                        para.runs[0].text = '本期应缴物业费'
                    else:
                        para.add_run('本期应缴物业费')
                print('  -> Fixed: 本期应缴物业费标签')
            
            # 本期应缴物业费金额（旁边的元）
            if cell_idx == 1 and row.cells[0].text.strip() == '本期应缴物业费':
                for para in cell.paragraphs:
                    for run in para.runs:
                        run.text = ''
                    if para.runs:
                        para.runs[0].text = '{{ amount_total }}元（大写：{{ amount_cn }}）'
                    else:
                        para.add_run('{{ amount_total }}元（大写：{{ amount_cn }}）')
                print('  -> Fixed: 本期应缴物业费金额')
            
            # 睿思空间 项目部 日期
            if '睿思空间' in text and '项目部' in text:
                for para in cell.paragraphs:
                    for run in para.runs:
                        run.text = ''
                    if para.runs:
                        para.runs[0].text = '{{ company_name }}\n{{ today_cn }}'
                    else:
                        para.add_run('{{ company_name }}\n{{ today_cn }}')
                print('  -> Fixed: 睿思空间项目部日期')
            
            # 单位名称
            if '单位名称' in text and '账' not in text:
                for para in cell.paragraphs:
                    for run in para.runs:
                        run.text = ''
                    if para.runs:
                        para.runs[0].text = '单位名称：{{ company_name }}'
                    else:
                        para.add_run('单位名称：{{ company_name }}')
                print('  -> Fixed: 单位名称')
            
            # 账号
            if '账' in text and '号' in text and '单位' not in text and '开户' not in text:
                for para in cell.paragraphs:
                    for run in para.runs:
                        run.text = ''
                    if para.runs:
                        para.runs[0].text = '账    号：{{ bank_account }}'
                    else:
                        para.add_run('账    号：{{ bank_account }}')
                print('  -> Fixed: 账号')
            
            # 开户行
            if '开' in text and '户' in text and '行' in text:
                for para in cell.paragraphs:
                    for run in para.runs:
                        run.text = ''
                    if para.runs:
                        para.runs[0].text = '开 户 行：{{ bank_name }}'
                    else:
                        para.add_run('开 户 行：{{ bank_name }}')
                print('  -> Fixed: 开户行')

doc.save('media/templates/物业费缴费通知单_带占位符.docx')
print('\n物业费缴费通知单模板修复完成!')
