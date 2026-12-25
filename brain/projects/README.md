# projects/ — 项目上下文

> 一个项目一个文件，写"它是什么、现在什么状态、改它要注意什么"。
> 不要复制 README（会过期），只写**接手时需要知道的那几句**。

## 索引

| 项目 | 路径 | 端口 | 状态 | 备注 |
|---|---|---|---|---|
| [总监督 supervisor](supervision.md) | `<WORKSPACE>\agentworkplace3\supervisor` | — | 运行中（2026-12-21 建） | 2 分钟一拍：30 服务 + 作业/衍生进程 + 资源 + 守护心跳；异常才唤醒监督会话 |
| [本地跑团素材工坊](trpg-art.md) | <WORKSPACE>\ml\work\trpg-art-20261216 | — | 方案定版，待实现 | 首验《绞肉机》 |
| [听书 · OpenCode 远程助手 / 图片图书馆](demo-console.md) | `<WORKSPACE>\有声书阅读器\web_player` | 4180/8767/8791 | 已上线（仅管理员） | 原 demoConsole 已于 2026-12-20 删除；`/agent` 直连 OpenCode，`/gallery/` 反代 image-gallery |
| 织·概念画布 | `<WORKSPACE>\agentworkplace3\weave` | 5179 | 运行中 | 笔记唯一载体，库在 `<WORKSPACE>\NoteVault` |
| Battlemap Studio | `<WORKSPACE>\agentworkplace3\battlemap-studio` | 5180 | 待确认 | |
| 经纬全球新闻 | `<WORKSPACE>\agentworkplace3\jingwei` | 8765 | 待确认 | 每日 09:00 评论整理（定时任务） |
| epub-translator | `<DRIVE>\agentworkplace2\epub-translator` | 8766 | 运行中 | **路径硬编码，勿改名** |
| epub 统一化 | `<WORKSPACE>\epub-conversion` | — | 收尾中 | 书库非EPUB→EPUB原位替换，口径以 `projects/epub-conversion.md` 为准 |
| Event Tracker | `<WORKSPACE>\agentworkplace3\event-tracker` | 8770 | 运行中 | |
| 有声书阅读器 | `<DRIVE>\有声书阅读器` | 8767 | 运行中 | web_player + gateway + mail_code_watcher |
| index-tts | `<DRIVE>\ai-tts\index-tts` | 8769 | 运行中 | |
| 1lib 抓书 | `<WORKSPACE>\agentworkplace2\tools\slow_sweep.py` | — | 运行中 | 慢速模式，39 系列 |
| B站合集下载 | `<WORKSPACE>\agentworkplace2\downloads\合集` | — | 进行中 | yt-dlp + `bili-cookies.txt` |
| chime 报时 | `<WORKSPACE>\agentworkplace1\chime` | — | 计划任务 | 番茄钟 50/10 或 35/25 |
| cleanup-watcher | `<WORKSPACE>\agentworkplace1\cleanup-watcher` | — | 开机常驻 | 改完必须跑 `deploy_vbs.ps1` |
| ACZ 汉化 | `<WORKSPACE>\agentworkplace1\acz-hanhua` | — | 已部署 | 字体位图编码仍未攻克 |
| [舞蹈人物重建](dance-3d.md) | `Documents/Codex/2026-12-13/ben` | — | 测试中 | 三版已保留，完整 ECON 待验证 |

## 单一项目文件怎么建

文件名用项目名（小写、连字符），内容只要四段：

```markdown
## 是什么（一句话）
## 现在什么状态（能跑/半成品/停摆，附证据）
## 改它要注意什么（硬编码路径、双份文件、重启才生效…）
## 相关文件（配置、日志、部署脚本）
```
