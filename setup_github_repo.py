#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
GitHub仓库设置脚本
帮助创建仓库并推送所有分支
"""

import subprocess
import sys

def run_command(cmd, cwd=None):
    """执行命令"""
    try:
        result = subprocess.run(
            cmd,
            shell=True,
            cwd=cwd,
            capture_output=True,
            text=True,
            timeout=30
        )
        return {
            'success': result.returncode == 0,
            'stdout': result.stdout,
            'stderr': result.stderr,
            'returncode': result.returncode
        }
    except subprocess.TimeoutExpired:
        return {
            'success': False,
            'stdout': '',
            'stderr': '命令执行超时',
            'returncode': -1
        }

def main():
    """主函数"""
    print("GitHub仓库设置指南")
    print("=" * 60)
    print()
    
    # 检查当前目录
    repo_path = "."
    print(f"当前仓库目录: {repo_path}")
    print()
    
    # 检查分支情况
    print("当前分支:")
    result = run_command('git branch -a', cwd=repo_path)
    if result['success']:
        print(result['stdout'])
    else:
        print(f"错误: {result['stderr']}")
    print()
    
    # 检查远程仓库配置
    print("当前远程仓库配置:")
    result = run_command('git remote -v', cwd=repo_path)
    if result['success']:
        print(result['stdout'])
    else:
        print(f"错误: {result['stderr']}")
    print()
    
    # 检查GitHub仓库是否存在
    print("检查GitHub仓库是否存在...")
    result = run_command('git ls-remote git@github.com:Aaaa6666-ui/learn.git', cwd=repo_path)
    if result['success']:
        print("[SUCCESS] GitHub仓库已存在")
    else:
        print("[ERROR] GitHub仓库不存在")
        print()
        print("请按照以下步骤在GitHub上创建 'learn' 仓库：")
        print()
        print("1. 打开浏览器访问：https://github.com/new")
        print("2. 在 'Repository name' 字段中输入：learn")
        print("3. 在 'Description' 字段中输入：学习代码仓库，按语言分支组织")
        print("4. 选择 'Public' 或 'Private' 权限")
        print("5. 重要：不要勾选 'Initialize this repository with a README'")
        print("6. 点击 'Create repository' 按钮")
        print()
    
    print("=" * 60)
    print("创建仓库后，运行以下命令推送所有分支：")
    print("=" * 60)
    print()
    print("# 推送master分支")
    print("git push -u origin master")
    print()
    print("# 推送其他分支")
    print("git push origin python")
    print("git push origin go")
    print("git push origin java")
    print("git push origin js")
    print()
    
    print("=" * 60)
    print("推送完成后，你可以通过以下地址访问仓库：")
    print("https://github.com/Aaaa6666-ui/learn")
    print("=" * 60)

if __name__ == "__main__":
    main()
