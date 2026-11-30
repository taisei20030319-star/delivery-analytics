import psycopg2
import matplotlib.pyplot as plt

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

rows = cur.fetchall()

# グラフ用データ作成
prefectures = []
sales = []

for row in rows:
    prefectures.append(row[0])
    sales.append(row[1])

# 棒グラフ
plt.rcParams["font.family"] = "Meiryo"

plt.figure(figsize=(10, 5))
plt.bar(prefectures, sales)

plt.title("Sales by Prefecture")
plt.xlabel("Prefecture")
plt.ylabel("Sales")

plt.show()

cur.close()
conn.close()