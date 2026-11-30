import streamlit as st
import pandas as pd
import psycopg2

DB_CONFIG = {
    "host": "localhost",
    "port": "5432",
    "database": "delivery_analytics",
    "user": "postgres",
    "password": "",
}


# ----------------------------
# 画面タイトル
# ----------------------------
st.title("配送データ分析ダッシュボード")

# ----------------------------
# CSVアップロード
# ----------------------------
st.header("CSVアップロード")

uploaded_file = st.file_uploader(
    "配送CSVをアップロードしてください",
    type=["csv"]
)

if uploaded_file is not None:

    df_upload = pd.read_csv(uploaded_file)

    st.success("CSV読込成功！")

    st.subheader("アップロード内容")
    st.dataframe(df_upload)

    # ----------------------------
    # Transform
    # ----------------------------
    prefecture_map = {
        "東京都": "東京",
        "埼玉県": "埼玉",
        "神奈川県": "神奈川"
    }

    df_upload["prefecture"] = (
        df_upload["prefecture"]
        .replace(prefecture_map)
    )

    # amountが0以下を除外
    df_upload = df_upload[df_upload["amount"] > 0]

    # 都道府県空欄を除外
    df_upload = df_upload[df_upload["prefecture"].notna()]

    st.subheader("変換後")
    st.dataframe(df_upload)

    # ----------------------------
    # DB登録
    # ----------------------------
    if st.button("DBへ登録"):

        conn = psycopg2.connect(**DB_CONFIG)
        cur = conn.cursor()

        for _, row in df_upload.iterrows():
            cur.execute(
                """
                INSERT INTO deliveries
                (
                    customer,
                    prefecture,
                    amount,
                    delivery_date
                )
                VALUES (%s, %s, %s, %s)
                """,
                (
                    row["customer"],
                    row["prefecture"],
                    int(row["amount"]),
                    row["delivery_date"]
                )
            )

        conn.commit()
        cur.close()
        conn.close()

        st.success(f"{len(df_upload)}件登録しました")

# ----------------------------
# 都道府県別売上取得
# ----------------------------
query = """
SELECT
    prefecture,
    SUM(amount) AS sales
FROM deliveries
GROUP BY prefecture
ORDER BY sales DESC
"""

conn = psycopg2.connect(**DB_CONFIG)
cur = conn.cursor()
cur.execute(query)
df = pd.DataFrame(
    cur.fetchall(),
    columns=[c[0] for c in cur.description]
)
cur.close()
conn.close()

# ----------------------------
# グラフ表示
# ----------------------------
st.header("都道府県別売上")

st.bar_chart(
    data=df,
    x="prefecture",
    y="sales"
)

# ----------------------------
# テーブル表示
# ----------------------------
st.header("売上一覧")

st.dataframe(df)
