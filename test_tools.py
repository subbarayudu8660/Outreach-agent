# Manual smoke tests for tools/ — run with: python test_tools.py

from tools.tavily_search import search, search_person


def print_results(results: list[dict]) -> None:
    if not results:
        print("  (no results)")
        return
    for i, r in enumerate(results, 1):
        snippet = r.get("content", "")[:100].replace("\n", " ")
        print(f"  {i}. {r.get('url', '')}")
        print(f"     {snippet}")


def run_test(label: str, results: list[dict]) -> None:
    status = "PASS" if results else "FAIL"
    print(f"\n[{status}] {label}  ({len(results)} results)")
    print_results(results)


if __name__ == "__main__":
    print("=" * 60)
    print("tavily_search smoke tests")
    print("=" * 60)

    run_test(
        'search("Andrej Karpathy AI research")',
        search("Andrej Karpathy AI research"),
    )

    run_test(
        'search_person(name="Andrej Karpathy", company="OpenAI", search_type="twitter")',
        search_person(name="Andrej Karpathy", company="OpenAI", search_type="twitter"),
    )

    run_test(
        'search_person(name="Andrej Karpathy", company="OpenAI", search_type="blog")',
        search_person(name="Andrej Karpathy", company="OpenAI", search_type="blog"),
    )

    print("\n" + "=" * 60)
