# Wraps the Tavily API to perform web searches and return ranked results.

import os
from dotenv import load_dotenv
from tavily import TavilyClient
from tenacity import retry, wait_random_exponential, stop_after_attempt

load_dotenv()

_client: TavilyClient | None = None


def _get_client() -> TavilyClient:
    """Return a lazily-initialised TavilyClient, raising clearly if the key is missing."""
    global _client
    if _client is None:
        api_key = os.getenv("TAVILY_API_KEY")
        if not api_key:
            raise EnvironmentError("TAVILY_API_KEY is not set in the environment.")
        _client = TavilyClient(api_key=api_key)
    return _client


@retry(wait=wait_random_exponential(min=1, max=30), stop=stop_after_attempt(3))
def _search_with_retry(query: str, max_results: int) -> list[dict]:
    """Inner call that tenacity will retry on transient failures."""
    client = _get_client()
    response = client.search(query=query, max_results=max_results)
    return response.get("results", [])


def search(query: str, max_results: int = 5) -> list[dict]:
    """Search the web via Tavily and return a normalised list of results.

    Args:
        query:       The search query string.
        max_results: Maximum number of results to return (default 5).

    Returns:
        List of dicts with keys: url, title, content, score.
        Returns an empty list on any failure.
    """
    try:
        raw_results = _search_with_retry(query, max_results)
        results = [
            {
                "url":     r.get("url", ""),
                "title":   r.get("title", ""),
                "content": r.get("content", ""),
                "score":   r.get("score", 0.0),
            }
            for r in raw_results
        ]
        print(f"[tavily] search completed — query='{query[:60]}' results={len(results)}")
        return results
    except Exception as e:
        print(f"[tavily] search failed — query='{query[:60]}' error={e}")
        return []


# Query templates for each search type.
_QUERY_TEMPLATES: dict[str, str] = {
    "news":    "{name} {company} TechCrunch OR funding OR announcement",
    "twitter": "{name} site:twitter.com OR site:x.com recent thoughts",
    "blog":    "{name} blog OR interview OR talk OR podcast 2024 2025",
}


def search_person(name: str, company: str, search_type: str) -> list[dict]:
    """Convenience wrapper that builds a person-focused query and calls search().

    Args:
        name:        Full name of the person to research.
        company:     Their affiliated institution or company.
        search_type: One of "news", "twitter", or "blog".

    Returns:
        List of dicts with keys: url, title, content, score.
        Returns an empty list on any failure or unknown search_type.
    """
    template = _QUERY_TEMPLATES.get(search_type)
    if template is None:
        print(
            f"[tavily] unknown search_type='{search_type}' "
            f"— expected one of {list(_QUERY_TEMPLATES)}"
        )
        return []

    query = template.format(name=name, company=company)
    print(f"[tavily] search_person — name='{name}' type='{search_type}'")
    return search(query)
