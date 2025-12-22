import streamlit as st
import psycopg2
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import time

DB_CONFIG = {
    'dbname': 'airline_sentiment',
    'user': 'postgres',
    'password': 'admin',
    'host': 'localhost',
    'port': 5432
}

def get_connection():
    return psycopg2.connect(**DB_CONFIG)

def get_data():
    conn = get_connection()
    df = pd.read_sql("SELECT * FROM tweets ORDER BY tweet_created", conn)
    conn.close()
    return df

st.set_page_config(page_title="Twitter US Airline Sentiment Dataset", layout="wide")
st.markdown("<h1 style='text-align: center; color: #1E88E5;'>TWITTER US AIRLINE SENTIMENT DATASET</h1>", unsafe_allow_html=True)

df = get_data()

if df.empty:
    st.warning("No data available. Run consumer.py to populate the database.")
    st.stop()

col1, col2 = st.columns(2)
with col1:
    st.markdown(f"""
        <div style='background-color: #1E88E5; padding: 20px; border-radius: 10px; text-align: center;'>
            <h3 style='color: white; margin: 0;'>COUNT OF TWEET</h3>
            <h1 style='color: white; margin: 10px 0;'>{len(df)}</h1>
        </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown(f"""
        <div style='background-color: #1E88E5; padding: 20px; border-radius: 10px; text-align: center;'>
            <h3 style='color: white; margin: 0;'>COUNT OF AIRLINE</h3>
            <h1 style='color: white; margin: 10px 0;'>{df['airline'].nunique()}</h1>
        </div>
    """, unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

col1, col2 = st.columns([1, 2])

with col1:
    st.markdown("<h3 style='text-align: center; color: #1E88E5;'>NEGATIVE REASON COUNT</h3>", unsafe_allow_html=True)
    neg_reasons = df[df['predicted_sentiment'] == 'negative']['negativereason'].value_counts().head(10)
    fig = px.bar(neg_reasons, orientation='h', color_discrete_sequence=['#64B5F6'])
    fig.update_layout(showlegend=False, xaxis_title="", yaxis_title="", height=300)
    st.plotly_chart(fig, use_container_width=True)

with col2:
    st.markdown("<h3 style='text-align: center; color: #1E88E5;'>AIRLINE VS SENTIMENT</h3>", unsafe_allow_html=True)
    airline_sentiment = df.groupby(['airline', 'predicted_sentiment']).size().reset_index(name='count')
    fig = px.bar(airline_sentiment, x='count', y='airline', color='predicted_sentiment',
                 orientation='h', color_discrete_map={'negative': '#1976D2', 'neutral': '#90CAF9', 'positive': '#E57373'})
    fig.update_layout(xaxis_title="Count of Sentiment", yaxis_title="", height=300)
    st.plotly_chart(fig, use_container_width=True)

col1, col2 = st.columns(2)

with col1:
    st.markdown("<h3 style='text-align: center; color: #1E88E5;'>VOLUME DE TWEETS PAR COMPAGNIE</h3>", unsafe_allow_html=True)
    tweet_volume = df['airline'].value_counts().sort_values(ascending=True)
    fig = px.bar(tweet_volume, orientation='h', color_discrete_sequence=['#64B5F6'])
    fig.update_layout(showlegend=False, xaxis_title="", yaxis_title="", height=300)
    st.plotly_chart(fig, use_container_width=True)

with col2:
    st.markdown("<h3 style='text-align: center; color: #1E88E5;'>TAUX DE SATISFACTION PAR COMPAGNIE</h3>", unsafe_allow_html=True)
    satisfaction = df.groupby('airline').apply(
        lambda x: (x['predicted_sentiment'] == 'positive').sum() / len(x) * 100
    ).sort_values(ascending=True)
    fig = px.bar(satisfaction, orientation='h', color_discrete_sequence=['#4CAF50'])
    fig.update_layout(showlegend=False, xaxis_title="Satisfaction (%)", yaxis_title="", height=300)
    st.plotly_chart(fig, use_container_width=True)

st.markdown("<br>", unsafe_allow_html=True)

col1, col2 = st.columns(2)

with col1:
    st.markdown("<h3 style='text-align: center; color: #1E88E5;'>COUNT OF SENTIMENT</h3>", unsafe_allow_html=True)
    sentiment_counts = df['predicted_sentiment'].value_counts()
    fig = go.Figure(data=[go.Pie(labels=sentiment_counts.index, values=sentiment_counts.values, hole=0.5,
                                  marker_colors=['#1976D2', '#90CAF9', '#E57373'])])
    fig.update_layout(height=300, showlegend=True)
    st.plotly_chart(fig, use_container_width=True)

with col2:
    st.markdown("<h3 style='text-align: center; color: #1E88E5;'>DATE VS SENTIMENT</h3>", unsafe_allow_html=True)
    df['tweet_created'] = pd.to_datetime(df['tweet_created'])
    df['date'] = df['tweet_created'].dt.date
    date_sentiment = df.groupby(['date', 'predicted_sentiment']).size().reset_index(name='count')
    date_sentiment = date_sentiment[date_sentiment['predicted_sentiment'] == 'negative']
    fig = px.area(date_sentiment, x='date', y='count', color_discrete_sequence=['#64B5F6'])
    fig.update_layout(xaxis_title="Year", yaxis_title="", height=300, showlegend=False)
    st.plotly_chart(fig, use_container_width=True)

time.sleep(2)
st.rerun()
