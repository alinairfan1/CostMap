# CostMap - Smart City Recommender

<div align="center">

**Discover the world's most affordable cities, personalised to your budget and lifestyle.**

[![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?style=flat-square&logo=python&logoColor=white)](https://python.org)
[![Flask](https://img.shields.io/badge/Flask-3.x-000000?style=flat-square&logo=flask&logoColor=white)](https://flask.palletsprojects.com)
[![TailwindCSS](https://img.shields.io/badge/Tailwind-CDN-06B6D4?style=flat-square&logo=tailwindcss&logoColor=white)](https://tailwindcss.com)
[![scikit-learn](https://img.shields.io/badge/scikit--learn-KNN-F7931E?style=flat-square&logo=scikitlearn&logoColor=white)](https://scikit-learn.org)
[![Plotly](https://img.shields.io/badge/Plotly-Interactive%20Maps-3F4F75?style=flat-square&logo=plotly&logoColor=white)](https://plotly.com)
[![License: MIT](https://img.shields.io/badge/License-MIT-00D4AA?style=flat-square)](LICENSE)

[Features](#-features) · [How It Works](#-how-it-works) · [Tech Stack](#-tech-stack) · [Installation](#-installation) · [Usage](#-usage) · [Dataset](#-dataset)

</div>

---

## Overview

**CostMap** is a data-driven city recommendation engine that helps remote workers, digital nomads, expats, and budget-conscious travellers find cities where their money goes furthest. Enter your monthly budget, choose your lifestyle priorities, and the platform's machine learning backend instantly surfaces the top 6 cities worldwide that best match your profile — complete with cost breakdowns, an interactive global map, and a SmartSaver Score for each match.

---

## ✨ Features

| Feature | Description |
|---|---|
| 🤖 **AI Recommendations** | K-Nearest Neighbours model surfaces the most financially compatible cities |
| 📊 **SmartSaver Score** | Custom scoring system (out of 10) weighing budget headroom, salary, internet, and transport |
| 🗺️ **Interactive World Map** | Plotly-powered globe with city markers grouped by affordability tier |
| 📈 **Cost Breakdown Chart** | Side-by-side bar chart comparing rent, salary, and total monthly cost |
| 🎛️ **Priority Weighting** | Personalise results by selecting Rent, Food, Transport, Internet, or Salary as priorities |
| 🌍 **Country Filter** | Optionally narrow results to a specific country |
| 💡 **Budget Usage Bars** | At-a-glance indicator of how much of your budget each city consumes |
| 📱 **Fully Responsive** | Adaptive grid layout (1 → 2 → 3 → 4 columns) across all screen sizes |
| ⚡ **Instant Results** | Shimmer skeleton loading states keep the UX snappy while the model runs |

---

## 🔭 How It Works

```
User Input  ──►  Flask Backend  ──►  KNN Model  ──►  SmartSaver Score  ──►  UI Results
```

### 1 · User Input
The user provides:
- **Monthly budget** (USD)
- **Rent preference** — City Centre or Outside City
- **Country** *(optional)* — to restrict the search
- **Priorities** — any combination of Rent, Food, Transport, Internet, Salary

### 2 · Backend Filtering
The Flask `/recommend` endpoint:
1. Reads the pre-clustered global cost-of-living dataset
2. Removes cities that exceed **120 % of the stated budget**
3. Applies an optional country filter

### 3 · KNN Recommendation Engine

```python
# Core logic — recommender.py
features = ['x49', 'x54', 'x38', 'x29']   # Rent, Salary, Internet, Transport
X = StandardScaler().fit_transform(df[features])

# Priority weights boost the dimensions the user cares about most
combined_weights = sum(priority_weights[p] for p in selected_priorities)

# An "ideal city" vector is synthesised from the user's budget
ideal_vector = { 'x49': budget * 0.3, 'x54': budget * 1.2, 'x38': 25, 'x29': 15 }

# KNN retrieves the 30 nearest cities; the top 6 by SmartSaver Score are returned
knn = NearestNeighbors(n_neighbors=30).fit(X)
```

### 4 · SmartSaver Score

Each candidate city is scored on a 0–10 scale:

```
Base score : 10
+ Under-budget bonus   (proportional to remaining budget headroom)
+ Salary bonus         (proportional to local average net salary)
− Internet penalty     (high internet cost reduces score)
− Transport penalty    (high transport cost reduces score)
─────────────────────────────────────────────────────────────────
Final score clamped to [0, 10]
```

### 5 · Visualisations

- **Bar chart** — `matplotlib` compares Rent / Salary / Monthly Cost across the top 6 cities, saved to `static/charts/bar_chart.png` and embedded inline.
- **World map** — `plotly.express.scatter_geo` plots every city in the dataset, coloured by cluster tier (High-Cost 🔴 / Mid-Range 🟠 / Budget-Friendly 🟢), saved as `static/map.html` and embedded in an `<iframe>`.

---

## 🛠 Tech Stack

### Backend
| Library | Role |
|---|---|
| **Flask** | Lightweight web framework, routing, HTML rendering |
| **pandas** | Dataset loading and filtering |
| **scikit-learn** | `StandardScaler` + `NearestNeighbors` |
| **matplotlib** | Server-side bar chart generation |
| **Plotly Express** | Interactive HTML map generation |

### Frontend
| Technology | Role |
|---|---|
| **Tailwind CSS** (CDN) | Utility-first styling, responsive grid |
| **Space Grotesk + Inter** | Premium typography via Google Fonts |
| **Lucide Icons** | Professional SVG icon set |
| **Vanilla JS** | Form handling, fetch API, skeleton loading states |
| **CSS custom properties** | Design token system (teal/orange/navy palette) |

---

## 📁 Project Structure

```
CostMap/
├── CostSaver-Project/
│   ├── app.py                                # Flask app — routes + server-rendered card HTML
│   ├── recommender.py                        # KNN model, scoring, chart & map generation
│   ├── clean-clustering.ipynb                # EDA & K-Means clustering notebook
│   ├── data/
│   │   ├── cost-of-living_v2.csv             # Raw global cost-of-living dataset
│   │   └── global_cost_living_clustered.csv  # Pre-labelled clustering output
│   ├── static/
│   │   ├── globe.svg                         # Decorative globe asset
│   │   ├── map.html                          # Generated Plotly world map (auto-created)
│   │   └── charts/
│   │       └── bar_chart.png                 # Generated cost breakdown chart (auto-created)
│   └── templates/
│       └── index.html                        # Single-page frontend (Tailwind + Lucide)
└── dataset.csv                               # Original raw dataset
```

---

## ⚙️ Installation

### Prerequisites
- Python **3.9+**
- pip

### Steps

```bash
# 1. Clone the repository
git clone https://github.com/alinairfan1/CostMap.git
cd CostMap

# 2. (Recommended) Create a virtual environment
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install flask pandas scikit-learn matplotlib plotly

# 4. Run the app
cd CostSaver-Project
python3 app.py
```

The server starts at **http://127.0.0.1:5000**

> **Note:** On first run, `generate_cluster_map()` builds `static/map.html` automatically. Matplotlib also builds its font cache on first boot — this is normal and only happens once.

---

## 🚀 Usage

1. Open **http://127.0.0.1:5000** in your browser.
2. Enter your **monthly budget** in USD (e.g. `1500`).
3. Select a **rent location preference** (City Centre or Outside City).
4. Optionally type a **country** to narrow the search.
5. Toggle any **lifestyle priorities** that matter most to you.
6. Click **Find Best Cities** — results appear within seconds.

### Example

> Budget: **$1,500/mo** · Priorities: **Salary + Internet** · Outside City

Returns cities like **Chiang Mai (Thailand)**, **Da Nang (Vietnam)**, **Porto (Portugal)**, **Medellin (Colombia)**, and **Bali (Indonesia)** — each with:

- Monthly cost, Rent, and Salary breakdown
- Budget usage bar (colour-coded green → orange → red)
- SmartSaver Score out of 10
- WiFi and Transit quality indicators
- Tags: `#BudgetFriendly` `#RemoteFriendly` `#GoodInternet` `#CheapTransport`

---

## 📊 Dataset

| Property | Detail |
|---|---|
| **Name** | Global Cost of Living by City |
| **Source** | [Kaggle — mvieira101/global-cost-of-living](https://www.kaggle.com/datasets/mvieira101/global-cost-of-living) |
| **Size** | 4,500+ cities across 130+ countries |
| **Key columns used** | `x49` Rent (suburb), `x48` Rent (centre), `x54` Net salary, `x38` Internet, `x29` Transport, `x1` Meal cost |
| **Preprocessing** | K-Means clustering applied in `clean-clustering.ipynb` to label each city as High-Cost / Mid-Range / Budget-Friendly |

---

## 🗺️ Affordability Tiers

Cities in the dataset are pre-labelled into three tiers using K-Means clustering:

| Tier | Marker | Description |
|---|---|---|
| 🟢 **Budget-Friendly** | Teal | Low cost-of-living; ideal for remote workers and nomads |
| 🟠 **Mid-Range** | Orange | Moderate costs with a good salary-to-expense ratio |
| 🔴 **High-Cost** | Red | Premium cities with high salaries but high living expenses |

---

## 🔮 Roadmap

- [ ] Live currency conversion via exchange-rate API
- [ ] Visa-friendliness and nomad-visa filter
- [ ] User accounts to save and compare city shortlists
- [ ] Expanded scoring with quality-of-life indices (healthcare, safety, climate)
- [ ] REST API endpoint returning JSON for third-party integrations
- [ ] Dark / Light mode toggle

---

## 📜 License

Distributed under the **MIT License**. See [`LICENSE`](LICENSE) for details.

---

<div align="center">

Built with ☕ and a lot of `git commit --amend` by **[Alina Irfan](https://github.com/alinairfan1)**

</div>
