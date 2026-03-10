import json
import logging
from openai import OpenAI

from config import MINIMAX_API_KEY, MINIMAX_BASE_URL, MINIMAX_MODEL, HTTPS_PROXY

logger = logging.getLogger(__name__)


def _get_client():
    """创建 MiniMax 客户端（兼容 OpenAI SDK）。"""
    http_client = None
    if HTTPS_PROXY:
        import httpx
        http_client = httpx.Client(proxy=HTTPS_PROXY)

    return OpenAI(
        api_key=MINIMAX_API_KEY,
        base_url=MINIMAX_BASE_URL,
        http_client=http_client,
    )


def review_video(video: dict) -> dict:
    """
    AI 审核视频是否真的在推销某个具体产品。

    返回: {"approved": bool, "score": float, "reason": str}
    """
    client = _get_client()

    prompt = f"""你是一个视频内容审核专家。请判断以下 YouTube 视频是否是"在推销某个具体产品"的视频。

视频标题: {video['title']}
频道名称: {video['channel']}
点赞数: {video['likes']:,}
播放量: {video['views']:,}

判断标准：
✅ 应该通过的视频类型：
- 产品测评/开箱视频（如 iPhone 14 开箱、特斯拉试驾）
- 产品广告/宣传片（如 Nike 广告、可口可乐广告）
- 产品发布会/演示（如 Apple 发布会、游戏 Demo）
- 产品推荐/种草视频（如"这款耳机太好用了"）

❌ 应该拒绝的视频类型：
- 营销教程（如"如何做产品营销"、"营销策略课程"）
- 纯娱乐内容（如搞笑视频、音乐 MV、游戏实况）
- 新闻报道（如"某公司发布新品"的新闻）
- Vlog/生活记录（除非明确在推荐某产品）

请以 JSON 格式回复：
{{
  "approved": true/false,
  "score": 0-100 的分数（越高越符合"推销产品"的定义）,
  "reason": "简短说明理由（中文，20字以内）"
}}

只返回 JSON，不要其他内容。"""

    try:
        response = client.chat.completions.create(
            model=MINIMAX_MODEL,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3,
        )

        result_text = response.choices[0].message.content.strip()
        # 提取 JSON（可能被 markdown 包裹）
        if "```json" in result_text:
            result_text = result_text.split("```json")[1].split("```")[0].strip()
        elif "```" in result_text:
            result_text = result_text.split("```")[1].split("```")[0].strip()

        result = json.loads(result_text)
        logger.info(f"AI review: {video['title'][:50]}... → {result['approved']} (score={result['score']})")
        return result

    except Exception as e:
        logger.error(f"AI review failed: {e}")
        # 失败时默认通过，避免误杀
        return {"approved": True, "score": 50, "reason": "AI 审核失败，默认通过"}


def generate_keywords(approved_videos: list[dict], current_keywords: list[str]) -> list[str]:
    """
    根据今天通过审核的高质量视频，动态生成明天的搜索关键词。

    策略：
    - 分析通过审核的视频标题，提取产品类别和营销形式
    - 保留 50% 当前关键词（稳定性）
    - 生成 50% 新关键词（探索性）
    """
    if not approved_videos:
        logger.info("No approved videos, keeping current keywords")
        return current_keywords

    client = _get_client()

    video_titles = "\n".join([f"- {v['title']}" for v in approved_videos[:10]])

    prompt = f"""你是一个 YouTube 搜索关键词优化专家。

今天我用这些关键词搜索到了高质量的产品推销视频：
当前关键词: {', '.join(current_keywords)}

今天通过审核的视频标题：
{video_titles}

请根据这些成功案例，生成 10 个新的英文搜索关键词，用于明天搜索更多类似的产品推销视频。

要求：
1. 保留 5 个当前效果好的关键词
2. 生成 5 个新关键词（基于今天的成功案例，探索新的产品类别或营销形式）
3. 关键词要具体、可搜索，避免太宽泛（如"marketing"）
4. 优先覆盖不同产品类别（科技、美妆、汽车、食品等）

以 JSON 数组格式返回 10 个关键词：
["keyword1", "keyword2", ...]

只返回 JSON 数组，不要其他内容。"""

    try:
        response = client.chat.completions.create(
            model=MINIMAX_MODEL,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7,
        )

        result_text = response.choices[0].message.content.strip()
        # 提取 JSON
        if "```json" in result_text:
            result_text = result_text.split("```json")[1].split("```")[0].strip()
        elif "```" in result_text:
            result_text = result_text.split("```")[1].split("```")[0].strip()

        new_keywords = json.loads(result_text)
        logger.info(f"AI generated {len(new_keywords)} new keywords")
        return new_keywords

    except Exception as e:
        logger.error(f"Keyword generation failed: {e}")
        return current_keywords
