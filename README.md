# Marketing Video Digest Agent

每天自动从 YouTube 抓取 10万+ 点赞的产品营销视频，通过邮件推送摘要。

## 快速开始

### 1. 安装依赖

```bash
cd youtube_agent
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

> 免费额度：每天 10,000 单位。本工具每次运行约消耗 600 单位，完全够用。

### 3. 配置邮箱（Gmail 示例）

Gmail 需要使用 App Password（不是登录密码）：

1. 打开 [Google Account](https://myaccount.google.com/)
2. **Security** → **2-Step Verification**（必须先开启两步验证）
3. 页面底部 → **App passwords**
4. 选择 "Mail"，生成密码，复制 16 位密码

### 4. 创建 .env 文件

```bash
cp .env.example .env
```

编辑 `.env`，填入你的 API Key 和邮箱信息：

```
YOUTUBE_API_KEY=AIzaSy...你的key
SMTP_USER=you@gmail.com
SMTP_PASSWORD=xxxx xxxx xxxx xxxx
EMAIL_FROM=you@gmail.com
EMAIL_TO=you@gmail.com
```

### 5. 测试运行

```bash
python main.py
```

### 6. 设置每日定时任务（每天早上 9:00）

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
    "product marketing",
    "growth hacking",
    "your custom keyword",
]
```

## TikTok（可选）

TikTok 没有公开搜索 API，使用非官方库，默认关闭。如需开启：

```bash
pip install TikTokApi playwright
python -m playwright install
```

在 `.env` 中设置 `TIKTOK_ENABLED=true`。

> 注意：TikTok 非官方 API 不稳定，可能随时失效。YouTube 部分不受影响。
