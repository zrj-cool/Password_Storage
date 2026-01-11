# KeyNest 密钥巢 - 项目结构说明

## 目录结构

```
Password_Storage/
├── assets/                    # 资源文件
│   ├── create_ico.py         # 图标生成脚本
│   ├── create_icon.py        # 图标生成脚本
│   ├── create_icon_simple.py # 简单图标生成脚本
│   ├── icon.png             # 256x256 PNG 图标
│   ├── icon_16x16.png       # 16x16 PNG 图标
│   ├── icon_32x32.png       # 32x32 PNG 图标
│   ├── icon_48x48.png       # 48x48 PNG 图标
│   ├── icon_64x64.png       # 64x64 PNG 图标
│   ├── icon_128x128.png     # 128x128 PNG 图标
│   └── icon_256x256.png     # 256x256 PNG 图标
│
├── docs/                      # 文档文件
│   ├── README.md             # 用户文档
│   ├── DEVELOPMENT.md        # 开发文档
│   └── 开发 KeyNest (密钥巢) 旗舰版密码管理器.md  # 原始开发文档
│
├── build/                     # PyInstaller 构建目录（自动生成）
│
├── dist/                      # PyInstaller 输出目录（自动生成）
│
├── release/                   # 发布包目录
│   ├── KeyNest.exe          # 主程序
│   ├── README.txt            # 用户说明（英文）
│   ├── 使用说明.txt          # 用户说明（中文）
│   └── 清除图标缓存.bat      # 图标缓存清理脚本
│
├── main.py                   # 主程序入口
├── data_service.py            # 数据服务模块
├── security_engine.py         # 加密引擎模块
├── keynest.spec             # PyInstaller 打包配置
├── requirements.txt          # Python 依赖列表
├── .gitignore              # Git 忽略文件
└── secrets.db              # 数据库文件（运行后生成）
```

## 核心模块说明

### main.py
主程序入口，包含所有 UI 组件和交互逻辑。

**主要类：**
- `NestLogo`: 品牌 Logo 绘图组件
- `CategoryButton`: 分类按钮组件
- `PasswordCard`: 密码卡片组件
- `AddCard`: 添加卡片组件
- `Toast`: 消息提示组件
- `CustomConfirmDialog`: 自定义确认对话框
- `MainWindow`: 主窗口类

### data_service.py
数据服务模块，负责数据库操作。

**主要类：**
- `DataService`: 数据库操作类

**主要方法：**
- `set_master_password()`: 设置主密码
- `verify_master_password()`: 验证主密码
- `add_account()`: 添加账号
- `get_accounts()`: 获取账号列表
- `update_account()`: 更新账号
- `delete_account()`: 删除账号
- `add_category()`: 添加分类
- `get_categories()`: 获取分类列表

### security_engine.py
加密引擎模块，负责加密和解密操作。

**主要类：**
- `SecurityEngine`: 加密引擎类

**主要方法：**
- `encrypt()`: 加密明文
- `decrypt()`: 解密密文
- `verify_master_password()`: 验证主密码

## 开发流程

### 1. 修改代码
- 编辑 `main.py`、`data_service.py` 或 `security_engine.py`

### 2. 测试程序
```bash
python main.py
```

### 3. 打包程序
```bash
pyinstaller keynest.spec
```

### 4. 更新发布包
```bash
copy dist\KeyNest.exe release\
```

### 5. 创建压缩包
```bash
Compress-Archive -Path release\* -DestinationPath KeyNest-v1.0.0-Windows.zip
```

## 数据库结构

### categories 表
| 字段 | 类型 | 说明 |
|------|------|------|
| id | INTEGER | 主键，自增 |
| name | TEXT | 分类名称，唯一 |
| color | TEXT | 分类颜色 |

### accounts 表
| 字段 | 类型 | 说明 |
|------|------|------|
| id | INTEGER | 主键，自增 |
| site_name | TEXT | 站点名称 |
| username | TEXT | 用户名 |
| password | TEXT | 加密后的密码 |
| notes | TEXT | 备注信息 |
| category_id | INTEGER | 分类ID（外键） |
| created_at | TIMESTAMP | 创建时间 |

### master_password 表
| 字段 | 类型 | 说明 |
|------|------|------|
| id | INTEGER | 主键，固定为1 |
| hash | TEXT | 主密码的SHA256哈希 |

## 依赖项

```
PyQt6>=6.5.0
cryptography>=41.0.0
```

## 打包配置

PyInstaller 配置文件：`keynest.spec`

**关键配置：**
- `--onefile`: 打包成单个可执行文件
- `--windowed`: 不显示控制台窗口
- `--icon`: 指定图标文件（`assets/keynest.ico`）
- `hiddenimports`: 隐式导入的模块

## 版本历史

### v1.0.0 (2026-01-11)
- 初始版本发布
- 基本的密码管理功能
- AES-256 加密
- 分类管理
- 搜索功能
- 自动剪贴板清理
