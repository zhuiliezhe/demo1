import os
import django
import sys

# 1. 动态定位项目根目录并添加到 Python 路径
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.append(PROJECT_ROOT)

# 2. 初始化 Django 环境
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
try:
    django.setup()
except Exception as e:
    print(f"🚨 Django 初始化失败: {e}")
    sys.exit(1)

from apps.settings.models import Template
from django.conf import settings

def check_all_templates():
    print("="*80)
    print(f"{'模板名称':<25} | {'类型':<10} | {'数据库路径':<30} | {'物理状态':<10}")
    print("-" * 80)
    
    templates = Template.objects.all()
    missing_count = 0
    total_count = templates.count()
    
    type_map = {1: '租金', 2: '物业费', 3: '催缴', 4: '违约金'}
    
    for tmpl in templates:
        name = tmpl.name or "未命名模板"
        type_str = type_map.get(tmpl.type, str(tmpl.type))
        db_path = tmpl.file_path.name if tmpl.file_path else "无路径"
        
        # 验证物理路径
        try:
            if tmpl.file_path:
                abs_path = tmpl.file_path.path
                exists = os.path.exists(abs_path)
                is_file = os.path.isfile(abs_path)
                status = "✅ 存在" if (exists and is_file) else "❌ 缺失"
                if not (exists and is_file):
                    missing_count += 1
            else:
                status = "⚠️ 无路径"
                missing_count += 1
        except Exception as e:
            status = f"🚫 错误: {str(e)[:10]}"
            missing_count += 1
            
        print(f"{name[:25]:<25} | {type_str:<10} | {db_path[:30]:<30} | {status}")

    print("-" * 80)
    
    # 3. 检查媒体目录与权限
    media_root = settings.MEDIA_ROOT
    print(f"MEDIA_ROOT: {media_root}")
    if os.path.exists(media_root):
        if os.access(media_root, os.W_OK):
            print("权限检查: ✅ 媒体目录拥有写入权限")
        else:
            print("权限检查: ❌ 媒体目录权限不足")
    else:
        print("权限检查: ❌ 媒体目录不存在")
    
    print("=" * 80)
    if total_count == 0:
        print("ℹ️ 数据库中暂无任何模板记录。")
    elif missing_count == 0:
        print(f"🎉 扫描完毕！共 {total_count} 个模板，全部物理存在。系统已准备好上线。")
    else:
        print(f"🚨 扫描完毕！发现 {missing_count} 个模板物理文件丢失，请在后台重新上传！")

if __name__ == "__main__":
    check_all_templates()
