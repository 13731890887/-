#!/usr/bin/env python3
"""
心理健康问答系统启动脚本
"""

import os
import sys
from app import app

def main():
    """主函数"""
    # 检查环境变量
    required_env_vars = [
        'SUPABASE_URL',
        'SUPABASE_KEY',
        'TENCENT_AI_APP_ID',
        'TENCENT_AI_TOKEN'
    ]
    
    missing_vars = []
    for var in required_env_vars:
        if not os.getenv(var):
            missing_vars.append(var)
    
    if missing_vars:
        print("错误: 缺少必要的环境变量:")
        for var in missing_vars:
            print(f"  - {var}")
        print("\n请检查 .env 文件配置")
        sys.exit(1)
    
    # 获取运行配置
    host = os.getenv('FLASK_HOST', '0.0.0.0')
    port = int(os.getenv('FLASK_PORT', 5000))
    debug = os.getenv('FLASK_ENV') == 'development'
    
    print(f"启动心理健康问答系统...")
    print(f"访问地址: http://{host}:{port}")
    print(f"调试模式: {'开启' if debug else '关闭'}")
    
    # 启动应用
    try:
        app.run(
            host=host,
            port=port,
            debug=debug,
            threaded=True
        )
    except KeyboardInterrupt:
        print("\n应用已停止")
    except Exception as e:
        print(f"启动失败: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()