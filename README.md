# 知新 · 多源资讯站

股票价格入口：[四市场股票价格](https://aptx.dev/stocks/)。包含 A股、港股、美股、韩股的 80 只代表性股票，电脑端四列并排显示，分别使用 CNY、HKD、USD、KRW。每个市场 20 只，每行用两行文字显示最新价、较前收盘涨跌和行情时间；名称／代码查找同时作用于四个市场，涨跌幅排序在每个市场内进行。手机按宽度自动换列。

发布时将紧凑报价快照内嵌进 HTML，首次打开直接显示，无需再请求股票 JSON；只有手动点击“读取最新快照”才额外读取后台已发布数据。缺少内嵌快照的旧页面回退到可缓存的 JSON 请求。此优化不改变后台每半小时的采集频率。

`scripts/collect_stocks.py` 读取 Yahoo Finance 公开 chart 报价，在原有每小时第 17、47 分钟的工作流中检查并发布。页面显示延迟快照而非实时推送，所有行情时间统一为北京时间；休市时显示最近报价。单股读取失败保留旧报价并标注，从未成功读取时显示“—”。无需新接口密钥，公开接口及定时调度可能延迟或失败。观察名单由采集脚本的 `MARKETS` 维护，当前搜索覆盖该名单。

在 GitHub Pages 上运行的个人阅读站，组织方式参考 [wqu.guru](https://wqu.guru/)，直接采集各发布方公开来源。网站地址：[打开知新首页](https://aptx.dev/) · [原 GitHub Pages 入口](https://0xaptx.github.io/ai-daily/)

自定义域名首页：[aptx.dev](https://aptx.dev/)；资讯入口：[www.aptx.dev/newsHub/](https://aptx.dev/newsHub/)。首页地址保持为 `https://aptx.dev/`；`www` 入口统一跳转到该域名，频道、日报与文章链接保持可用，原 GitHub Pages 地址继续可用。该入口通过 Cloudflare Pages Function 读取已发布的 GitHub Pages 内容，仍由原有 GitHub Actions 更新资讯；部署说明见 [cloudflare/README.md](cloudflare/README.md)。如果此前访问过旧的 301 跳转，可先使用此处末尾带 `/` 的入口避开浏览器旧缓存。

快捷入口：[美股](https://0xaptx.github.io/ai-daily/#/news?topic=stocks) · [港股](https://0xaptx.github.io/ai-daily/#/news?topic=hk) · [X 关注名单](https://0xaptx.github.io/ai-daily/#/x) · [全部信源](https://0xaptx.github.io/ai-daily/#/sources)

## 当前功能

- 首页直接展示各频道内容模块；资讯页默认模块总览，也可切换北京时间倒序时间线。九个频道：AI、投资市场、美股资讯、港股资讯、战争局势、产品商业、开发工具、学术研究、加密 Web3。
- 资讯流按发布时间排序，可筛中文、来源类型、关键词、主题和日期。
- 知新日报默认总结北京时间昨天的资讯，以头版、昨日总览和九个版块呈现；每版选读最多三条，并保留出处。
- 中文标题和摘要：GitHub runner 内运行开源 Qwen 模型，增量生成，保留原文与覆盖进度。
- X 关注名单：首次从 @0xAPTX 导入 27 个已关注账号，保留 6 个补充候选；最新数量以页面为准。全部名单与热帖资格分开，来源与导入时间可核对。
- 每半天 X 关注同步流程：GitHub Actions 北京时间 07:43、19:43 检查，完整分页后更新名单；目前按用户选择保持未启用，缺少凭证或预算为 0 不会请求接口。
- X 热帖监测页及官方 API 接入程序：低于 10 万粉丝的指定账号、互动门槛、采样时间和原帖时间线。默认未启用，见 [接入说明](docs/x-setup.md)。
- 站内热点按过去 24 小时标题关键词计数；不代表全网热度。
- 信源目录显示配置数、读取结果、最近活跃、语言和类型，可在当前浏览器隐藏来源。
- 来源详情和原文链接、原文摘录、更新/发布时间依据、预发布和安全更新标记。
- 收藏快照、已读记录、收藏 JSON 导出、全局搜索、深浅主题和手机布局。
- `site/feed.xml` 提供 RSS 订阅；`site/sources.opml` 导出 RSS 来源。

## 来源与覆盖

首批扩充至 **95 个订阅入口**，其中 **15 个中文入口**。入口数量与独立发布方数量不同；每次构建会重新计算实际状态。

- 国内：DeepSeek 官方更新、量子位、雷峰网、少数派、36氪、钛媒体、爱范儿、InfoQ 中文、Solidot、人人都是产品经理、PANews。
- AI 与研究：OpenAI、Anthropic、Google、Microsoft Research、Apple ML、Ai2、Berkeley、MIT、arXiv 等。
- 工具：Ollama、vLLM、llama.cpp、LangChain、LlamaIndex、Transformers、Diffusers、MLX、Dify、n8n、ComfyUI 等官方版本订阅。
- 美股独立频道：Yahoo Finance 指数新闻、CNBC 财报、WSJ Markets、AMD 与 Intel 投资者公告，以及既有来源中的美股相关报道和美国政策监管。详见 [来源与归类规则](docs/us-stocks.md)。
- 港股独立频道：港交所新闻稿、证券市场通告、香港电台财经、Yahoo 恒指新闻，保留繁体中文。港交所入口不等于全部上市公司披露易公告，详见 [来源与归类规则](docs/hk-stocks.md)。
- 市场与 Web3：美联储、美国 SEC、欧洲央行、日本央行、英格兰银行、CNBC、FT、MarketWatch、CoinDesk、Ethereum、Vitalik、a16z crypto 等。

信息源配置在 `sources.json`。`rss` 适配器支持 RSS/Atom/RDF；Anthropic 从新闻列表发现文章并读取 `NewsArticle.datePublished`，DeepSeek 从中文官方更新页的明确日期 H2 拆分条目。不会拿 sitemap 修改日期当作发布时间。

X 官方 API 适配器已准备，需要配置凭证、关注账号及预算，默认关闭；微信公众号、Telegram、登录或付费墙后的内容未接入。Qwen 当前博客未找到可读取的稳定日期接口，旧博客和空发布订阅未计入有效来源。Hugging Face 包含社区作者内容，标为社区来源。

## 编排与数据边界

中文摘要 **不需要模型 API Key**：`scripts/summarize.py` 在 GitHub 公开标准 runner 上通过 llama.cpp 运行 Apache 2.0 Qwen3-4B-Instruct-2507（Unsloth Q4_K_M 量化），只向本机回环服务发送公开标题和来源短摘录，生成中文标题及短摘要。模型只翻译标题及摘录中的完整句子；残句弃用并退回标题转述。模型未读取全文，结果可能有误，不提供投资建议或重要性判断。原始文本始终保留，页面标识 AI 摘要及生成依据。

首次最多处理 24 条，之后每次最多 64 条、推理约 9 分钟，优先近期并兼顾不同发布方；未覆盖及失败内容保留原文。摘要按输入指纹缓存，来源修改时失效重做。模型失败不影响原文采集和已有摘要。页面显示近期覆盖数；不承诺全部历史即时翻译。

模型权重约 2.50GB，仅在 runner 的 Actions Cache 中保存，Git 与 Pages 不包含权重。下载内容固定版本及 SHA256 校验：

- [Qwen 官方上游模型](https://huggingface.co/Qwen/Qwen3-4B-Instruct-2507)，使用 [Unsloth 量化发布](https://huggingface.co/unsloth/Qwen3-4B-Instruct-2507-GGUF/tree/a06e946bb6b655725eafa393f4a9745d460374c9)：`Qwen3-4B-Instruct-2507-Q4_K_M.gguf`，SHA256 `3605803b982cb64aead44f6c1b2ae36e3acdb41d8e46c8a94c6533bc4c67e597`。
- [llama.cpp 官方运行器 b11788](https://github.com/ggml-org/llama.cpp/releases/tag/b11788)：Linux x64 CPU 二进制，SHA256 `1a1aea87636985bd078e1f6040b03cfee7f985abc580c39a42324fb0137ddc2a`。

公开仓库标准 GitHub-hosted runner 目前免费，GitHub 定时调度和免费政策仍由平台决定。无需 Codex 定时任务，不消耗此对话的模型额度。若以后迁移私有仓库或其他 runner，先核对 Actions 计费。

首页与资讯流按来源时间倒序；日报按完整报道日选读。资讯均显示北京时间时分，仅有日期时单独说明。“多源编排”先限制同一来源数量、排除预发布及明显促销标题，再按时间倒序展示；不代表人工精选。分类与话题使用中英文关键词规则，可能有误。

同一 URL 去重，arXiv 同论文不同分类/版本合并；同标题且相近时间的不同发布方可归并显示。未做跨语言语义事件去重，不把多个 arXiv 分类当成多个独立发布方。

保留最近 90 天已经采集的记录。首次接入的历史深度由来源 feed 提供，无法保证每一天或每个来源完整。首页/近期索引按频道、来源和发布方限量，完整内容写入 `site/data/archive/YYYY-MM-DD.json`，访问历史日期时按需加载。

收藏、已读、隐藏来源和主题保存在当前浏览器，不跨设备同步，清除网站数据会删除。已收藏文章保存快照，超出公共归档期仍可在该浏览器查看和导出。

## 日常怎么用

1. 首页按频道同时展示内容模块；进入港股、美股等频道可看最新动态、市场、公司与公告等分区，或切换完整时间线。首页或资讯页选择频道；“美股”“港股”在顶部有独立入口。
2. 默认按发布时间由新到旧，时间统一为北京时间；可搜索关键词、切换来源类型，或选择日期看完整归档。
3. 勾选“中文可读”只显示中文原文及已有中文摘要的内容；英文摘要按批次补齐，不是每条即时翻译。
4. 点击“原文”查看完整上下文；收藏、已读和隐藏来源仅存在当前浏览器。X 页面查看完整关注名单及同步状态。

## 自动任务与费用

| 任务 | 计划（北京时间） | 当前状态 | 凭证与费用 |
|---|---|---|---|
| 新闻收集、留档、发布 | 每小时，第 17 分钟 | 已启用 | 公开 RSS，无外部付费接口 |
| 汇率检查与发布 | 每半小时，第 17、47 分钟 | 已启用 | ECB 官方参考价，无 API 密钥 |
| 中文标题与摘要 | 定时/手动任务及相关脚本或信源变更时 | 已启用，增量处理 | 公开标准 runner 运行开源模型，无模型 API Key |
| X 关注名单同步 | 每天 07:43、19:43（每 12 小时） | 流程已准备，**未启用** | 需要 `X_BEARER_TOKEN` 和批准预算 |
| [中文 X 涨粉榜](https://aptx.dev/rank/) | 每小时新闻任务中检查 | 已启用 | wqu.guru 公开 API，免密钥 |
| X 热帖检测 | 每小时新闻任务中检查 | **未启用** | 需要独立启用开关；与关注同步共用预算 |

GitHub 运行任务与 X 提供数据是两件事。当前 `followingSync.enabled: false`、`enabled: false`、`monthlyBudgetUsd: 0`，不会调用 X 付费接口。以后仅同步关注时，可只启用 `followingSync.enabled`，热帖检测继续关闭；配置步骤与官方价格见 [X 接入说明](docs/x-setup.md)。GitHub 自动运行不需要此聊天保持打开。

## 中文 X 涨粉榜

[涨粉榜](https://aptx.dev/rank/) 使用 [wqu.guru 公开榜单接口](https://wqu.guru/api/public/rank) 的 `rise` 数据。原榜标注来源为 Tutti。按 UTC 最近 7 天净增降序排列，收录净增至少 1,000 且期末粉丝数低于 100 万的账号。按期末粉丝量分档，搜索保留当前档位和排序下的名次。标有 ≈ 的数据按日榜加总，可能高估净增。只展示统计期内的摘要。

运行 `python scripts/collect_rank.py` 可单独刷新 `site/data/rank.json`。现有新闻任务通过 `collect_x.py` 同步榜单，无需启用付费 X 热帖采集。上游每日更新，接口异常、空榜或日期倒退时保留上次快照。页面读取站内快照，头像从 wqu.guru 按需加载。

## 更新与部署

`.github/workflows/daily.yml` 计划每小时（每小时第 17 分钟）采集、补充中文摘要，提交生成的数据并部署到 GitHub Pages。每天 07:43、19:43 另有关注名单检查任务（目前未启用接口）。手动触发也会补充摘要并检查关注同步；仅页面或关注名单变更的 push 复用已有摘要，避免阻塞发布；采集或摘要脚本、来源配置变更的 push 会重新运行摘要。GitHub 调度可能延迟，公开仓库长期无活动时可能暂停；请查看 Actions 实际结果。

排队的任务启动时读取最新 `main`。保存历史前后核对远端版本；遇到并发提交时跳过旧结果及部署，由后续任务重新采集，避免推送冲突或覆盖新代码。真实的网络、权限错误仍会报错。

单源失败保留历史并展示失败状态；正常但没有近 90 天有效内容显示“暂无近期内容”；全部来源失败时中止当次发布。仅 `site/` 目录发布到 Pages。

```sh
python3 -m unittest discover -s tests -v
python3 scripts/collect.py
node --check site/app.js
python3 -m http.server 8765 --directory site --bind 127.0.0.1
```

主要文件：`sources.json` 管理新闻来源；`x-watchlist.json` 管理关注名单、两个启用开关和共用预算；`scripts/collect.py` 收集新闻；`scripts/sync_x_following.py` 同步关注；`scripts/collect_x.py` 检测热帖；`site/data/` 存放公开生成数据。

采集和测试需要 Python 3.9+、curl，无 pip 依赖。摘要任务需要 Python 3.12+ 和 Linux x64 runner；下载并缓存上述模型及运行器。GitHub 自动提交和 Pages 发布使用平台提供的短期 `GITHUB_TOKEN`，无需配置个人 token。X API Bearer Token 与此不同，仅启用 X 时需要。参考 [GitHub Pages 工作流文档](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages)。

## 昨日资讯报

[打开知新日报](https://aptx.dev/newsHub/#/daily)。默认回顾北京时间昨天 00:00—23:59 的已收录资讯，可按日期翻阅往期；不把今天尚未结束的资讯当作完整日报。

- 报纸式头版、昨日总览、速读要点和九个分栏；每段保留来源编号，并可打开出处与原文。支持浏览器打印或另存 PDF。
- 后台从完整日期归档去重，过滤预发布及推广内容，按版块与发布方分散选读，最多每版 3 条；编排顺序不是全网重要性排名。
- 免费 Qwen 模型为昨天生成整报综述和版块摘要，基于每版选读中的 2 条标题与短摘录；没有阅读全文。引文编号或数字校验失败时保留来源摘编，不补造日报；来源摘编也会将具体新闻内容压缩为总览与版块提要，并保留出处。
- 摘要随来源内容变化失效重建。历史版保留已生成的 AI 综述；没有整报综述的往期显示来源摘编，按 90 天归档窗口保留。
- `scripts/daily_edition.py` 生成 `site/data/editions/YYYY-MM-DD.json`；原有每小时 Actions 在采集后生成并发布，网页访问不调用模型。

## 汇率观察

[打开汇率板块](https://aptx.dev/#/fx)。覆盖人民币、美元、港币、欧元、日元、英镑、新加坡元、澳元、加元、瑞士法郎、韩元、新西兰元、泰铢、马来西亚林吉特和印度卢比。默认展示每 1 单位外币折合人民币（CNY / RMB），可切换折算币种、查看 30 / 90 日及 1 / 3 / 5 / 10 年走势图，以及使用金额换算器。

汇率直接采集[欧洲央行近 90 日官方 XML](https://www.ecb.europa.eu/stats/eurofxref/eurofxref-hist-90d.xml)，不需要 API 密钥。GitHub Actions 每半小时检查一次（每小时第 17、47 分钟）；ECB 通常在工作日欧洲时间约 16:00 发布，周末与休市日沿用最新公布值。页面分别标明数据日期和最近检查时间，不将每日参考价称作实时行情。第 47 分钟的任务只检查汇率，不重复采集新闻或运行摘要；可用手动运行参数 `fx_only=true` 单独刷新汇率。

所有货币对采用同一公布日的欧元汇率交叉换算。较前次变化比较前一公布日；7 / 30 日变化比较对应日期或之前最近公布日，缺少历史时显示空缺。采集失败或来源退回更早日期时保留上次有效数据并显示状态，不补造价格；超过 4 日没有新公布值时提示数据可能滞后。参考价不含银行点差、现钞/现汇价差或手续费。

本地更新：`python3 scripts/collect_fx.py`。近期数据在 `site/data/fx.json`；长期历史在 `site/data/fx-history/`，按年份保存，通过 `index.json` 记录实际覆盖范围。首次初始化或历史文件缺失时读取 ECB 完整历史 XML，保留最近十个完整年份及当年；后续半小时任务只合并最近 90 日，不反复下载全量。发布时把近一年历史压缩内嵌到页面，并为三年、五年、十年分别生成紧凑数据包；年份文件保留为原始归档与兼容回退。

年份范围按最新公布日期的日历周年截取（闰日回退至 2 月 28 日），不将一年近似为 365 天。长周期曲线保留首尾点及分组高低点抽样绘制，区间变化和高低值按完整日数据计算；图表悬停或点按时显示最近公布日的日期和汇率，定位使用完整日数据（包含未绘制的抽样外日期）；支持键盘左右逐日查看及 Home / End 跳至首尾；缺少历史时明确提示，不使用 90 日数据冒充多年走势。换算和绘图在 `site/fx.js`。运行 `python3 -m unittest discover -s tests -v` 与 `node --test tests/test_fx_math.cjs cloudflare/test_proxy.mjs` 检查数据保留、周末基准与换算方向。

汇率页独立于新闻索引加载。`version_assets.py` 每次发布调用 `build_fx_bootstrap.py`，将近期报价及近一年完整公布日历史以内嵌 JSON 随 HTML 发布；30 日、90 日、一年图表首次打开无需额外数据请求。三年、五年、十年各只读取一个紧凑数组包，保留全部日期、币种与原始数值，按内容摘要标记版本，并在本机缓存已读取的版本。自定义域名优先直读公开 GitHub Pages 数据，使用匿名跨域请求；源站 4 秒内未完成或失败时回退自定义域名入口。下次进入可直接复用；新数据发布后自动换版，仍按每半小时的 Actions 流程更新。已有年份文件继续供旧页面兼容读取。

汇率及历史请求的响应与 JSON 读取均有 15 秒超时；重复请求合并，旧请求不会覆盖新选择，较短范围的慢响应也不会丢掉已加载的更长历史。鼠标提示按动画帧节流，并复用数字格式化器。可运行 `node --test tests/test_fx*.cjs cloudflare/test_proxy.mjs` 检查零请求的一年首屏、长期单请求与缓存、数据完整性、慢请求和新闻入口回归。

## 战争局势频道

[打开战争局势](https://aptx.dev/#/news?topic=conflict)。接入联合国和平与安全、联合国中文新闻、半岛电视台、卫报的公开 RSS，与现有每小时采集一同更新。联合国通报标为官方来源，两家媒体标为媒体报道；联合国两个入口属于同一发布方。

综合新闻源按标题中的实际冲突、停火、军事行动关键词筛选，或冲突地区与外交／人道关键词共同命中；排除贸易战、价格战等比喻用法。联合国和平与安全专栏直接收录，覆盖和平进程与维和通报。现有财经新闻涉及实际冲突时也可跨频道展示。关键词分类可能误判，不保证全球冲突完整覆盖。

频道提供停火与外交、人道与救援、机构通报、局势动态分区，支持原有日期、来源类型、语言、关键词筛选及收藏。日报也纳入此频道。英文摘要沿用分批生成，原文摘录与当事方说法不等于本站独立核实。

## APTX 工具箱

[工具箱](https://aptx.dev/#/tools) 是站内独立功能区，支持工具搜索和分类，不依赖资讯索引即可打开。桌面主导航、手机底部导航和首页均提供入口。

首个工具：[照片增加水印](https://aptx.dev/tools/watermark/)。页面完全在本地处理照片，保留手机适配、全图平铺、批量导出及独立的网络连接限制，不加载资讯脚本。

### 扩展新工具

1. 在 `site/tools/<tool-id>/index.html` 添加独立工具页面，按需放置该工具的静态资源。
2. 在 `site/tools.js` 的 `tools` 注册表补充 `id`、`name`、`category`、`description`、`href`、`tags`、`keywords` 和 `mark`。
3. 分类、数量、搜索结果和卡片由注册表自动生成；工具页面提供返回 `../../#/tools` 的入口。
4. 运行 `python3 scripts/version_assets.py`、相关检查后推送 `main`，沿用既有 GitHub Pages 发布和 aptx.dev 路由，无需为每个工具修改 Cloudflare。

照片增加水印来自 [0xAPTX/photo-watermark](https://github.com/0xAPTX/photo-watermark)，本次集成基于提交 `2eb488958217f4bf1ce40399492c647181698e3d`，许可证保存在 `site/tools/watermark/LICENSE`。更新水印时同步该仓库的 `dist/index.html`，保留本站标题与返回工具箱入口。

## 简洁网址

自定义域名使用普通路径，例如 `/news/`、`/fx/`、`/daily/` 和 `/tools/`；筛选条件保留在查询参数中。原来的 `#/…` 链接打开后自动转换，GitHub Pages 原入口仍兼容井号链接。文章链接使用 `/article/?date=…&id=…`，可直接打开与刷新。

`scripts/version_assets.py` 在更新静态资源版本后生成各板块的 HTML 入口，随原有 GitHub Pages 流程发布；`save_history.py` 同时提交这些入口，确保汇率内嵌快照与首页一致。既有 Cloudflare 代理可直接读取这些静态入口，无需修改域名配置。
