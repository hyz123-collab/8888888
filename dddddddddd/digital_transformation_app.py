import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime
import plotly.express as px
import plotly.graph_objects as go
from io import BytesIO

# 设置页面标题和布局
st.set_page_config(
    page_title="企业数字化转型指数查询系统",
    page_icon="📊",
    layout="wide"
)

# 设置中文字体以解决图表中文显示问题
plt.rcParams['font.sans-serif'] = ['SimHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

# 添加应用标题
st.title("企业数字化转型指数查询系统")
st.markdown("---")

# 生成模拟数据

def generate_sample_data():
    """生成企业数字化转型指数的模拟数据"""
    # 企业列表及对应的股票代码
    companies_with_codes = {
        "阿里巴巴": "BABA",
        "腾讯": "0700.HK",
        "百度": "BIDU",
        "京东": "JD",
        "字节跳动": "PRIVATE",
        "华为": "PRIVATE",
        "小米": "1810.HK",
        "网易": "NTES",
        "新浪": "SINA",
        "搜狐": "SOHU",
        "美团": "3690.HK",
        "滴滴": "DIDI",
        "拼多多": "PDD",
        "快手": "1024.HK",
        "哔哩哔哩": "BILI"
    }
    
    # 行业分类
    industries = ["互联网", "电子科技", "电子商务", "社交媒体", "人工智能"]
    
    # 生成数据
    data = []
    for company, code in companies_with_codes.items():
        industry = np.random.choice(industries)
        base_index = np.random.uniform(60, 95)
        
        # 生成过去12个月的指数数据
        for month in range(12):
            # 添加一些波动
            index_value = base_index + np.random.normal(0, 3)
            # 确保指数在合理范围内
            index_value = max(0, min(100, index_value))
            
            # 生成日期（过去12个月）
            date = datetime.now() - pd.DateOffset(months=month)
            
            data.append({
                "企业名称": company,
                "股票代码": code,
                "行业": industry,
                "日期": date.strftime("%Y-%m"),
                "数字化转型指数": round(index_value, 2),
                "基础设施指数": round(np.random.uniform(50, 95), 2),
                "应用场景指数": round(np.random.uniform(40, 90), 2),
                "创新能力指数": round(np.random.uniform(55, 98), 2),
                "人才储备指数": round(np.random.uniform(60, 92), 2)
            })
    
    return pd.DataFrame(data)

# 加载数据
df = generate_sample_data()

# 侧边栏 - 筛选条件
st.sidebar.header("筛选条件")

# 公司名称选择
company_list = sorted(df["企业名称"].unique())
selected_company = st.sidebar.selectbox(
    "公司名称",
    ["请选择企业"] + company_list
)

# 年份输入
current_year = datetime.now().year
year_list = sorted(list(range(current_year - 3, current_year + 1)))
selected_year = st.sidebar.selectbox(
    "年份",
    ["请选择年份"] + year_list
)

# 股票代码输入
stock_code = st.sidebar.text_input(
    "股票代码",
    placeholder="如：BABA、0700.HK"
)

# 查询按钮
search_button = st.sidebar.button("查询")

# 筛选数据
if search_button:
    filtered_df = df.copy()
    
    # 按公司名称筛选
    if selected_company != "请选择企业":
        filtered_df = filtered_df[filtered_df["企业名称"] == selected_company]
    
    # 按年份筛选
    if selected_year != "请选择年份":
        filtered_df = filtered_df[filtered_df["日期"].str.startswith(str(selected_year))]
    
    # 按股票代码筛选
    if stock_code:
        filtered_df = filtered_df[filtered_df["股票代码"].str.contains(stock_code, case=False)]
else:
    # 默认显示所有数据
    filtered_df = df.copy()

# 主要内容区域
col1, col2 = st.columns([2, 1])

with col1:
    st.subheader("企业数字化转型指数趋势")
    
    # 按日期分组计算平均指数
    trend_data = filtered_df.groupby("日期").agg({
        "数字化转型指数": "mean"
    }).reset_index()
    
    # 创建图表
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.plot(trend_data["日期"], trend_data["数字化转型指数"], marker='o', linewidth=2)
    ax.set_xlabel("日期")
    ax.set_ylabel("数字化转型指数")
    ax.set_title("数字化转型指数趋势")
    plt.xticks(rotation=45)
    plt.grid(True, alpha=0.3)
    
    st.pyplot(fig)

with col2:
    st.subheader("行业平均指数")
    
    # 按行业分组计算平均指数
    industry_avg = filtered_df.groupby("行业").agg({
        "数字化转型指数": "mean"
    }).reset_index().sort_values("数字化转型指数", ascending=False)
    
    # 创建柱状图
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.barh(industry_avg["行业"], industry_avg["数字化转型指数"])
    ax.set_xlabel("数字化转型指数")
    ax.set_title("各行业平均数字化转型指数")
    plt.grid(True, alpha=0.3)
    
    st.pyplot(fig)

# 详细指数展示
st.subheader("企业详细指数")

# 企业列表（用于详细查看）
detail_company_list = sorted(filtered_df["企业名称"].unique())

if detail_company_list:
    # 选择企业查看详细指数
    company_details = st.selectbox("选择企业查看详细指数", detail_company_list)
    
    # 获取所选企业的数据
    company_data = filtered_df[filtered_df["企业名称"] == company_details].sort_values("日期")
    
    if not company_data.empty:
        # 企业基本信息卡片
        st.markdown("### 企业基本信息")
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("企业名称", company_details)
        with col2:
            st.metric("股票代码", company_data["股票代码"].iloc[0])
        with col3:
            st.metric("所属行业", company_data["行业"].iloc[0])
        with col4:
            st.metric("最新指数", company_data.sort_values("日期", ascending=False)["数字化转型指数"].iloc[0])
        
        st.markdown("---")
        
        # 各维度指数趋势图（使用Plotly增强交互性）
        st.markdown("### 各维度指数趋势")
        fig = go.Figure()
        
        metrics = ["数字化转型指数", "基础设施指数", "应用场景指数", "创新能力指数", "人才储备指数"]
        colors = ["#1f77b4", "#2ca02c", "#ff7f0e", "#9467bd", "#e377c2"]
        
        for metric, color in zip(metrics, colors):
            fig.add_trace(go.Scatter(
                x=company_data["日期"],
                y=company_data[metric],
                mode='lines+markers',
                name=metric,
                line=dict(color=color, width=2),
                marker=dict(size=6)
            ))
        
        fig.update_layout(
            title=f"{company_details} 各维度数字化转型指数趋势",
            xaxis_title="日期",
            yaxis_title="指数值",
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
            hovermode="x unified",
            template="plotly_white",
            height=500
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
        # 指数构成雷达图
        st.markdown("### 最新指数构成雷达图")
        latest_data = company_data.sort_values("日期", ascending=False).iloc[0]
        
        radar_metrics = ["基础设施指数", "应用场景指数", "创新能力指数", "人才储备指数"]
        radar_values = [latest_data[metric] for metric in radar_metrics]
        
        fig = go.Figure(data=go.Scatterpolar(
            r=radar_values,
            theta=radar_metrics,
            fill='toself',
            name='指数构成'
        ))
        
        fig.update_layout(
            polar=dict(
                radialaxis=dict(
                    visible=True,
                    range=[0, 100]
                )),
            showlegend=True,
            title=f"{company_details} 最新指数构成",
            template="plotly_white",
            height=400
        )
        
        st.plotly_chart(fig, use_container_width=True)

# 数据表格
st.subheader("数据表格")

# 数据导出功能
def to_excel(df):
    output = BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df.to_excel(writer, index=False, sheet_name='数字化转型指数')
    processed_data = output.getvalue()
    return processed_data

excel_data = to_excel(filtered_df)

col_export1, col_export2 = st.columns(2)
with col_export1:
    st.download_button(
        label="📥 导出为Excel",
        data=excel_data,
        file_name='数字化转型指数数据.xlsx',
        mime='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
with col_export2:
    st.download_button(
        label="📥 导出为CSV",
        data=filtered_df.to_csv(index=False).encode('utf-8-sig'),
        file_name='数字化转型指数数据.csv',
        mime='text/csv'
    )

# 优化的数据表格显示
st.dataframe(
    filtered_df,
    use_container_width=True,
    height=400,
    column_config={
        "日期": st.column_config.DateColumn(
            "日期",
            format="YYYY-MM"
        ),
        "数字化转型指数": st.column_config.NumberColumn(
            "数字化转型指数",
            format="%.2f"
        ),
        "基础设施指数": st.column_config.NumberColumn(
            "基础设施指数",
            format="%.2f"
        ),
        "应用场景指数": st.column_config.NumberColumn(
            "应用场景指数",
            format="%.2f"
        ),
        "创新能力指数": st.column_config.NumberColumn(
            "创新能力指数",
            format="%.2f"
        ),
        "人才储备指数": st.column_config.NumberColumn(
            "人才储备指数",
            format="%.2f"
        )
    }
)

# 统计信息和排名
st.subheader("统计概览")

# 基本统计指标
col1, col2, col3, col4 = st.columns(4)

# 计算统计指标
total_companies = len(filtered_df["企业名称"].unique())
total_industries = len(filtered_df["行业"].unique())
avg_index = round(filtered_df["数字化转型指数"].mean(), 2)
max_index = round(filtered_df["数字化转型指数"].max(), 2)
min_index = round(filtered_df["数字化转型指数"].min(), 2)
record_count = len(filtered_df)

with col1:
    st.metric("企业总数", total_companies)
with col2:
    st.metric("行业总数", total_industries)
with col3:
    st.metric("平均指数", avg_index)
with col4:
    st.metric("数据记录数", record_count)

# 指数排名功能
st.markdown("---")
st.markdown("### 企业指数排名")

# 选择排名依据
rank_metric = st.selectbox(
    "排名依据",
    ["数字化转型指数", "基础设施指数", "应用场景指数", "创新能力指数", "人才储备指数"]
)

# 计算最新排名
latest_date = filtered_df["日期"].max()
latest_data = filtered_df[filtered_df["日期"] == latest_date]

# 排名
sorted_companies = latest_data.sort_values(rank_metric, ascending=False)
sorted_companies["排名"] = range(1, len(sorted_companies) + 1)

# 显示排名表格
rank_table = sorted_companies[["排名", "企业名称", "股票代码", "行业", rank_metric]]
st.dataframe(
    rank_table,
    use_container_width=True,
    height=300,
    hide_index=True
)

# 排名可视化（前10名）
if len(sorted_companies) > 0:
    top_10 = sorted_companies.head(10)
    
    st.markdown("### 企业指数排名Top10")
    fig = px.bar(
        top_10,
        x="企业名称",
        y=rank_metric,
        color="行业",
        text=rank_metric,
        title=f"{rank_metric} Top10企业"
    )
    
    fig.update_layout(
        xaxis_title="企业名称",
        yaxis_title=rank_metric,
        template="plotly_white",
        height=400
    )
    
    st.plotly_chart(fig, use_container_width=True)

# 指数解读
st.markdown("---")
st.markdown("## 指数解读")

# 根据最新指数提供解读
if not filtered_df.empty:
    latest_avg = round(filtered_df[filtered_df["日期"] == filtered_df["日期"].max()]["数字化转型指数"].mean(), 2)
    
    st.markdown("### 指数含义")
    st.markdown("企业数字化转型指数是综合评估企业数字化转型水平的重要指标，范围为0-100分：")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown("**85-100分**")
        st.markdown("🌟 领先水平")
        st.markdown("数字化转型全面深入，处于行业领先地位")
    with col2:
        st.markdown("**65-84分**")
        st.markdown("📈 发展水平")
        st.markdown("数字化转型取得显著成效，处于快速发展阶段")
    with col3:
        st.markdown("**0-64分**")
        st.markdown("🔄 起步水平")
        st.markdown("数字化转型处于起步阶段，有较大提升空间")
    
    st.markdown("---")
    
    st.markdown("### 当前整体水平")
    st.markdown(f"根据筛选结果，当前样本企业的平均数字化转型指数为 **{latest_avg}** 分，整体处于 {'领先水平' if latest_avg >=85 else '发展水平' if latest_avg >=65 else '起步水平'}。")
    
# 帮助信息
st.markdown("---")
with st.expander("📖 使用帮助"):
    st.markdown("#### 如何使用本系统：")
    st.markdown("1. 在左侧筛选栏选择或输入查询条件")
    st.markdown("2. 点击'查询'按钮应用筛选条件")
    st.markdown("3. 查看数据表格和各种可视化图表")
    st.markdown("4. 使用'导出'按钮下载数据")
    st.markdown("5. 在'企业详细指数'部分查看特定企业的详细信息")
    st.markdown("6. 在'企业指数排名'部分查看企业排名情况")

# 添加页脚
st.markdown("---")
footer = """
<style>
.footer {
    position: fixed;
    left: 0;
    bottom: 0;
    width: 100%;
    background-color: #f1f1f1;
    color: #333;
    text-align: center;
    padding: 10px;
    font-size: 14px;
}
</style>
<div class="footer">
    <p>© 2024 企业数字化转型指数查询系统 - 使用 Streamlit 构建</p>
</div>
"""
st.markdown(footer, unsafe_allow_html=True)