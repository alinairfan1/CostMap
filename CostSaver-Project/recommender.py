import pandas as pd
from sklearn.preprocessing import StandardScaler
from sklearn.neighbors import NearestNeighbors
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import os
import plotly.express as px

def recommend_cities(budget, rent_preference, priorities=[], country=None):
    df = pd.read_csv('data/global_cost_living_clustered.csv')

    if country:
        df = df[df['country'].str.lower() == country.lower()]
        if df.empty:
            return []

    df['estimated_monthly_cost'] = df['x1'] * 30 + df['x49'] + df['x36'] + df['x29'] * 30 + df['x38']
    df = df[df['estimated_monthly_cost'] <= budget * 1.2]

    if df.empty:
        return []

    features = ['x49', 'x54', 'x38', 'x29']
    scaler = StandardScaler()
    X = scaler.fit_transform(df[features])

    priority_weights = {
        'rent':      [2, 0, 0, 0],
        'salary':    [0, 2, 0, 0],
        'internet':  [0, 0, 2, 0],
        'transport': [0, 0, 0, 2],
        'food':      [1, 0, 0, 1],
    }

    combined_weights = [1, 1, 1, 1]
    if priorities:
        combined_weights = [0, 0, 0, 0]
        for prio in priorities:
            weights = priority_weights.get(prio, [1, 1, 1, 1])
            combined_weights = [cw + w for cw, w in zip(combined_weights, weights)]

    for i, w in enumerate(combined_weights):
        X[:, i] *= w

    ideal_vector = pd.DataFrame([{
        'x49': budget * 0.3,
        'x54': budget * 1.2,
        'x38': 25,
        'x29': 15
    }])
    user_scaled = scaler.transform(ideal_vector)

    for i, w in enumerate(combined_weights):
        user_scaled[:, i] *= w

    n_neighbors = min(30, len(df))
    knn = NearestNeighbors(n_neighbors=n_neighbors)
    knn.fit(X)
    distances, indices = knn.kneighbors(user_scaled)

    recommendations = []
    for idx in indices[0]:
        row = df.iloc[idx]
        rent = row['x48'] if rent_preference == 'city_centre' else row['x49']
        salary = row['x54']
        monthly_cost = round(row['estimated_monthly_cost'], 2)
        internet_cost = row['x38']
        transport_cost = row['x29']

        score = 100
        budget_gap = budget - monthly_cost

        if budget_gap > 0:
            score += (budget_gap / budget) * 30
        else:
            score -= abs(budget_gap / budget) * 50

        score += (salary / 1000) * 15
        score -= (internet_cost / 30) * 10
        score -= (transport_cost / 50) * 10
        score = max(0, min(100, int(score)))

        tags = []
        if salary - monthly_cost > 300:
            tags.append("#BudgetFriendly")
        if internet_cost < 30:
            tags.append("#GoodInternet")
        if transport_cost < 40:
            tags.append("#CheapTransport")
        if salary > 1200 and internet_cost < 25:
            tags.append("#RemoteFriendly")

        recommendations.append({
            'city': row['city'],
            'country': row['country'],
            'monthly_cost': monthly_cost,
            'rent': rent,
            'salary': salary,
            'internet_cost': internet_cost,
            'transport_cost': transport_cost,
            'cluster': ['High-Cost', 'Mid-Range', 'Budget-Friendly'][int(row['cost_cluster'])],
            'score': round(score / 10, 1),
            'tags': tags
        })

    recommendations = sorted(recommendations, key=lambda x: x['score'], reverse=True)[:6]

    save_cost_breakdown_bar_chart(recommendations)
    return recommendations


def save_cost_breakdown_bar_chart(recommendations):
    cities = [r['city'] for r in recommendations]
    rents = [r['rent'] for r in recommendations]
    salaries = [r['salary'] for r in recommendations]
    costs = [r['monthly_cost'] for r in recommendations]

    x = range(len(cities))
    plt.figure(figsize=(10, 6))
    plt.bar(x, rents, label='Rent')
    plt.bar(x, salaries, bottom=rents, label='Salary')
    plt.bar(x, costs, bottom=[r + s for r, s in zip(rents, salaries)], label='Monthly Cost')

    plt.xticks(x, cities)
    plt.ylabel('USD')
    plt.title('Cost Breakdown of Recommended Cities')
    plt.legend()
    os.makedirs('static/charts', exist_ok=True)
    plt.savefig('static/charts/bar_chart.png')
    plt.close()


def generate_cluster_map():
    df = pd.read_csv('data/global_cost_living_clustered.csv')

    cluster_names = {
        0: 'High-Cost City',
        1: 'Mid-Range City',
        2: 'Budget-Friendly City'
    }
    df['Cost Tier'] = df['cost_cluster'].map(cluster_names)

    color_map = {
        'High-Cost City': '#ef4444',
        'Mid-Range City': '#f59e0b',
        'Budget-Friendly City': '#10b981'
    }

    fig = px.scatter_geo(
        df,
        locations="country",
        locationmode="country names",
        color="Cost Tier",
        hover_name="city",
        hover_data=["Cost Tier"],
        title="🌍 World Map of City Cost Tiers",
        template="plotly_dark",
        projection="natural earth",
        color_discrete_map=color_map,
    )

    fig.write_html("static/map.html")# META_HISTORY: fix: resolve edge case in budget filtering
