#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
创建GitHub仓库脚本
使用GitHub API创建仓库
"""

import json
import sys

print("GitHub仓库创建指南")
print("=" * 60)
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
print("创建完成后，运行以下命令推送代码：")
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
print("这样就完成了仓库的创建和代码推送！")
