import pandas as pd
import psycopg2

# CSV読込
df = pd.read_csv("delivery.csv")

print("変換前")
print(df)

# 都道府県変換ルール
prefecture_map = {
    "東京都": "東京",
    "神奈川県": "神奈川",
    "埼玉県": "埼玉"
}

# Transform（変換）
df["prefecture"] = df["prefecture"].replace(prefecture_map)

print("\n変換後")
print(df)

# amountが0以下を除外
df = df[df["amount"] > 0]

# 都道府県が空を除外
df = df[df["prefecture"].notna()]

# PostgreSQL接続
conn = psycopg2.connect(
    host="localhost",
    port="5432",
    database="delivery_analytics",
    user="postgres",
    password=""
)

cur = conn.cursor()

# DBへ投入
for _, row in df.iterrows():

    cur.execute(
        """
        INSERT INTO deliveries
        (customer, prefecture, amount, delivery_date)
        VALUES (%s, %s, %s, %s)
        """,
        (
            row["customer"],
            row["prefecture"],
            int(row["amount"]),
            row["delivery_date"]
        )
    )

# 保存確定
conn.commit()

print(f"\n{len(df)}件登録しました")

cur.close()
conn.close()