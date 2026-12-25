## 前提与口径

- 多数搜索 API **不是 OpenAI chat 兼容**，不能直接填入 Cherry Studio 的 OpenAI 兼容 Provider 来替代内置 web_search；实际接入主要看是否支持 **MCP**，或能否自建/自定义工具。
- Cherry Studio 内置 web_search 是否允许切换 provider、当前版本是否支持 MCP：**存疑**，需版本号与设置页确认。
- 下列价格、免费额度、配额均基于知识截止记忆，统一标 **待核验**，以各服务官方定价页为准。

## 方案对比

| 方案 | 免费额度 | 付费价格 | 是否要 key | 接入难度（OpenAI 兼容 / MCP / 自建） | 优缺点 |
|---|---|---|---|---|---|
| Tavily | 有免费层，按月发 credits，记忆中约 1,000 credits/月（待核验） | 订阅制/按量，起价与单价待核验 | 要 | 低：REST API；有官方/社区 MCP；非 OpenAI chat 兼容 | 优：面向 LLM/RAG，返回摘要+来源，参数少，MCP 现成，改造成本低；缺：免费额度有限，国内直连稳定性待核验，结果偏英文需调参 |
| Brave Search API | 有免费层，记忆中约 2,000 查询/月、1 QPS（待核验）；是否需绑卡待核验 | 阶梯按查询量，价格待核验 | 要 | 低：REST；社区 MCP；非 OpenAI 兼容 | 优：独立索引、隐私友好、单价相对低、结果质量较好；缺：中文结果一般，免费层条款/绑卡待核验，国内可达性待核验 |
| SearXNG 自建 | 软件免费；成本为服务器/带宽（待核验） | 无 API 费；服务器费用待核验 | 不要（自建可加鉴权） | 中高：Docker 自建，需开 JSON 输出；可封装 MCP 或自定义；非 OpenAI 兼容 | 优：零 API 成本、聚合多引擎、隐私可控、可部署在境内；缺：运维与反爬导致不稳定、需自己限流缓存、公共实例不可靠 |
| Google Programmable Search Engine | 100 查询/天（待核验） | 约 $5/1000 查询，日上限约 10k（待核验） | 要（API key + CX） | 低-中：REST；社区 MCP；非 OpenAI 兼容 | 优：谷歌结果质量、中文好、稳定；缺：免费配额低、需建 CX、结果条数与字段受限、付费需结算 |
| Serper.dev | 一次性约 2,500 次（待核验） | 查询包/订阅，价格待核验 | 要 | 低：REST；有 MCP；非 OpenAI 兼容 | 优：便宜快、Google 结果、接入简单；缺：免费是一次性、非官方 Google、合规风险待核验 |
| SerpAPI | 约 100 次/月（待核验） | 订阅制，价格待核验 | 要 | 低：REST；有 MCP；非 OpenAI 兼容 | 优：引擎多、结构化好；缺：贵、免费少 |
| Bing Search API（Azure） | 已退役/不再新开（待核验） | — | 要（原 Azure） | — | 优：曾稳定；缺：微软已宣布退役（2025-08-11，待核验），不建议新接入 |
| DuckDuckGo（非官方抓取） | 抓取 HTML/Lite，免费 | 无 | 不要 | 中：非官方库/自建代理；无官方 MCP；非 OpenAI 兼容 | 优：免费无 key；缺：无官方 API、易限流/封禁、解析脆弱、不适合生产 |
| Kagi Search API | 无免费层（待核验） | 订阅+API 按量，价格待核验 | 要 | 中：REST；MCP 待核验；非 OpenAI 兼容 | 优：质量高、无广告、隐私；缺：贵、无免费、中文一般 |
| Jina AI Search / Reader | 有免费 token 额度（待核验） | 按 token，价格待核验 | 要（部分端点可无 key 限流） | 低：REST；有 MCP；非 OpenAI 兼容 | 优：搜索+正文抓取一体、LLM 友好；缺：搜索索引覆盖待核验、额度规则待核验 |
| Perplexity API（Sonar） | 无免费搜索 API，可能有试用信用（待核验） | 按 token，价格待核验 | 要 | 低：OpenAI 兼容 chat completions，带 citations | 优：OpenAI 兼容、带引用、答案质量高；缺：答案引擎非原始结果列表、成本高、结果不可控 |
| OpenAI Responses API web_search | 无 | 按 token/调用，价格待核验 | 要 | 低：OpenAI 生态；非独立搜索 API | 优：与 OpenAI 模型集成；缺：绑定 OpenAI、成本、不能直接替换 Cherry 内置搜索 |
| Exa（付费续用） | 已耗尽（用户提供） | 价格待核验 | 要 | 低：Cherry 内置已支持 | 优：零改造；缺：需付费 |
| 其他小众/自建（Mojeek、You.com、Marginalia、Whoogle、4get 等） | 各异（待核验） | 各异（待核验） | 各异 | 中-高：REST/自建；MCP 生态小 | 优：补充选择；缺：生态小、MCP 少、稳定性待核验 |

## 推荐排序

| 排序 | 方案 | 理由 | 适用场景 |
|---|---|---|---|
| 1 | Tavily | 免费层按月重置、专为 LLM 设计、MCP 现成，替换 Exa 的改造成本最低 | 先顶替 Exa；个人/小团队轻中度调用 |
| 2 | Brave Search API | 免费层可持续、独立索引、单价相对低、有社区 MCP | 注重隐私与成本、英文为主 |
| 3 | Google Programmable Search Engine | 结果质量与中文最好，每日免费额度稳定 | 轻度使用、查询量 <100/天 |
| 4 | SearXNG 自建 | 零 API 成本、可境内部署、可聚合多引擎 | 有运维能力、调用量大、隐私要求高 |
| 5 | Serper.dev | Google 结果、便宜快、接入简单 | 能接受第三方 Google 代理、轻度付费 |
| 6 | Jina AI Search / Reader | 搜索+正文抓取一体，适合 RAG | 需要抓正文而不仅是结果列表 |
| 7 | Perplexity API | OpenAI 兼容、带 citations | 需要答案型结果而非原始列表 |
| 8 | SerpAPI | 引擎多、结构化好，但贵且免费少 | 多引擎结构化需求 |
| 9 | Kagi Search API | 质量高但无免费层、价格高 | 预算充足、质量优先 |
| 10 | DuckDuckGo 非官方 | 免费无 key，但无官方 API、易封 | 仅试验，不建议生产 |
| 11 | Bing Search API | 已退役，不建议新接入 | 不推荐 |

**总原则**：先看能否用现成 MCP 低成本接入；再看免费额度是否按月可持续；再看中文结果与国内可达性；最后按调用量决定付费或自建。

## 存疑与缺失信息

- Cherry Studio 版本号、是否支持 MCP、内置 web_search 是否可换 provider：**存疑**；缺版本号与设置页截图。
- 各服务最新免费额度、价格、绑卡/条款：**待核验**；缺官方定价页。
- 国内网络可达性：**待核验**；缺你的网络环境与是否可代理。
- 月查询量/峰值 QPS：缺，决定选免费层还是自建/付费。
- 是否需要中文结果、时间范围过滤、正文抓取、结果条数：缺。
- 是否接受第三方 Google 结果代理的合规风险：缺。
- SearXNG 部署环境（Docker、公网 IP、域名、反代）：缺。
