# -*- coding: utf-8 -*-
import json, urllib.request

repos = ["HKUDS/LightRAG", "microsoft/graphrag", "infiniflow/ragflow", "khoj-ai/khoj",
         "topoteretes/cognee", "getzep/graphiti", "mem0ai/mem0", "basicmachines-co/basic-memory",
         "Mintplex-Labs/anything-llm", "open-webui/open-webui", "OSU-NLP-Group/HippoRAG"]
for r in repos:
    try:
        req = urllib.request.Request(f"https://api.github.com/repos/{r}", headers={"User-Agent": "probe", "Accept": "application/vnd.github+json"})
        d = json.loads(urllib.request.urlopen(req, timeout=15).read())
        lic = (d.get("license") or {}).get("spdx_id")
        print(f"{r:32} stars={d.get('stargazers_count'):>7}  license={lic}  pushed={str(d.get('pushed_at'))[:10]}  lang={d.get('language')}")
    except Exception as e:
        print(r, "ERR", type(e).__name__, str(e)[:60])
