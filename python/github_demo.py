#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
GitHub操作演示 - 使用已配置的SSH密钥
这个脚本演示如何使用GitHubManager类进行各种GitHub操作
"""

from github_operations import GitHubManager
from pathlib import Path

def main():
    """演示GitHub操作"""
    print("GitHub操作演示")
    print("=" * 60)
    
    # 创建GitHub管理器实例
    github = GitHubManager()
    
    # 1. 测试SSH连接
    print("\n1. 测试SSH连接...")
    if github.test_ssh_connection():
        print("[SUCCESS] SSH连接测试通过")
    else:
        print("[ERROR] SSH连接测试失败")
        return
    
    # 2. 演示克隆仓库（使用一个公开的测试仓库）
    print("\n2. 演示克隆仓库...")
    test_repo_url = "git@github.com:Aaaa6666-ui/test-repo.git"
    
    # 注意：这个URL是示例，你需要替换为你实际拥有的仓库
    # 或者使用公开的测试仓库
    print(f"[INFO] 尝试克隆仓库: {test_repo_url}")
    print("[TIPS] 如果仓库不存在，克隆会失败，这是正常的")
    
    # 取消注释下面的行来实际克隆仓库
    # repo_path = github.clone_repository(test_repo_url)
    # if repo_path:
    #     print(f"[SUCCESS] 仓库已克隆到: {repo_path}")
    
    # 3. 演示初始化本地仓库
    print("\n3. 演示初始化本地仓库...")
    demo_repo_path = github.base_dir / "demo_project"
    demo_repo_name = "demo-project"
    
    if github.initialize_local_repo(demo_repo_path, demo_repo_name):
        print(f"[SUCCESS] 本地仓库初始化成功")
        
        # 创建一个示例文件
        readme_file = demo_repo_path / "README.md"
        readme_file.write_text("# Demo Project\n\n这是一个演示项目\n")
        
        # 提交文件
        print("\n4. 演示提交文件...")
        result = github.run_git_command('git add README.md', cwd=demo_repo_path)
        if result['success']:
            result = github.run_git_command('git commit -m "Initial commit"', cwd=demo_repo_path)
            if result['success']:
                print("[SUCCESS] 文件提交成功")
            else:
                print(f"[ERROR] 提交失败: {result['stderr']}")
        else:
            print(f"[ERROR] 添加文件失败: {result['stderr']}")
        
        # 5. 演示查看仓库信息
        print("\n5. 查看仓库信息...")
        repo_info = github.get_repository_info(demo_repo_path)
        if repo_info:
            print("[INFO] 仓库信息:")
            for key, value in repo_info.items():
                print(f"   {key}: {value}")
        
        # 6. 演示推送（需要实际存在的GitHub仓库）
        print("\n6. 演示推送到GitHub...")
        print("[TIPS] 推送需要GitHub上实际存在的仓库")
        print("[TIPS] 如果仓库不存在，推送会失败，这是正常的")
        
        # 取消注释下面的行来实际推送（需要GitHub上存在对应的仓库）
        # if github.push_to_github(demo_repo_path):
        #     print("[SUCCESS] 代码推送成功")
        # else:
        #     print("[ERROR] 代码推送失败")
    
    print("\n" + "=" * 60)
    print("演示完成！")
    print("=" * 60)
    
    print("\n[INFO] 你可以手动执行以下操作:")
    print("1. 在GitHub上创建一个新仓库")
    print("2. 修改脚本中的仓库URL")
    print("3. 运行克隆和推送操作")
    
    print("\n[TIPS] 使用已配置的SSH密钥，你不需要再次配置！")
    print("[TIPS] 所有Git操作都会自动使用你的SSH密钥进行认证")

if __name__ == "__main__":
    main()