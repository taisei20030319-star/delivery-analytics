import psycopg2

# PostgreSQL接続
conn = psycopg2.connect(
    host="localhost",
    port="5432",
    database="delivery_analytics",
    user="postgres",
    password=""
)

cur = conn.cursor()

# 都道府県別売上集計
cur.execute("""
SELECT
    prefecture,
    SUM(amount)
FROM deliveries
GROUP BY prefecture
ORDER BY SUM(amount) DESC
""")

# 結果取得
rows = cur.fetchall()

print("===== 都道府県別売上ランキング =====")

for row in rows:
    prefecture = row[0]
    sales = row[1]

    print(f"{prefecture}: {sales:,}円")

# 終了処理
cur.close()
conn.close()