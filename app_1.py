import streamlit as st
import pandas as pd
import psycopg2
import plotly.express as px

from db_config import get_db_config

st.set_page_config(
    page_title="Delivery Analytics",
    page_icon="🚚",
    layout="wide"
)

st.markdown(
    """
    <style>
    .stApp {
        background-color: #f8fafc !important;
        background-image:
            radial-gradient(circle at 8% 10%, rgba(6, 182, 212, 0.55), transparent 34%),
            radial-gradient(circle at 92% 6%, rgba(168, 85, 247, 0.45), transparent 32%),
            radial-gradient(circle at 78% 92%, rgba(251, 146, 60, 0.40), transparent 36%),
            radial-gradient(circle at 14% 86%, rgba(16, 185, 129, 0.34), transparent 34%),
            linear-gradient(150deg, #dbeafe 0%, #f8fafc 40%, #fae8ff 74%, #ffedd5 100%) !important;
        background-attachment: fixed !important;
    }
    [data-testid="stHeader"] {
        background: rgba(248, 250, 252, 0.45);
        backdrop-filter: blur(8px);
    }
    </style>
    """,
    unsafe_allow_html=True,
)

DB_CONFIG = get_db_config()


# ----------------------------
# 画面タイトル
# ----------------------------
st.title("🚚 Delivery Analytics Dashboard")
st.caption("配送データを可視化・分析するダッシュボード")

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

#KPIカード追加
total_sales = df["sales"].sum()
prefecture_count = df["prefecture"].nunique()

query_customer = """
SELECT COUNT(DISTINCT customer)
FROM deliveries
"""

conn = psycopg2.connect(**DB_CONFIG)
cur = conn.cursor()
cur.execute(query_customer)

customer_count = cur.fetchone()[0]

cur.close()
conn.close()

col1, col2, col3 = st.columns(3)

with col1:
    st.metric("💰 総売上", f"¥{total_sales:,}")

with col2:
    st.metric("👥 顧客数", customer_count)

with col3:
    st.metric("🗾 都道府県数", prefecture_count)
# ----------------------------
# グラフ表示
# ----------------------------
st.header("都道府県別売上")

fig = px.bar(
    df,
    x="prefecture",
    y="sales",
    color="sales",
    title="都道府県別売上",
    color_continuous_scale=[
        (0.0, "#1d4ed8"),
        (0.55, "#6d28d9"),
        (1.0, "#be185d"),
    ],
)
fig.update_traces(marker_line_color="#0f172a", marker_line_width=0.6)
fig.update_layout(
    paper_bgcolor="rgba(255,255,255,0.94)",
    plot_bgcolor="rgba(255,255,255,0.94)",
    font_color="#0F172A",
)

st.plotly_chart(
    fig,
    use_container_width=True
)
# ----------------------------
# テーブル表示
# ----------------------------
st.header("売上一覧")

st.dataframe(df)
