#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
GitHub操作脚本 - 使用已配置的SSH密钥
通过这个脚本，你可以使用已经配置好的GitHub SSH密钥进行各种操作
"""

import subprocess
import os
import json
from pathlib import Path

class GitHubManager:
    """GitHub操作管理器 - 使用SSH密钥"""
    
    def __init__(self):
        self.base_dir = Path(__file__).parent
        self.repos_dir = self.base_dir / "github_repos"
        self.repos_dir.mkdir(exist_ok=True)
    
    def run_git_command(self, command, cwd=None):
        """执行Git命令"""
        try:
            result = subprocess.run(
                command,
                shell=True,
                cwd=cwd or self.base_dir,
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
        except Exception as e:
            return {
                'success': False,
                'stdout': '',
                'stderr': str(e),
                'returncode': -1
            }
    
    def test_ssh_connection(self):
        """测试SSH连接到GitHub"""
        print("=" * 60)
        print("测试GitHub SSH连接")
        print("=" * 60)
        
        result = self.run_git_command('ssh -T git@github.com')
        
        if result['success'] or 'successfully authenticated' in result['stderr']:
            print("[SUCCESS] GitHub SSH连接成功！")
            print(f"   {result['stderr']}")
            return True
        else:
            print("[ERROR] GitHub SSH连接失败！")
            print(f"   错误: {result['stderr']}")
            return False
    
    def clone_repository(self, repo_url, repo_name=None):
        """克隆GitHub仓库"""
        print("=" * 60)
        print(f"克隆仓库: {repo_url}")
        print("=" * 60)
        
        # 确保使用SSH URL
        if not repo_url.startswith('git@github.com:'):
            if repo_url.startswith('https://github.com/'):
                # 转换为SSH URL
                parts = repo_url.replace('https://github.com/', '').split('/')
                if len(parts) >= 2:
                    repo_url = f"git@github.com:{parts[0]}/{parts[1]}"
        
        # 确定仓库名称
        if not repo_name:
            repo_name = repo_url.split(':')[-1].replace('.git', '')
        
        repo_path = self.repos_dir / repo_name
        
        # 检查仓库是否已存在
        if repo_path.exists():
            print(f"[WARNING] 仓库已存在: {repo_path}")
            return repo_path
        
        # 克隆仓库
        result = self.run_git_command(f'git clone {repo_url}', cwd=self.repos_dir)
        
        if result['success']:
            print(f"[SUCCESS] 仓库克隆成功！")
            print(f"   位置: {repo_path}")
            return repo_path
        else:
            print(f"[ERROR] 仓库克隆失败！")
            print(f"   错误: {result['stderr']}")
            return None
    
    def create_repository(self, repo_name, description="", private=False):
        """创建新的GitHub仓库（需要GitHub CLI）"""
        print("=" * 60)
        print(f"创建GitHub仓库: {repo_name}")
        print("=" * 60)
        
        # 检查是否安装了gh CLI
        gh_check = self.run_git_command('gh --version')
        if not gh_check['success']:
            print("[ERROR] 需要安装GitHub CLI (gh)")
            print("   安装方法: winget install --id GitHub.cli")
            return None
        
        # 创建仓库
        visibility = '--private' if private else '--public'
        result = self.run_git_command(
            f'gh repo create {repo_name} {visibility} --description "{description}"'
        )
        
        if result['success']:
            print(f"[SUCCESS] 仓库创建成功！")
            repo_url = f"git@github.com:{result['stdout'].strip()}"
            print(f"   SSH URL: {repo_url}")
            return repo_url
        else:
            print(f"[ERROR] 仓库创建失败！")
            print(f"   错误: {result['stderr']}")
            return None
    
    def push_to_github(self, repo_path, branch="main"):
        """推送代码到GitHub"""
        print("=" * 60)
        print(f"推送到GitHub: {repo_path}")
        print("=" * 60)
        
        if not Path(repo_path).exists():
            print(f"[ERROR] 仓库路径不存在: {repo_path}")
            return False
        
        # 检查远程仓库配置
        remote_result = self.run_git_command('git remote -v', cwd=repo_path)
        if not remote_result['success'] or 'origin' not in remote_result['stdout']:
            print("[ERROR] 未配置远程仓库")
            return False
        
        # 推送代码
        result = self.run_git_command(f'git push origin {branch}', cwd=repo_path)
        
        if result['success']:
            print(f"[SUCCESS] 代码推送成功！")
            return True
        else:
            print(f"[ERROR] 代码推送失败！")
            print(f"   错误: {result['stderr']}")
            return False
    
    def get_repository_info(self, repo_path):
        """获取仓库信息"""
        print("=" * 60)
        print(f"仓库信息: {repo_path}")
        print("=" * 60)
        
        if not Path(repo_path).exists():
            print(f"[ERROR] 仓库路径不存在: {repo_path}")
            return None
        
        info = {}
        
        # 获取远程仓库URL
        remote = self.run_git_command('git remote get-url origin', cwd=repo_path)
        if remote['success']:
            info['remote_url'] = remote['stdout'].strip()
        
        # 获取当前分支
        branch = self.run_git_command('git branch --show-current', cwd=repo_path)
        if branch['success']:
            info['current_branch'] = branch['stdout'].strip()
        
        # 获取最新提交
        log = self.run_git_command('git log -1 --pretty=format:"%h - %s (%an)"', cwd=repo_path)
        if log['success']:
            info['latest_commit'] = log['stdout'].strip()
        
        # 获取状态
        status = self.run_git_command('git status --short', cwd=repo_path)
        info['has_changes'] = status['stdout'].strip() != ''
        
        return info
    
    def initialize_local_repo(self, repo_path, repo_name):
        """初始化本地仓库并连接到GitHub"""
        print("=" * 60)
        print(f"初始化仓库: {repo_path}")
        print("=" * 60)
        
        # 创建目录
        repo_path = Path(repo_path)
        repo_path.mkdir(parents=True, exist_ok=True)
        
        # 初始化Git仓库
        init_result = self.run_git_command('git init', cwd=repo_path)
        if not init_result['success']:
            print(f"[ERROR] Git初始化失败")
            return False
        
        # 添加远程仓库
        remote_url = f"git@github.com:Aaaa6666-ui/{repo_name}"
        remote_result = self.run_git_command(f'git remote add origin {remote_url}', cwd=repo_path)
        if not remote_result['success']:
            print(f"[ERROR] 添加远程仓库失败")
            return False
        
        print(f"[SUCCESS] 仓库初始化成功！")
        print(f"   本地路径: {repo_path}")
        print(f"   远程URL: {remote_url}")
        return True

def main():
    """主函数 - 演示GitHub操作"""
    print("GitHub操作管理器 - 使用SSH密钥")
    print("=" * 60)
    
    # 创建GitHub管理器实例
    github = GitHubManager()
    
    # 1. 测试SSH连接
    if not github.test_ssh_connection():
        print("\n[ERROR] SSH连接失败，请检查SSH密钥配置")
        return
    
    print("\n" + "=" * 60)
    print("GitHub SSH连接正常，可以进行以下操作：")
    print("=" * 60)
    
    print("\n[INFO] 可用操作：")
    print("1. 克隆现有仓库")
    print("2. 创建新仓库")
    print("3. 初始化本地仓库")
    print("4. 推送代码到GitHub")
    print("5. 查看仓库信息")
    
    print("\n[TIPS] 使用示例：")
    print("# 克隆仓库")
    print("github.clone_repository('git@github.com:Aaaa6666-ui/repo-name')")
    print("\n# 创建新仓库")
    print("github.create_repository('new-repo', '我的新仓库')")
    print("\n# 初始化本地仓库")
    print("github.initialize_local_repo('./my-project', 'my-project')")
    print("\n# 推送代码")
    print("github.push_to_github('./github_repos/repo-name')")
    
    print("\n[INFO] 所有克隆的仓库将保存在: github_repos/ 目录")

if __name__ == "__main__":
    main()