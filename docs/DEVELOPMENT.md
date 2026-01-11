# KeyNest 密钥巢 - 开发文档

## 目录

- [项目概述](#项目概述)
- [技术架构](#技术架构)
- [开发环境搭建](#开发环境搭建)
- [项目结构](#项目结构)
- [核心模块说明](#核心模块说明)
- [数据库设计](#数据库设计)
- [安全机制](#安全机制)
- [UI组件设计](#ui组件设计)
- [开发指南](#开发指南)
- [测试指南](#测试指南)
- [打包发布](#打包发布)

---

## 项目概述

KeyNest 是一款本地化的密码管理器，采用 AES-256 加密技术保护用户敏感信息。项目采用 Python + PyQt6 技术栈，提供现代化的深色主题界面。

### 核心特性

- 本地化存储，数据不上云
- AES-256 加密保护
- 主密码验证机制
- 分类管理功能
- 搜索过滤功能
- 自动剪贴板清理

---

## 技术架构

### 技术栈

| 技术 | 版本 | 用途 |
|------|------|------|
| Python | 3.10+ | 开发语言 |
| PyQt6 | 6.5.0+ | GUI 框架 |
| cryptography | 41.0.0+ | 加密库 |
| SQLite3 | 内置 | 数据库 |

### 架构设计

```
┌─────────────────────────────────────────┐
│           MainWindow (UI层)              │
│  ┌──────────┐  ┌──────────┐  ┌────────┐ │
│  │ ListView │  │ AddView  │  │Detail  │ │
│  └──────────┘  └──────────┘  └────────┘ │
└─────────────────────────────────────────┘
                    │
                    ▼
┌─────────────────────────────────────────┐
│         DataService (数据层)             │
│  ┌──────────────────────────────────┐  │
│  │  SQLite3 (secrets.db)            │  │
│  └──────────────────────────────────┘  │
└─────────────────────────────────────────┘
                    │
                    ▼
┌─────────────────────────────────────────┐
│      SecurityEngine (加密层)             │
│  ┌──────────────────────────────────┐  │
│  │  AES-256 (Fernet)               │  │
│  └──────────────────────────────────┘  │
└─────────────────────────────────────────┘
```

---

## 开发环境搭建

### 1. 克隆项目

```bash
git clone <repository-url>
cd Password_Storage
```

### 2. 创建虚拟环境（推荐）

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. 安装依赖

```bash
pip install -r requirements.txt
```

### 4. 运行程序

```bash
python main.py
```

---

## 项目结构

```
Password_Storage/
├── main.py                 # 主程序入口，包含所有UI组件
├── security_engine.py      # 加密引擎模块
├── data_service.py         # 数据服务模块
├── requirements.txt        # Python依赖列表
├── keynest.spec           # PyInstaller打包配置
├── secrets.db             # SQLite数据库（运行后生成）
├── README.md              # 用户文档
├── DEVELOPMENT.md         # 开发文档（本文件）
└── .vscode/               # VS Code配置
    └── settings.json
```

---

## 核心模块说明

### 1. SecurityEngine (security_engine.py)

负责所有加密和解密操作。

**核心方法：**

| 方法 | 说明 |
|------|------|
| `__init__(master_password)` | 初始化加密引擎，使用主密码派生密钥 |
| `encrypt(plaintext)` | 加密明文，返回Base64编码的密文 |
| `decrypt(encrypted_text)` | 解密密文，返回明文 |
| `verify_master_password(test_password)` | 验证主密码是否正确 |

**加密流程：**

```
主密码 → PBKDF2HMAC (480000次迭代) → 32字节密钥 → Fernet → AES-256加密
```

### 2. DataService (data_service.py)

负责数据库的CRUD操作。

**核心方法：**

| 方法 | 说明 |
|------|------|
| `set_master_password(password)` | 设置主密码（存储SHA256哈希） |
| `verify_master_password(password)` | 验证主密码 |
| `has_master_password()` | 检查是否已设置主密码 |
| `add_category(name, color)` | 添加分类 |
| `get_categories()` | 获取所有分类 |
| `add_account(site_name, username, password, notes, category_id)` | 添加账号 |
| `get_accounts(category_id, search)` | 获取账号列表 |
| `get_account(account_id)` | 获取单个账号详情 |
| `update_account(...)` | 更新账号信息 |
| `delete_account(account_id)` | 删除账号 |

### 3. MainWindow (main.py)

主窗口类，包含所有UI组件和交互逻辑。

**核心组件：**

| 组件 | 说明 |
|------|------|
| `NestLogo` | 品牌Logo绘制组件 |
| `CategoryButton` | 分类按钮组件 |
| `PasswordCard` | 密码卡片组件 |
| `AddCard` | 添加卡片组件 |
| `Toast` | 消息提示组件 |
| `CustomConfirmDialog` | 自定义确认对话框 |

**页面管理：**

- `list_view`: 列表页，显示所有账号
- `add_view`: 录入页，添加/编辑账号
- `detail_view`: 详情页，查看账号详情

---

## 数据库设计

### 表结构

#### categories 表

| 字段 | 类型 | 说明 |
|------|------|------|
| id | INTEGER | 主键，自增 |
| name | TEXT | 分类名称，唯一 |
| color | TEXT | 分类颜色 |

#### accounts 表

| 字段 | 类型 | 说明 |
|------|------|------|
| id | INTEGER | 主键，自增 |
| site_name | TEXT | 站点名称 |
| username | TEXT | 用户名 |
| password | TEXT | 加密后的密码 |
| notes | TEXT | 备注信息 |
| category_id | INTEGER | 分类ID（外键） |
| created_at | TIMESTAMP | 创建时间 |

#### master_password 表

| 字段 | 类型 | 说明 |
|------|------|------|
| id | INTEGER | 主键，固定为1 |
| hash | TEXT | 主密码的SHA256哈希 |

### 数据库初始化

数据库在 `DataService.__init__()` 中自动初始化，创建所有必要的表。

---

## 安全机制

### 1. 主密码保护

- 主密码使用 SHA256 哈希存储
- 主密码用于派生加密密钥
- 主密码验证失败无法访问任何数据

### 2. 密码加密

- 使用 PBKDF2HMAC 派生密钥（480000次迭代）
- 使用 Fernet (AES-256) 对称加密
- 密码仅在内存中临时解密

### 3. 剪贴板保护

- 复制密码后30秒自动清空剪贴板
- 显示进度条提示剩余时间

### 4. 本地化存储

- 所有数据存储在本地 SQLite 数据库
- 不上传任何数据到服务器

---

## UI组件设计

### 视觉规范

| 元素 | 值 |
|------|-----|
| 全局背景 | `#0c0c0e` |
| 侧边栏背景 | `#121215` |
| 卡片背景 | `rgba(255,255,255,0.03)` |
| 品牌主色 | `#3b82f6` |
| 边框色 | `rgba(255,255,255,0.05)` |
| 主窗口圆角 | `30px` |
| 列表卡片圆角 | `24px` |
| 输入框/按钮圆角 | `14px` |

### 组件说明

#### NestLogo

品牌Logo组件，使用渐变色绘制环形图标。

```python
NestLogo(parent, size=40)
```

#### CategoryButton

分类按钮，支持激活状态切换。

```python
CategoryButton(name, color, is_active=False, parent=None)
```

#### PasswordCard

密码卡片，显示账号信息。

```python
PasswordCard(data, parent=None)
```

#### AddCard

添加卡片，点击跳转到录入页。

```python
AddCard(parent=None)
```

#### Toast

消息提示组件，自动显示和隐藏。

```python
Toast(parent, message, color="#3b82f6")
```

---

## 开发指南

### 添加新功能

1. 在 `DataService` 中添加数据操作方法
2. 在 `MainWindow` 中添加UI组件和交互逻辑
3. 更新数据库结构（如需要）

### 修改样式

所有样式都在 `main.py` 中使用 `setStyleSheet()` 方法定义。修改样式时，遵循以下规范：

- 使用十六进制颜色值
- 保持一致的圆角规范
- 使用 rgba 实现透明效果

### 调试技巧

1. 使用 `print()` 输出调试信息
2. 在 `main.py` 中临时设置 `console=True` 查看控制台输出
3. 使用 SQLite 客户端查看数据库内容

---

## 测试指南

### 单元测试

创建 `tests/` 目录，编写单元测试：

```python
# tests/test_security_engine.py
import unittest
from security_engine import SecurityEngine

class TestSecurityEngine(unittest.TestCase):
    def test_encrypt_decrypt(self):
        engine = SecurityEngine("test_password")
        plaintext = "Hello, World!"
        encrypted = engine.encrypt(plaintext)
        decrypted = engine.decrypt(encrypted)
        self.assertEqual(plaintext, decrypted)

if __name__ == '__main__':
    unittest.main()
```

### 手动测试

1. 测试主密码设置和验证
2. 测试添加、编辑、删除账号
3. 测试分类管理
4. 测试搜索功能
5. 测试剪贴板自动清理

---

## 打包发布

### 使用 PyInstaller 打包

#### 1. 安装 PyInstaller

```bash
pip install pyinstaller
```

#### 2. 使用 spec 文件打包（推荐）

```bash
pyinstaller keynest.spec
```

#### 3. 直接打包

```bash
pyinstaller --onefile --windowed --name KeyNest main.py
```

### 打包参数说明

| 参数 | 说明 |
|------|------|
| `--onefile` | 打包成单个可执行文件 |
| `--windowed` | 不显示控制台窗口 |
| `--name` | 指定生成的可执行文件名称 |
| `--icon` | 指定图标文件 |

### 打包后文件位置

- Windows: `dist/KeyNest.exe`
- macOS: `dist/KeyNest`
- Linux: `dist/KeyNest`

### 跨平台打包

在目标平台上进行打包：

- Windows: 在 Windows 系统上打包
- macOS: 在 macOS 系统上打包
- Linux: 在 Linux 系统上打包

### 打包注意事项

1. 确保所有依赖都在 `requirements.txt` 中
2. 测试打包后的程序是否正常运行
3. 检查数据库文件路径是否正确
4. 验证加密/解密功能是否正常

---

## 常见问题

### Q: 如何修改主密码？

A: 当前版本不支持修改主密码。如需修改，请：
1. 备份 `secrets.db`
2. 删除数据库
3. 重新设置主密码
4. 重新录入所有账号

### Q: 如何备份数据？

A: 直接复制 `secrets.db` 文件即可。

### Q: 如何在不同设备间迁移数据？

A: 复制 `secrets.db` 文件到新设备，确保使用相同的主密码。

### Q: 打包后程序无法运行？

A: 检查以下几点：
1. 是否安装了所有依赖
2. PyInstaller 版本是否兼容
3. 是否使用了正确的打包参数

---

## 版本历史

### v1.0.0 (2024)

- 初始版本发布
- 基本的密码管理功能
- AES-256 加密
- 分类管理
- 搜索功能

---

## 贡献指南

欢迎提交 Issue 和 Pull Request！

1. Fork 项目
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启 Pull Request

---

## 许可证

本项目仅供学习和个人使用。

---

## 联系方式

如有问题或建议，欢迎反馈。
