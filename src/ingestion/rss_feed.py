import feedparser

url = "https://news.google.com/rss/search?q=gold+OR+XAUUSD+OR+precious+metals+OR+Federal+Reserve&hl=en-US&gl=US&ceid=US:en"

def fetch_news_feed(url):
    feed = feedparser.parse(url)
    return feed

def extract_articles(feed):
    articles = []

    for article in feed.entries:
        article_data = {
            "title" : article.get("title", ""),
            "published" : article.get("published", ""),
            "summary" : article.get("summary", ""),
            "source": article.source.get("title", "") if hasattr(article, "source") else "",
            "url" : article.get("link", "")
        }

        articles.append(article_data)
    
    return articles

if __name__ == "__main__":
    feed = fetch_news_feed(url)
    articles = extract_articles(feed)
    print("Number of articles fetched:", len(articles))
    