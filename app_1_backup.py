import streamlit as st
import psycopg2
import pandas as pd

conn = psycopg2.connect(
    host="localhost",
    port="5432",
    database="delivery_analytics",
    user="postgres",
    password=""
)

query = """
SELECT
    prefecture,
    SUM(amount) AS sales
FROM deliveries
GROUP BY prefecture
ORDER BY sales DESC
"""

df = pd.read_sql(query, conn)

st.title("配送データ分析ダッシュボード")

st.bar_chart(
    data=df,
    x="prefecture",
    y="sales"
)

st.dataframe(df)