import logging

import httplib2
from googleapiclient.discovery import build

from config import (
    YOUTUBE_API_KEY,
    YOUTUBE_SEARCH_QUERIES,
    YOUTUBE_MIN_LIKES,
    YOUTUBE_MAX_RESULTS_PER_QUERY,
    HTTPS_PROXY,
)
from db import is_sent

logger = logging.getLogger(__name__)


def _get_service():
    if HTTPS_PROXY:
        proxy_info = httplib2.proxy_info_from_url(HTTPS_PROXY)
        http = httplib2.Http(proxy_info=proxy_info, timeout=30)
        return build("youtube", "v3", developerKey=YOUTUBE_API_KEY, http=http)
    return build("youtube", "v3", developerKey=YOUTUBE_API_KEY)


def search_videos(keywords: list[str] | None = None, max_videos: int = 30) -> list[dict]:
    """搜索产品推销相关的高赞视频，支持动态关键词。"""
    youtube = _get_service()
    queries = keywords or YOUTUBE_SEARCH_QUERIES
    results = []

    for query in queries:
        logger.info(f"Searching YouTube: '{query}'")
        try:
            search_resp = (
                youtube.search()
                .list(
                    q=query,
                    part="id",
                    type="video",
                    order="viewCount",
                    maxResults=YOUTUBE_MAX_RESULTS_PER_QUERY,
                )
                .execute()
            )
        except Exception as e:
            logger.error(f"Search failed for '{query}': {e}")
            continue

        video_ids = [
            item["id"]["videoId"]
            for item in search_resp.get("items", [])
            if item["id"].get("videoId")
        ]

        if not video_ids:
            logger.info(f"No results for '{query}'")
            continue

        try:
            videos_resp = (
                youtube.videos()
                .list(
                    id=",".join(video_ids),
                    part="snippet,statistics",
                )
                .execute()
            )
        except Exception as e:
            logger.error(f"Failed to fetch video stats: {e}")
            continue

        for video in videos_resp.get("items", []):
            vid = video["id"]
            stats = video.get("statistics", {})
            snippet = video.get("snippet", {})
            likes = int(stats.get("likeCount", 0))

            if likes >= YOUTUBE_MIN_LIKES and not is_sent(vid):
                results.append(
                    {
                        "video_id": vid,
                        "platform": "youtube",
                        "title": snippet.get("title", ""),
                        "channel": snippet.get("channelTitle", ""),
                        "likes": likes,
                        "views": int(stats.get("viewCount", 0)),
                        "thumbnail": snippet.get("thumbnails", {})
                        .get("high", {})
                        .get("url", ""),
                        "url": f"https://www.youtube.com/watch?v={vid}",
                    }
                )

    # 跨关键词去重
    seen = set()
    unique = []
    for v in results:
        if v["video_id"] not in seen:
            seen.add(v["video_id"])
            unique.append(v)

    unique.sort(key=lambda x: x["likes"], reverse=True)
    unique = unique[:max_videos]
    logger.info(f"Total unique YouTube videos with {YOUTUBE_MIN_LIKES:,}+ likes: {len(unique)}")
    return unique
