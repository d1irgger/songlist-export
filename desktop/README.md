# Desktop 现代化界面版 (`qqmusic_export_app.py`)



本目录存放基于 **Python 后端 + 现代化 Web 前端** 构建的桌面/本地服务应用，兼顾本地运行的稳定性与现代化交互体验。



## 与其他版本的不同点



| 版本 | 界面技术 | 导出格式 | 适用场景 |

| :--- | :--- | :--- | :--- |

| `core/` | Python 内置 Tkinter 经典界面 + 命令行 | Excel (`.xlsx`) | 二次开发、命令行自动化 |

| **`desktop/`（当前）** | 现代化 Web UI + `pywebview` 桌面套壳 | Excel (`.xlsx`) + TXT (`.txt`) | 本地直观预览歌曲列表、关键词筛选、原生「另存为」导出 |

| `docs/` | 纯静态网页（GitHub Pages + Cloudflare Worker） | Excel (`.xlsx`) + TXT (`.txt`) | 免装 Python 在线使用、GitHub Pages 公网部署 |



> 相比纯网页版（`docs/`），本版本由本地 Python 直接请求 QQ 音乐接口，**无需配置任何跨域代理**即可在本地完整运行；相比 `core/` 版，额外支持 **歌曲实时预览、关键词筛选** 与 **GoMusic 兼容 `.txt` 格式导出**。



## 使用方式



### 1. 安装依赖



```bash

# 必需依赖（Excel 生成）

py -m pip install openpyxl



# 可选依赖（安装后自动启用独立“套壳浏览器”桌面窗口，不装则在默认浏览器打开）

py -m pip install pywebview

```



### 2. 启动应用



```bash

py qqmusic_export_app.py

```



* **已安装 `pywebview`**：自动弹出独立桌面窗口，点击导出时会调用系统原生「另存为」弹窗保存文件。

* **未安装 `pywebview`**：自动启动本地 HTTP 服务并在系统默认浏览器中打开页面，点击导出会触发浏览器下载。



### 3. 可选启动参数



```bash

# 强制在浏览器中打开（跳过桌面套壳窗口）

py qqmusic_export_app.py --web



# 作为局域网或服务器 Web 服务运行

py qqmusic_export_app.py --host 0.0.0.0 --port 8765 --web

```


