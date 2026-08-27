# 推送到 GitHub 私有仓库

本目录已经是一个初始化好的 Git 仓库，第一个 commit 已打好。
解压后按以下步骤推送即可（不需要重新 `git init`）。

## 1. 在 GitHub 上创建空的私有仓库

打开 https://github.com/new

- Repository name: `ipv6-measurement-replication`
- 选择 **Private**
- **不要**勾选 Add a README / .gitignore / license
  （必须是完全空的仓库，否则推送时会有冲突）

## 2. 推送

```bash
cd ipv6-measurement-replication

# 确认历史还在
git log --oneline          # 应该看到 "Initial commit: research repository skeleton"

# 换成你自己的用户名
git remote add origin https://github.com/<你的用户名>/ipv6-measurement-replication.git
git push -u origin main
```

如果你用 SSH：

```bash
git remote add origin git@github.com:<你的用户名>/ipv6-measurement-replication.git
git push -u origin main
```

## 3. 确认是私有的

打开仓库页面，名字右边应该有一个灰色的 **Private** 标签。

## 4. 提交者信息

初始 commit 用的是 `Azuma <ruiyangk@gmail.com>`。如果你 GitHub 上用的是别的邮箱，
可以改掉这一条的作者信息：

```bash
git commit --amend --author="你的名字 <你的邮箱>" --no-edit
```

或者直接设好本地身份，后面的 commit 就自动正确了：

```bash
git config user.name  "你的名字"
git config user.email "你的邮箱"
```
