
def remove_duplicates(articles):
    unique_articles = []
    seen_urls = set()
    seen_titles = set()

    for article in articles:

        url = article.get("url", "").strip()
        title = " ".join(
            article.get("title", "").casefold().split()
        )

        # Normalize URL slightly
        normalized_url = url.rstrip("/")

        if not title and not normalized_url:
            continue

        # Skip if URL OR title has already appeared
        if normalized_url and normalized_url in seen_urls:
            continue

        if title and title in seen_titles:
            continue

        if normalized_url:
            seen_urls.add(normalized_url)

        if title:
            seen_titles.add(title)

        unique_articles.append(article)

    return unique_articles


if __name__ == "__main__":

    articles = [
        {"title": "Gold prices rise", "url": "news1.com"},
        {"title": "Silver prices fall", "url": "news2.com"},
        {"title": "Gold prices rise", "url": "news3.com"},
        {"title": "Gold prices rise", "url": "news1.com"}
    ]

    unique_articles = remove_duplicates(articles)

    print("Original article count:", len(articles))
    print("Unique article count:", len(unique_articles))

    for article in unique_articles:
        print(article)
