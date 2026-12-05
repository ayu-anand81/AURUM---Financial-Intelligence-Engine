import sqlite3
import pandas as pd


def calculate_news_risk():
    conn = sqlite3.connect("data/financial_data.db")

    try:
        df = pd.read_sql_query(
            """
            SELECT article_id, category, confidence
            FROM news_classifications
            ORDER BY article_id ASC
            """,
            conn
        )
    finally:
        conn.close()

    if df.empty or 'category' not in df.columns:
        return pd.DataFrame(columns=['category', 'count', 'percentage'])
    
    count_df = df['category'].value_counts().reset_index()
    count_df.columns = ['category', 'count']

    total_articles = count_df['count'].sum()
    count_df['pct'] = ((count_df['count'] / total_articles) * 100).round(3)

    return print(count_df)

    
if __name__ == "__main__":
    calculate_news_risk()
    