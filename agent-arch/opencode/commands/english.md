---
description: 用本机 LanguageTool 检查英文拼写与语法，给出逐条修改
---
用本机 LanguageTool 检查下面这段英文。把原文通过 stdin 或 --file 传给 `python <WORKSPACE>\agentworkplace3\grammar-probe\ltcheck.py`（脚本会在 server 没起时自动拉起 `127.0.0.1:8081`）。
逐条输出：错处原文 → 建议改法（取第一条合理替换）、规则 id 与一句说明；没有命中就回 "OK"。只修错，不改风格、不重写句子。

$ARGUMENTS
