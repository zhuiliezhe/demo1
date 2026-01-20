# check_env.py
import os, django
from django.conf import settings

# 确保指向核心配置
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
try:
    django.setup()
except Exception as e:
    print(f"❌ Django 初始化失败: {e}")
    exit(1)

from apps.settings.models import Template

def run_diagnostic():
    print("="*60)
    print("--- 工业级环境诊断 (Industrial-Grade Diagnostics) ---")
    print("="*60)
    
    templates = Template.objects.all()
    if not templates.exists():
        print("⚠️ 数据库中没有模板记录。")
    
    for t in templates:
        if t.file_path:
            # 检查物理路径是否存在
            try:
                abs_path = t.file_path.path
                exists = os.path.exists(abs_path)
                status = "✅ 存在" if exists else "❌ 丢失"
                print(f"模板: {t.name[:20]:<20} | 路径: {t.file_path.name[:30]:<30} | 状态: {status}")
            except Exception as e:
                print(f"模板: {t.name[:20]:<20} | 错误: {str(e)}")
        else:
            print(f"模板: {t.name[:20]:<20} | ⚠️ 无文件关联")

    print("-" * 60)
    media_root = settings.MEDIA_ROOT
    print(f"MEDIA_ROOT: {media_root}")
    if os.path.exists(media_root):
        print(f"目录状态: {'✅ 可写' if os.access(media_root, os.W_OK) else '❌ 不可写'}")
    else:
        print("目录状态: ❌ 不存在")
    print("=" * 60)

if __name__ == "__main__":
    run_diagnostic()
