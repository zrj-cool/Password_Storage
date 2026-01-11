# KeyNest 密钥巢 - 旗舰版

<div align="center">

![KeyNest Logo](https://img.shields.io/badge/KeyNest-密码管理器-blue?style=for-the-badge)
![Python](https://img.shields.io/badge/Python-3.10+-green?style=for-the-badge&logo=python)
![PyQt6](https://img.shields.io/badge/PyQt6-6.5+-blue?style=for-the-badge&logo=qt)
![License](https://img.shields.io/badge/License-个人使用-red?style=for-the-badge)

**一款安全、美观、易用的本地密码管理器**

[功能特性](#功能特性) • [快速开始](#快速开始) • [使用指南](#使用指南) • [安全说明](#安全说明)

</div>

---

## 项目简介

KeyNest（密钥巢）是一款基于 Python + PyQt6 开发的本地化密码管理器，采用 AES-256 加密技术保护您的敏感信息。所有数据存储在本地，不上传任何服务器，确保您的隐私安全。

### 为什么选择 KeyNest？

- 🔒 **安全可靠**：采用 AES-256 加密算法，PBKDF2 密钥派生
- 🎨 **美观现代**：深色主题，玻璃拟态设计，流畅动画
- 🚀 **简单易用**：直观的界面，快速操作
- 💾 **本地存储**：数据完全掌控，无需担心云端泄露
- 📦 **跨平台**：支持 Windows、macOS、Linux

---

## 功能特性

### 🔐 安全加密

- **AES-256 加密**：使用工业级加密算法保护所有密码
- **主密码保护**：单一主密码解锁所有数据
- **PBKDF2 密钥派生**：480,000 次迭代，防止暴力破解
- **内存安全**：密码仅在内存中临时解密

### 📝 账号管理

- **添加账号**：快速录入新的安全凭证
- **查看详情**：查看完整的账号信息
- **编辑记录**：随时更新账号信息
- **删除记录**：安全销毁不需要的记录

### 🏷️ 分类管理

- **自定义分类**：创建个性化分类标签
- **颜色标识**：为每个分类设置专属颜色
- **快速筛选**：按分类快速查找账号

### 🔍 搜索功能

- **全文搜索**：支持站点名称、用户名、备注搜索
- **实时过滤**：输入即搜索，即时显示结果

### 📋 便捷操作

- **一键复制**：快速复制密码到剪贴板
- **自动清理**：30秒后自动清空剪贴板
- **快捷键支持**：Ctrl+C 快速复制

### 🎨 视觉设计

- **深色主题**：护眼的深色界面
- **玻璃拟态**：现代感的玻璃效果
- **流畅动画**：平滑的过渡动画
- **响应式布局**：自适应窗口大小

---

## 快速开始

### 方式一：下载可执行文件（推荐）

1. 从 [Releases](https://github.com/yourusername/KeyNest/releases) 页面下载最新版本
2. 解压文件
3. 双击运行 `KeyNest.exe`（Windows）或 `KeyNest`（macOS/Linux）
4. 首次运行时设置主密码
5. 开始使用！

### 方式二：从源码运行

#### 环境要求

- Python 3.10 或更高版本

#### 安装步骤

1. **克隆仓库**

```bash
git clone https://github.com/yourusername/KeyNest.git
cd KeyNest
```

2. **安装依赖**

```bash
pip install -r requirements.txt
```

3. **运行程序**

```bash
python main.py
```

---

## 使用指南

### 首次使用

1. **设置主密码**

   首次运行时，程序会要求您设置主密码。主密码是访问所有数据的唯一钥匙，请务必牢记！

   > ⚠️ **重要提示**：主密码无法找回，请务必记住！

2. **添加第一个账号**

   - 点击列表中的 "+ 录入新的安全凭证" 卡片
   - 填写站点名称、用户名、密码等信息
   - 选择分类（可选）
   - 点击"保存记录信息"

### 日常使用

#### 添加账号

1. 点击左侧列表中的 "+ 录入新的安全凭证" 卡片
2. 填写账号信息
3. 点击"保存记录信息"

#### 查看账号

1. 在列表中点击任意账号卡片
2. 查看完整的账号信息
3. 点击"复制"按钮复制密码

#### 编辑账号

1. 打开账号详情页
2. 点击底部的"编辑凭证信息"按钮
3. 修改需要更新的信息
4. 点击"更新记录信息"

#### 删除账号

1. 打开账号详情页
2. 点击右上角的"销毁此加密记录"按钮
3. 确认删除操作

#### 创建分类

1. 点击左侧边栏底部的"+ 新建分类标签"按钮
2. 输入分类名称
3. 按回车键保存

#### 搜索账号

1. 在顶部搜索框中输入关键词
2. 程序会自动过滤显示匹配的账号

---

## 安全说明

### 加密机制

KeyNest 使用以下加密技术保护您的数据：

- **加密算法**：AES-256 (Fernet)
- **密钥派生**：PBKDF2HMAC (SHA-256, 480,000 次迭代)
- **主密码存储**：SHA-256 哈希

### 安全建议

1. **使用强密码**

   主密码应包含：
   - 大小写字母
   - 数字
   - 特殊字符
   - 长度至少 12 位

2. **定期备份数据**

   定期复制 `secrets.db` 文件到安全位置

3. **在安全设备上使用**

   避免在公共电脑或不受信任的设备上使用

4. **保持程序更新**

   及时更新到最新版本，获取安全修复

### 数据隐私

- 所有数据存储在本地 `secrets.db` 文件中
- 不上传任何数据到服务器
- 不收集任何用户信息
- 不包含任何网络请求

---

## 项目结构

```
KeyNest/
├── main.py                 # 主程序入口
├── security_engine.py      # 加密引擎
├── data_service.py         # 数据服务
├── requirements.txt        # 依赖列表
├── keynest.spec           # 打包配置
├── README.md              # 用户文档
├── DEVELOPMENT.md         # 开发文档
└── secrets.db             # 数据库文件（运行后生成）
```

---

## 打包说明

### 安装 PyInstaller

```bash
pip install pyinstaller
```

### 打包命令

#### 使用 spec 文件打包（推荐）

```bash
pyinstaller keynest.spec
```

#### 直接打包

```bash
pyinstaller --onefile --windowed --name KeyNest main.py
```

### 打包参数说明

| 参数 | 说明 |
|------|------|
| `--onefile` | 打包成单个可执行文件 |
| `--windowed` | 不显示控制台窗口 |
| `--name` | 指定生成的可执行文件名称 |

### 打包后文件位置

- Windows: `dist/KeyNest.exe`
- macOS: `dist/KeyNest`
- Linux: `dist/KeyNest`

---

## 常见问题

### Q: 忘记主密码怎么办？

**A:** 主密码是解密所有数据的唯一钥匙，忘记后无法恢复。请务必记住主密码！

### Q: 如何备份数据？

**A:** 直接复制 `secrets.db` 文件到安全位置即可。

### Q: 如何在不同设备间迁移数据？

**A:** 复制 `secrets.db` 文件到新设备，确保使用相同的主密码即可。

### Q: 程序支持多平台吗？

**A:** 支持 Windows、macOS 和 Linux。

### Q: 密码存储在哪里？

**A:** 所有数据存储在本地 `secrets.db` 文件中，不会上传到任何服务器。

### Q: 如何修改主密码？

**A:** 当前版本不支持修改主密码。如需修改，请备份数据后删除数据库重新设置。

### Q: 剪贴板会自动清空吗？

**A:** 是的，复制密码后 30 秒会自动清空剪贴板，保护您的安全。

---

## 技术栈

| 技术 | 版本 | 用途 |
|------|------|------|
| Python | 3.10+ | 开发语言 |
| PyQt6 | 6.5.0+ | GUI 框架 |
| cryptography | 41.0.0+ | 加密库 |
| SQLite3 | 内置 | 数据库 |

---

## 开发说明

详细的开发文档请参阅 [DEVELOPMENT.md](DEVELOPMENT.md)

### 模块说明

1. **SecurityEngine**: 负责加密和解密操作
   - 使用 PBKDF2HMAC 派生密钥
   - Fernet 对称加密

2. **DataService**: 负责数据库操作
   - SQLite3 数据库管理
   - CRUD 操作封装

3. **MainWindow**: 主窗口和 UI 逻辑
   - 三个页面：列表页、录入页、详情页
   - 侧边栏分类管理
   - 搜索和过滤功能

---

## 贡献指南

欢迎提交 Issue 和 Pull Request！

1. Fork 本仓库
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启 Pull Request

---

## 版本历史

### v1.0.0 (2024)

- 初始版本发布
- 基本的密码管理功能
- AES-256 加密
- 分类管理
- 搜索功能
- 自动剪贴板清理

---

## 许可证

本项目仅供学习和个人使用。

---

## 联系方式

如有问题或建议，欢迎通过以下方式联系：

- 提交 [Issue](https://github.com/yourusername/KeyNest/issues)
- 发送邮件：your-email@example.com

---

<div align="center">

**如果这个项目对您有帮助，请给一个 ⭐️ Star！**

Made with ❤️ by KeyNest Team

</div>
