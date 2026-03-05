import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
import matplotlib.dates as mdates

st.title("대시보드")

CSV_URL = "https://docs.google.com/spreadsheets/d/e/2PACX-1vSjZOUGrBlxbN8Kz2tpVo-czaJUaiuWva_haHi-lACkTTeJI3xkiaHminAObBeciR262qYG8R8ZGVtv/pub?gid=0&single=true&output=csv"

@st.cache_data
def load_data():
    df = pd.read_csv(CSV_URL)
    df["날짜"] = pd.to_datetime(df["날짜"])
    return df

df = load_data()
df["날짜"] = pd.to_datetime(df["날짜"], errors="coerce")
df["count"] = (
    df["count"]
    .astype(str)
    .str.replace(",", "", regex=False)
    .astype(int)
)
# --------------------
# 날짜 필터
# --------------------
st.sidebar.header("날짜 필터")

start_date = st.sidebar.date_input("시작 날짜", df["날짜"].min())
end_date = st.sidebar.date_input("종료 날짜", df["날짜"].max())

filtered_df = df[
    (df["날짜"] >= pd.to_datetime(start_date)) &
    (df["날짜"] <= pd.to_datetime(end_date))
]

plt.rcParams["font.family"] = "Malgun Gothic"   # 윈도우
plt.rcParams["axes.unicode_minus"] = False
# --------------------
# 제조사 x 플랫폼 개수 표
# --------------------
st.subheader("제조사별 플랫폼 개수")

table_df = filtered_df[filtered_df["제조사"] != "total"]

pivot = pd.pivot_table(
    table_df,          # 🔴 total 제외된 데이터
    index="제조사",
    columns="플랫폼",
    values="count",
    aggfunc="sum",
    fill_value=0
)

st.dataframe(pivot)

# --------------------
# 제조사=total, 플랫폼별 날짜 추이
# --------------------
st.subheader("플랫폼별 날짜 추이 (Total 기준)")

fig, ax = plt.subplots()

graph_df = filtered_df.copy()

# 🔴 날짜를 무조건 datetime으로 확정
graph_df["날짜"] = pd.to_datetime(graph_df["날짜"], errors="coerce")

# 🔴 count 콤마 제거
graph_df["count"] = (
    graph_df["count"]
    .astype(str)
    .str.replace(",", "", regex=False)
    .astype(int)
)

# 🔴 제조사 total만
graph_df = graph_df[graph_df["제조사"] == "total"]

# 🔴 정렬
graph_df = graph_df.sort_values("날짜")

for platform in graph_df["플랫폼"].unique():
    temp = graph_df[graph_df["플랫폼"] == platform]

    ax.plot(
        temp["날짜"].to_numpy(),   # 🔴 numpy로 전달
        temp["count"].to_numpy(),
        marker="o",
        label=platform
    )

# 🔴 날짜 축 포맷 지정 (핵심)
ax.xaxis.set_major_locator(mdates.AutoDateLocator())
ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y-%m-%d"))

ax.set_xlabel("날짜")
ax.set_ylabel("count")
ax.legend(title="플랫폼")
ax.grid(True)

fig.autofmt_xdate()  # 🔴 날짜 기울이기

st.pyplot(fig)
