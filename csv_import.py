import pandas as pd
import psycopg2

from db_config import get_db_config

# CSV読込
df = pd.read_csv("delivery.csv")

print("変換前")
print(df)

# 都道府県変換ルール
prefecture_map = {
    "北海道": "北海道",
    "青森県": "青森",
    "岩手県": "岩手",
    "宮城県": "宮城",
    "秋田県": "秋田",
    "山形県": "山形",
    "福島県": "福島",
    "茨城県": "茨城",
    "栃木県": "栃木",
    "群馬県": "群馬",
    "埼玉県": "埼玉",
    "千葉県": "千葉",
    "東京都": "東京",
    "神奈川県": "神奈川",
    "新潟県": "新潟",
    "富山県": "富山",
    "石川県": "石川",
    "福井県": "福井",
    "山梨県": "山梨",
    "長野県": "長野",
    "岐阜県": "岐阜",
    "静岡県": "静岡",
    "愛知県": "愛知",
    "三重県": "三重",
    "滋賀県": "滋賀",
    "京都府": "京都",
    "大阪府": "大阪",
    "兵庫県": "兵庫",
    "奈良県": "奈良",
    "和歌山県": "和歌山",
    "鳥取県": "鳥取",
    "島根県": "島根",
    "岡山県": "岡山",
    "広島県": "広島",
    "山口県": "山口",
    "徳島県": "徳島",
    "香川県": "香川",
    "愛媛県": "愛媛",
    "高知県": "高知",
    "福岡県": "福岡",
    "佐賀県": "佐賀",
    "長崎県": "長崎",
    "熊本県": "熊本",
    "大分県": "大分",
    "宮崎県": "宮崎",
    "鹿児島県": "鹿児島",
    "沖縄県": "沖縄",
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
conn = psycopg2.connect(**get_db_config())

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