import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

st.set_page_config(
    page_title="E-Commerce Delivery Dashboard",
    page_icon="📊",
    layout="wide"
)

st.title("📊 E-Commerce Delivery Analysis Dashboard")
st.markdown("Analisis keterlambatan pengiriman dan dampaknya terhadap kepuasan pelanggan")
st.markdown("---")

@st.cache_data
def load_data():
    data_path = Path(__file__).parent / "main_data.csv"
    return pd.read_csv(data_path, parse_dates=["order_purchase_timestamp"])

try:
    df = load_data()
except FileNotFoundError:
    st.error(f"main_data.csv belum ditemukan. Cek path: {Path(__file__).parent / 'main_data.csv'}")
    st.stop()

st.sidebar.header("Filters")
all_states = sorted(df["customer_state"].dropna().unique())
selected_states = st.sidebar.multiselect(
    "Pilih state pelanggan",
    options=all_states,
    default=all_states[:5]
)

filtered = df[df["customer_state"].isin(selected_states)] if selected_states else df

col1, col2, col3 = st.columns(3)
with col1:
    st.metric("Total Order Delivered", f"{len(filtered):,}")

with col2:
    late_rate = (filtered["delivery_delay_days"] > 0).mean()
    st.metric("Late Delivery Rate", f"{late_rate:.2%}")

with col3:
    avg_review = filtered["review_score"].mean()
    st.metric("Avg Review Score", f"{avg_review:.2f}/5.0")

st.markdown("---")

tab1, tab2, tab3 = st.tabs(["Monthly Trends", "Review Analysis", "Geographic View"])

with tab1:
    st.subheader("Monthly Late Delivery Rate (2017-2018)")
    
    monthly = filtered.copy()
    monthly['month'] = monthly['order_purchase_timestamp'].dt.to_period('M').astype(str)
    monthly_late = (
        monthly.groupby('month')
        .agg(
            late_rate=('delivery_delay_days', lambda x: (x > 0).mean() * 100)
        )
        .reset_index()
    )
    
    fig = px.line(
        monthly_late,
        x='month',
        y='late_rate',
        markers=True,
        title='Late Delivery Rate by Month',
        labels={'late_rate': 'Late Rate (%)', 'month': 'Month'}
    )
    fig.update_traces(line=dict(color='#0f766e', width=3), marker=dict(size=8))
    st.plotly_chart(fig, use_container_width=True, key="monthly_trend_chart")

with tab2:
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Avg Review by Delivery Status")
        review_by_status = (
            filtered.groupby('delivery_status')
            .agg(avg_review=('review_score', 'mean'), count=('order_id', 'size'))
            .reset_index()
            .sort_values('avg_review', ascending=False)
        )
        
        fig1 = px.bar(
            review_by_status,
            x='delivery_status',
            y='avg_review',
            color='delivery_status',
            color_discrete_map={'On Time / Early': '#16a34a', 'Late': '#dc2626'},
            title=None,
            labels={'avg_review': 'Avg Score', 'delivery_status': 'Status'},
            text='avg_review'
        )
        fig1.update_traces(textposition='outside', texttemplate='%{text:.2f}')
        st.plotly_chart(fig1, use_container_width=True, key="avg_review_bar_chart")
    
    with col2:
        st.subheader("Review Score Distribution (%)")
        
        # Ekstraksi distribusi menjadi persentase agar perbandingannya setara
        dist_df = pd.crosstab(filtered['review_score'], filtered['delivery_status'], normalize='columns') * 100
        dist_df = dist_df.reset_index().melt(id_vars='review_score', var_name='delivery_status', value_name='percentage')
        
        fig2 = px.bar(
            dist_df,
            x='review_score',
            y='percentage',
            color='delivery_status',
            barmode='group',
            color_discrete_map={'On Time / Early': '#16a34a', 'Late': '#dc2626'},
            title=None,
            labels={'review_score': 'Review Score', 'percentage': 'Percentage (%)', 'delivery_status': 'Status'}
        )
        fig2.update_traces(texttemplate='%{y:.1f}%', textposition='outside')
        fig2.update_yaxes(range=[0, 100])
        st.plotly_chart(fig2, use_container_width=True, key="review_dist_bar_chart")

with tab3:
    st.subheader("Late Delivery Rate by State (Top 15)")
    state_analysis = (
        filtered.groupby('customer_state')
        .agg(
            order_count=('order_id', 'size'),
            late_rate=('delivery_delay_days', lambda x: (x > 0).mean() * 100),
            avg_review=('review_score', 'mean')
        )
        .query('order_count >= 50')
        .sort_values('late_rate', ascending=False)
        .head(15)
        .reset_index()
    )
    
    fig3 = px.bar(
        state_analysis,
        x='late_rate',
        y='customer_state',
        orientation='h',
        color='late_rate',
        color_continuous_scale='Reds',
        title=None,
        labels={'late_rate': 'Late Rate (%)', 'customer_state': 'State'},
        text='late_rate'
    )
    fig3.update_traces(textposition='outside', texttemplate='%{text:.1f}%')
    st.plotly_chart(fig3, use_container_width=True, key="state_late_rate_chart")

st.markdown("---")
st.markdown("""
### 📌 Key Insights
- **Late Delivery Impact**: Order yang terlambat tidak hanya menurunkan skor rata-rata menjadi 2.27, tetapi menghancurkan profil pelanggan di mana lebih dari 50% pembeli langsung memberikan bintang 1.
- **Monthly Pattern**: Lonjakan keterlambatan paling kritis terlihat di awal 2018, mencapai puncaknya di sekitar Maret 2018.
- **Geographic Disparity**: Distribusi di beberapa state (terutama wilayah yang memiliki order count di atas rata-rata) mencatatkan tingkat keterlambatan yang signifikan.
""")