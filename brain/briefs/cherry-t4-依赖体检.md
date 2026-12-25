判定口径：材料仅给出“无 dist-info 目录清单”和服务入口静态 import，未给出完整 dist-info 清单、版本、import 实测或服务日志；因此只能判定“可疑”，不能确认“缺失”。

## a) 无 dist-info 包清单及风险判断

| 包目录 | 对应/说明 | 风险判断 | 证据/缺信息 |
|---|---|---|---|
| adodbapi | pywin32 组件（ADODB API） | 中 | 无 dist-info；未被服务入口直接 import；缺 pywin32 发行版元数据状态 |
| attr | attrs 的导入目录 | 中 | 无 dist-info；未被服务入口直接 import；缺 attrs 发行版元数据状态 |
| bs4 | beautifulsoup4 的导入目录 | 高（可疑） | 无 dist-info；被“有声书阅读器:8767”直接 import；不能确认缺失 |
| chardet | chardet | 中 | 无 dist-info；未被服务入口直接 import |
| cryptography | cryptography | 中高 | 无 dist-info；未被服务入口直接 import；常见间接依赖，缺间接依赖图 |
| docx | python-docx 的导入目录 | 高（可疑） | 无 dist-info；被“有声书阅读器:8767”直接 import；不能确认缺失 |
| edge_playback | 发行包映射不明 | 存疑 | 无 dist-info；未被服务入口直接 import；缺包来源/发行包名信息 |
| httptools | httptools | 中 | 无 dist-info；未被服务入口直接 import；含二进制扩展可能性 |
| isapi | pywin32 组件 | 中 | 无 dist-info；未被服务入口直接 import；缺 pywin32 发行版元数据状态 |
| lxml | lxml | 中 | 无 dist-info；未被服务入口直接 import；含二进制扩展可能性 |
| numpy | numpy | 高（可疑） | 无 dist-info；被“有声书阅读器:8767”直接 import；不能确认缺失 |
| numpy.libs | numpy 附属共享库目录，非独立可 import 包 | 低 | 无独立 dist-info 可属正常；与 numpy 元数据缺失相关；缺 numpy 主发行版状态 |
| PIL | Pillow 的导入目录 | 高（可疑） | 无 dist-info；被“有声书阅读器:8767”直接 import；不能确认缺失 |
| pydantic_core | pydantic-core | 中 | 无 dist-info；未被服务入口直接 import；含二进制扩展可能性 |
| pythonwin | pywin32 组件 | 中 | 无 dist-info；未被服务入口直接 import；缺 pywin32 发行版元数据状态 |
| pywin32_system32 | pywin32 系统 DLL 目录，非独立可 import 包 | 低 | 无独立 dist-info 可属正常；与 pywin32 元数据缺失相关；缺 pywin32 主发行版状态 |
| watchfiles | watchfiles | 中 | 无 dist-info；未被服务入口直接 import；含二进制扩展可能性 |
| websockets | websockets | 中 | 无 dist-info；未被服务入口直接 import；可能被间接依赖 |
| win32 | pywin32 组件 | 中 | 无 dist-info；未被服务入口直接 import；缺 pywin32 发行版元数据状态 |
| win32com | pywin32 组件 | 中 | 无 dist-info；未被服务入口直接 import；缺 pywin32 发行版元数据状态 |
| win32comext | pywin32 组件 | 中 | 无 dist-info；未被服务入口直接 import；缺 pywin32 发行版元数据状态 |

## b) 每个服务依赖对照

确认缺失：无（材料不足以确认）。  
可疑（无 dist-info 且被入口直接 import）：PIL、bs4、docx、numpy，均在“有声书阅读器:8767”。

| 服务 | 无 dist-info 且被 import 的包 | 对应发行包 | 证据 | 判定 |
|---|---|---|---|---|
| 有声书阅读器:8767 | PIL | Pillow | a) 清单含 PIL；入口 import 列表含 PIL | 可疑，不确认缺失；缺 import 实测/版本 |
| 有声书阅读器:8767 | bs4 | beautifulsoup4 | a) 清单含 bs4；入口 import 列表含 bs4 | 可疑，不确认缺失；缺 import 实测/版本 |
| 有声书阅读器:8767 | docx | python-docx | a) 清单含 docx；入口 import 列表含 docx | 可疑，不确认缺失；缺 import 实测/版本 |
| 有声书阅读器:8767 | numpy | numpy | a) 清单含 numpy；入口 import 列表含 numpy | 可疑，不确认缺失；缺 import 实测/版本 |
| web_player:8767 | 无 | — | 入口 import 列表与 a) 清单无交集；qrcode 未出现在 a) 清单 | 未发现“无 dist-info 且被 import”；qrcode 状态存疑，缺 dist-info 全量/import 实测 |
| cleanup-watcher | 无 | — | 入口 import 列表与 a) 清单无交集；psutil 未出现在 a) 清单 | 未发现“无 dist-info 且被 import”；psutil 状态存疑，缺 dist-info 全量/import 实测 |

其余 import 覆盖：

| 服务 | 未出现在无 dist-info 清单的 import | 判定/缺信息 |
|---|---|---|
| 有声书阅读器:8767 | book_images, book_reader, briefing, calibre_viewer, comtypes, converter, ebooklib, edge_tts, library_index, mms_reader, prosody, pygame, pypdf, pypdfium2, rapidocr_onnxruntime, requests, text_utils, torch, transformers, translator, tts_engine | 材料未给这些包的 dist-info 状态，不能判定已安装或缺失；其中可能含本地模块，缺本地模块路径/文件；第三方包缺 import 实测 |
| web_player:8767 | book_reader, briefing, converter, library_index, qrcode, reader_chat, translator, tts_engine, web_translation | 材料未给这些包的 dist-info 状态；qrcode 为外部包但不在 a) 清单，不能确认已安装；本地模块缺路径/文件；存疑 |
| cleanup-watcher | psutil | psutil 不在 a) 清单，不能确认已安装或缺失；缺 dist-info 全量/import 实测；存疑 |

## c) 建议的 pip install 命令（只列不装）

```bat
C:\py\python.exe -m pip install --force-reinstall Pillow beautifulsoup4 python-docx numpy
```

```bat
C:\py\python.exe -m pip install --force-reinstall pywin32
```

```bat
C:\py\python.exe -m pip install --force-reinstall attrs chardet cryptography lxml httptools pydantic-core watchfiles websockets
```

未列 `edge_playback`（发行包映射存疑）；未单独列 `numpy.libs`、`pywin32_system32`（附属目录）。

## d) 总体结论

| 服务 | 重启后起不来风险 | 依据 |
|---|---|---|
| 有声书阅读器:8767 | 较高/存在启动失败风险 | 直接 import 的 PIL、bs4、docx、numpy 均无 dist-info，属“无 dist-info 且被 import”的可疑项；若实际 import 失败则启动失败 |
| web_player:8767 | 低/存疑 | 未发现“无 dist-info 且被 import”的交集；但 qrcode 等状态未知，材料不足以完全排除 |
| cleanup-watcher | 低/存疑 | 未发现“无 dist-info 且被 import”的交集；但 psutil 状态未知，材料不足以完全排除 |

间接依赖风险存疑：cryptography、lxml、websockets、watchfiles、pydantic_core、httptools 等无 dist-info，可能通过第三方包间接影响服务，但材料未给间接依赖图。缺信息：完整 dist-info 清单、各包版本、`import` 实测结果、本地模块路径、服务启动日志。总体：重启后最可能起不来的是“有声书阅读器:8767”。
