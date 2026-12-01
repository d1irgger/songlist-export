-​技术方案选型：对比了浏览器自动化、直连接口、开源封装与官方接入四种路径，确定采用 Python 实现 QQ 音乐歌单明细提取并导出 Excel。

-​初版脚本与环境适配：完成基于 Playwright 与 openpyxl 的初版导出脚本，解决了本地 pip 调用、手机分享链接解析及优先复用本地 Edge/Chrome 浏览器的问题。

-​突破网页 10 首截断限制：针对网页端仅展示前 10 首并提示下载客户端的限制，将抓取核心重构为直连底层分页接口，实现完整歌单拉取。

​-桌面可视化界面升级：先后为脚本加入了内置 Tkinter 经典界面与基于 pywebview 的现代化 Web UI 套壳桌面窗口，并修复了 WebView 序列化递归与原生保存弹窗的兼容报错。

​-导出格式与双语适配：新增与 GoMusic 兼容的纯文本 .txt（歌名 - 歌手）导出能力，并为全部版本统一了现代界面样式及中英双语（中文 / EN）切换。

-​GitHub Pages 纯网页版上线：将项目规范拆分为 core/、desktop/、docs/ 三端目录，构建纯静态前端与 Cloudflare Worker 跨域代理，并通过 .nojekyll 成功部署至 [https://d1irgger.github.io/qqmusic-export/](https://d1irgger.github.io/qqmusic-export/)。
