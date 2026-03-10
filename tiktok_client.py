import logging

from config import TIKTOK_ENABLED, TIKTOK_SEARCH_QUERIES, TIKTOK_MIN_LIKES
from db import is_sent

logger = logging.getLogger(__name__)


async def search_tiktok_videos() -> list[dict]:
    """搜索 TikTok 上 10万+ 点赞的营销视频。

    使用非官方 TikTokApi 库，不稳定，默认关闭。
    失败时优雅降级，返回空列表。
    """
    if not TIKTOK_ENABLED:
        logger.info("TikTok disabled, skipping")
        return []

    results = []
    try:
        from TikTokApi import TikTokApi

        async with TikTokApi() as api:
            await api.create_sessions(
                num_sessions=1,
                sleep_after=3,
                headless=True,
            )
            for query in TIKTOK_SEARCH_QUERIES:
                logger.info(f"Searching TikTok: '{query}'")
                async for video in api.search.videos(query, count=30):
                    video_data = video.as_dict
                    stats = video_data.get("stats", {})
                    likes = stats.get("diggCount", 0)
                    vid = str(video_data.get("id", ""))

                    if likes >= TIKTOK_MIN_LIKES and not is_sent(vid):
                        author = video_data.get("author", {})
                        results.append(
                            {
                                "video_id": vid,
                                "platform": "tiktok",
                                "title": video_data.get("desc", "")[:100],
                                "channel": f"@{author.get('uniqueId', 'unknown')}",
                                "likes": likes,
                                "views": stats.get("playCount", 0),
                                "thumbnail": video_data.get("video", {}).get(
                                    "cover", ""
                                ),
                                "url": f"https://www.tiktok.com/@{author.get('uniqueId', '')}/video/{vid}",
                            }
                        )
    except ImportError:
        logger.warning("TikTokApi not installed. Run: pip install TikTokApi && python -m playwright install")
        return []
    except Exception as e:
        logger.warning(f"TikTok fetch failed: {e}")
        return []

    results.sort(key=lambda x: x["likes"], reverse=True)
    logger.info(f"Total TikTok videos with {TIKTOK_MIN_LIKES:,}+ likes: {len(results)}")
    return results
