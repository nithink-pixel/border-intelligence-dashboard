# Border Intelligence Dashboard — Data Processing Pipeline
# Author: Nithin Krishna | MS Business Analytics, UMass Isenberg

import pandas as pd
import numpy as np
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler

df = pd.read_csv('Border_Crossing_Entry_Data.csv')
df['Date_parsed'] = pd.to_datetime(df['Date'], format='%b %Y')
df['Year'] = df['Date_parsed'].dt.year
df['Month'] = df['Date_parsed'].dt.month

# Feature engineering
port_features = df[df['Year'] >= 2019].groupby(['Port Name', 'State', 'Border']).agg(
    total_volume=('Value', 'sum'),
    avg_monthly=('Value', 'mean'),
    std_monthly=('Value', 'std'),
    measure_types=('Measure', 'nunique')
).reset_index()

port_features['volatility'] = port_features['std_monthly'] / (port_features['avg_monthly'] + 1)
port_features = port_features.fillna(0)

# KMeans clustering — 4 risk tiers
scaler = StandardScaler()
X = scaler.fit_transform(port_features[['total_volume','avg_monthly','volatility','measure_types']])
kmeans = KMeans(n_clusters=4, random_state=42, n_init=10)
port_features['cluster'] = kmeans.fit_predict(X)

# Z-score anomaly detection
port_monthly = df[df['Year'] >= 2020].groupby(['Port Name','Year','Month'])['Value'].sum().reset_index()
port_stats = port_monthly.groupby('Port Name')['Value'].agg(['mean','std']).reset_index()
port_monthly = port_monthly.merge(port_stats, on='Port Name')
port_monthly['z_score'] = (port_monthly['Value'] - port_monthly['mean']) / (port_monthly['std'] + 1)
anomalies = port_monthly[port_monthly['z_score'] > 2.0]

print(f"Records processed: {len(df):,}")
print(f"Ports analyzed: {port_features['Port Name'].nunique()}")
print(f"Anomaly events flagged: {len(anomalies)}")
