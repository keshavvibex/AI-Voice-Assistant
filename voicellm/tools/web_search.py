import json
import urllib.parse
import urllib.request


from voicellm.config import settings


def search_web(query: str, max_results: int = 5) -> str:
    """Search the web using SerpAPI and return formatted results."""
    if not settings.SERPAPI_API_KEY:
        return "SERPAPI_API_KEY is not set in .env."

    params = urllib.parse.urlencode({
        "q": query,
        "api_key": settings.SERPAPI_API_KEY,
        "engine": "google",
        "num": max_results,
    })
    url = f"https://serpapi.com/search.json?{params}"
    req = urllib.request.Request(url, headers={"User-Agent": "VoiceLLM/0.1"})

    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except Exception as e:
        return f"Search failed: {e}"

    results: list[str] = []

    answer_box = data.get("answer_box")
    if isinstance(answer_box, dict):
        answer = answer_box.get("answer") or answer_box.get("snippet") or answer_box.get("result")
        if answer:
            results.append(f"Answer: {answer}")

    for item in data.get("organic_results", [])[:max_results]:
        title = item.get("title", "")
        snippet = item.get("snippet", "")
        if title or snippet:
            results.append(f"{title}: {snippet}" if title else snippet)

    if not results:
        return f"No results found for: {query}"

    return "\n".join(results[:max_results])
