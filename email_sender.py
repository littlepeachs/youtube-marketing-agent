import logging
import os
import smtplib
import socks
from datetime import date
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from urllib.parse import urlparse

from jinja2 import Environment, FileSystemLoader

from config import SMTP_HOST, SMTP_PORT, SMTP_USER, SMTP_PASSWORD, EMAIL_TO, EMAIL_FROM, HTTPS_PROXY

logger = logging.getLogger(__name__)

TEMPLATE_DIR = os.path.join(os.path.dirname(__file__), "templates")


def send_digest(youtube_videos: list[dict], tiktok_videos: list[dict]):
    """发送 HTML 格式的每日视频摘要邮件。"""
    if not youtube_videos and not tiktok_videos:
        logger.info("No new videos to send, skipping email")
        return

    if not all([SMTP_USER, SMTP_PASSWORD, EMAIL_TO, EMAIL_FROM]):
        logger.error("Email config incomplete. Check .env file.")
        return

    env = Environment(loader=FileSystemLoader(TEMPLATE_DIR))
    template = env.get_template("digest.html")

    html = template.render(
        date=date.today().strftime("%Y-%m-%d (%A)"),
        youtube_videos=youtube_videos,
        tiktok_videos=tiktok_videos,
    )

    msg = MIMEMultipart("alternative")
    msg["Subject"] = f"Marketing Video Digest - {date.today().strftime('%m/%d')}"
    msg["From"] = EMAIL_FROM
    msg["To"] = EMAIL_TO
    msg.attach(MIMEText(html, "html"))

    with _create_smtp() as server:
        server.starttls()
        server.login(SMTP_USER, SMTP_PASSWORD)
        server.sendmail(EMAIL_FROM, [EMAIL_TO], msg.as_string())

    logger.info(
        f"Digest sent to {EMAIL_TO}: "
        f"{len(youtube_videos)} YouTube + {len(tiktok_videos)} TikTok videos"
    )


def _create_smtp():
    """创建 SMTP 连接，如果配置了代理则通过 SOCKS5 代理连接。"""
    if HTTPS_PROXY:
        parsed = urlparse(HTTPS_PROXY)
        proxy_host = parsed.hostname
        proxy_port = parsed.port
        socks.set_default_proxy(socks.SOCKS5, proxy_host, proxy_port)
        socks.wrap_module(smtplib)
        logger.info(f"SMTP via proxy {proxy_host}:{proxy_port}")
    return smtplib.SMTP(SMTP_HOST, SMTP_PORT, timeout=30)
