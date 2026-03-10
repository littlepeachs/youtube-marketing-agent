import asyncio
import json
import logging
import os

from db import init_db, mark_sent
from youtube_client import search_videos as search_youtube
from tiktok_client import search_tiktok_videos
from ai_agent import review_video, generate_keywords
from email_sender import send_digest
from config import YOUTUBE_SEARCH_QUERIES, YOUTUBE_MAX_VIDEOS, KEYWORDS_PATH

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s - %(message)s",
)
logger = logging.getLogger(__name__)


def _load_keywords() -> list[str]:
    """加载动态关键词，如果没有则用默认关键词。"""
    if os.path.exists(KEYWORDS_PATH):
        with open(KEYWORDS_PATH, "r") as f:
            keywords = json.load(f)
            logger.info(f"Loaded {len(keywords)} dynamic keywords from {KEYWORDS_PATH}")
            return keywords
    return YOUTUBE_SEARCH_QUERIES


def _save_keywords(keywords: list[str]):
    """保存 AI 生成的关键词供下次使用。"""
    with open(KEYWORDS_PATH, "w") as f:
        json.dump(keywords, f, indent=2, ensure_ascii=False)
    logger.info(f"Saved {len(keywords)} keywords to {KEYWORDS_PATH}")


def run():
    init_db()

    # 1. 加载关键词（动态 or 默认）
    keywords = _load_keywords()

    # 2. YouTube 搜索（多拿一些，给 AI 审核留余量）
    logger.info("Fetching YouTube videos...")
    yt_videos = search_youtube(keywords=keywords, max_videos=YOUTUBE_MAX_VIDEOS * 3)
    logger.info(f"Found {len(yt_videos)} candidate YouTube videos")

    # 3. AI 审核：过滤出真正在推销产品的视频
    logger.info("AI reviewing videos...")
    approved = []
    rejected = []
    for video in yt_videos:
        result = review_video(video)
        video["ai_score"] = result["score"]
        video["ai_reason"] = result["reason"]
        if result["approved"] and result["score"] >= 60:
            approved.append(video)
        else:
            rejected.append(video)

    logger.info(f"AI review: {len(approved)} approved, {len(rejected)} rejected")

    # 按 AI 分数 + 点赞数综合排序，取 top N
    approved.sort(key=lambda x: (x["ai_score"], x["likes"]), reverse=True)
    final_videos = approved[:YOUTUBE_MAX_VIDEOS]

    # 4. TikTok
    logger.info("Fetching TikTok videos...")
    tt_videos = asyncio.run(search_tiktok_videos())
    logger.info(f"Found {len(tt_videos)} new TikTok videos")

    # 5. 发送邮件
    send_digest(final_videos, tt_videos)

    # 6. 标记已发送
    for v in final_videos + tt_videos:
        mark_sent(v["video_id"], v["platform"], v["title"])

    # 7. AI 生成明天的关键词
    if final_videos:
        logger.info("AI generating keywords for tomorrow...")
        new_keywords = generate_keywords(final_videos, keywords)
        _save_keywords(new_keywords)

    logger.info(f"Daily digest complete: {len(final_videos)} videos sent")


if __name__ == "__main__":
    run()
