import os
import json
import httpx

ALGOLIA_BASE = "https://hn.algolia.com/api/v1"
FIREBASE_BASE = "https://hacker-news.firebaseio.com/v0"


def api_get(url, params=None, timeout=15):
    with httpx.Client(timeout=timeout) as c:
        r = c.get(url, params=params)
        r.raise_for_status()
        return r.json()


def format_story(hit):
    return {
        "title": hit.get("title", ""),
        "author": hit.get("author", ""),
        "points": hit.get("points", 0),
        "num_comments": hit.get("num_comments", 0),
        "url": hit.get("url", "") or f"https://news.ycombinator.com/item?id={hit.get('objectID', '')}",
        "story_id": hit.get("objectID", ""),
        "created_at": hit.get("created_at", ""),
    }


def format_comment(item):
    text = item.get("text", "") or ""
    if len(text) > 500:
        text = text[:500] + "..."
    return {
        "author": item.get("by", ""),
        "text": text,
        "comment_id": item.get("id", 0),
        "created_at": item.get("time", 0),
    }


# --- Actions ---


def do_get_top(limit):
    data = api_get(f"{ALGOLIA_BASE}/search", params={"tags": "front_page", "hitsPerPage": limit})
    stories = [format_story(h) for h in data.get("hits", [])]
    return {"sort": "top", "stories": stories, "count": len(stories)}


def do_get_new(limit):
    data = api_get(f"{ALGOLIA_BASE}/search_by_date", params={"tags": "story", "hitsPerPage": limit})
    stories = [format_story(h) for h in data.get("hits", [])]
    return {"sort": "new", "stories": stories, "count": len(stories)}


def do_get_best(limit):
    data = api_get(f"{ALGOLIA_BASE}/search", params={"tags": "story", "hitsPerPage": limit})
    stories = [format_story(h) for h in data.get("hits", [])]
    return {"sort": "best", "stories": stories, "count": len(stories)}


def do_search(query, sort_by, limit):
    if not query:
        return {"error": "query is required for search"}
    endpoint = "search_by_date" if sort_by == "date" else "search"
    data = api_get(f"{ALGOLIA_BASE}/{endpoint}", params={"query": query, "tags": "story", "hitsPerPage": limit})
    stories = [format_story(h) for h in data.get("hits", [])]
    return {"query": query, "sort_by": sort_by, "stories": stories, "count": len(stories)}


def do_get_comments(story_id, limit):
    if not story_id:
        return {"error": "story_id is required for get_comments"}
    story = api_get(f"{FIREBASE_BASE}/item/{story_id}.json")
    if not story:
        return {"error": f"Story {story_id} not found"}
    kids = story.get("kids", [])[:limit]
    comments = []
    for kid_id in kids:
        try:
            item = api_get(f"{FIREBASE_BASE}/item/{kid_id}.json")
            if item and item.get("type") == "comment" and not item.get("deleted"):
                comments.append(format_comment(item))
        except Exception:
            continue
    story_info = {
        "title": story.get("title", ""),
        "author": story.get("by", ""),
        "points": story.get("score", 0),
        "num_comments": story.get("descendants", 0),
        "url": story.get("url", "") or f"https://news.ycombinator.com/item?id={story_id}",
    }
    return {"story": story_info, "comments": comments, "count": len(comments)}


# --- Main ---

try:
    inp = json.loads(os.environ.get("INPUT_JSON", "{}"))
    action = inp.get("action", "")
    limit = max(1, min(100, int(inp.get("limit", 10) or 10)))

    if action == "get_top":
        result = do_get_top(limit)
    elif action == "get_new":
        result = do_get_new(limit)
    elif action == "get_best":
        result = do_get_best(limit)
    elif action == "search":
        query = inp.get("query", "").strip()
        sort_by = inp.get("sort_by", "popularity") or "popularity"
        if sort_by not in ("popularity", "date"):
            sort_by = "popularity"
        result = do_search(query, sort_by, limit)
    elif action == "get_comments":
        story_id = int(inp.get("story_id", 0) or 0)
        result = do_get_comments(story_id, limit)
    else:
        result = {"error": f"Unknown action: {action}. Available: get_top, get_new, get_best, search, get_comments"}

    print(json.dumps(result))

except httpx.HTTPStatusError as e:
    status = e.response.status_code
    detail = ""
    try:
        detail = e.response.json().get("message", "") or str(e.response.json())
    except Exception:
        detail = e.response.text[:200]
    print(json.dumps({"error": f"Hacker News API error {status}: {detail}" if detail else f"Hacker News API error {status}"}))
except Exception as e:
    print(json.dumps({"error": str(e)}))
