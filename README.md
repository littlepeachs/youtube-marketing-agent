# Marketing Video Digest Agent

每天自动从 YouTube 抓取 10万+ 点赞的产品推销视频，通过 MiniMax AI 智能审核，筛选出真正在推销产品的高质量视频，邮件推送摘要。

## 工作流程

```mermaid
flowchart TD
    A[⏰ 每天早上 9:00 Cron 触发] --> B[📂 加载搜索关键词]
    B --> C{keywords.json 存在?}
    C -->|是| D[使用 AI 生成的动态关键词]
    C -->|否| E[使用 config.py 默认关键词]
    D --> F[🔍 YouTube Data API 搜索]
    E --> F

    F --> G[search.list 按播放量排序\n每个关键词最多 50 个结果]
    G --> H[videos.list 批量获取统计数据]
    H --> I[客户端过滤: 点赞数 ≥ 100,000]
    I --> J[跨关键词去重, 取 Top 30 候选]

    J --> K[🤖 MiniMax AI 逐个审核]
    K --> L{视频是否在推销具体产品?}
    L -->|✅ 通过 score ≥ 60| M[加入通过列表]
    L -->|❌ 拒绝| N[过滤掉\n教程/娱乐/新闻类]

    M --> O[按 AI 分数 + 点赞数排序]
    O --> P[取 Top 10 视频]

    P --> Q[📧 生成 HTML 邮件]
    Q --> R[SMTP 发送到指定邮箱]
    R --> S[💾 SQLite 标记已发送\n避免重复推送]

    S --> T[🧠 AI 生成明天的关键词]
    T --> U[保存到 keywords.json]
    U --> V[✅ 完成]

    style A fill:#4CAF50,color:#fff
    style K fill:#FF9800,color:#fff
    style T fill:#FF9800,color:#fff
    style R fill:#2196F3,color:#fff
    style V fill:#4CAF50,color:#fff
    style N fill:#f44336,color:#fff
```

## 架构说明

| 组件 | 文件 | 说明 |
|------|------|------|
| 配置中心 | `config.py` | 搜索关键词、点赞阈值、API 配置 |
| YouTube 搜索 | `youtube_client.py` | 两步搜索: search → statistics 过滤 |
| AI 审核 | `ai_agent.py` | MiniMax AI 判断视频是否在推销产品，打分 0-100 |
| 去重存储 | `db.py` | SQLite 记录已发送视频 |
| 邮件推送 | `email_sender.py` | Jinja2 模板 + SMTP 发送 HTML 邮件 |
| TikTok | `tiktok_client.py` | 非官方 API，默认关闭 |
| 入口 | `main.py` | 串联所有组件 |

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 申请 YouTube Data API Key

1. 打开 [Google Cloud Console](https://console.cloud.google.com/)
2. 创建新项目（或选择已有项目）
3. 左侧菜单 → **APIs & Services** → **Library**
4. 搜索 **YouTube Data API v3**，点击 **Enable**
5. 左侧菜单 → **APIs & Services** → **Credentials**
6. 点击 **Create Credentials** → **API Key**
7. 复制 API Key

> 免费额度：每天 10,000 单位。本工具每次运行约消耗 1,000 单位，完全够用。

### 3. 申请 MiniMax API Key

1. 打开 [MiniMax 开放平台](https://platform.minimaxi.com/)
2. 注册并创建 API Key
3. 复制 API Key

### 4. 配置邮箱（Gmail 示例）

Gmail 需要使用 App Password（不是登录密码）：

1. 打开 [Google Account](https://myaccount.google.com/)
2. **Security** → **2-Step Verification**（必须先开启两步验证）
3. 页面底部 → **App passwords**
4. 选择 "Mail"，生成密码，复制 16 位密码

### 5. 创建 .env 文件

```bash
cp .env.example .env
```

编辑 `.env`，填入你的配置：

```
YOUTUBE_API_KEY=你的YouTube API Key
MINIMAX_API_KEY=你的MiniMax API Key
SMTP_USER=you@gmail.com
SMTP_PASSWORD=xxxx xxxx xxxx xxxx
EMAIL_FROM=you@gmail.com
EMAIL_TO=you@gmail.com
```

如果在国内需要代理：

```
HTTP_PROXY=http://127.0.0.1:7890
HTTPS_PROXY=http://127.0.0.1:7890
```

### 6. 测试运行

```bash
python main.py
```

### 7. 设置每日定时任务（每天早上 9:00）

```bash
bash setup_cron.sh
```

查看日志：
```bash
tail -f /tmp/video_digest.log
```

## 自定义搜索关键词

编辑 `config.py` 中的 `YOUTUBE_SEARCH_QUERIES` 列表：

```python
YOUTUBE_SEARCH_QUERIES = [
    "product review",
    "product unboxing",
    "your custom keyword",
]
```

> AI 会根据每天的搜索结果自动优化关键词，保存在 `keywords.json` 中。

## TikTok（可选）

TikTok 没有公开搜索 API，使用非官方库，默认关闭。如需开启：

```bash
pip install TikTokApi playwright
python -m playwright install
```

在 `.env` 中设置 `TIKTOK_ENABLED=true`。

> 注意：TikTok 非官方 API 不稳定，可能随时失效。YouTube 部分不受影响。
