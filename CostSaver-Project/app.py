from flask import Flask, render_template, request, jsonify
from recommender import recommend_cities, generate_cluster_map

app = Flask(__name__)
generate_cluster_map()

@app.route('/')
def index():
  return render_template('index.html')

@app.route('/recommend', methods=['POST'])
def recommend():
    budget = int(request.form['budget'])
    rent = request.form['rent']
    priorities_raw = request.form.get('priorities')
    priorities = priorities_raw.split(',') if priorities_raw else []
    country = request.form.get('country')

    results = recommend_cities(budget, rent, priorities, country)

    if not results:
        return """
        <div class="glass rounded-2xl p-10 text-center" style="border: 1px solid rgba(239,68,68,0.2);">
          <div class="flex justify-center mb-4">
            <svg xmlns="http://www.w3.org/2000/svg" width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="#EF4444" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/><path d="M11 8v4"/><path d="M11 16h.01"/></svg>
          </div>
          <p class="font-grotesk font-bold text-xl mb-2" style="color: #F0F4FF;">No cities found</p>
          <p style="color: #6B7A9F;">No cities match your budget. Try increasing your budget or removing country filters.</p>
        </div>
        """

    # Header
    html = f"""
    <div class="fade-up">
      <div class="flex items-start justify-between mb-6 flex-wrap gap-3">
        <div>
          <div class="section-label mb-1">Top Matches</div>
          <p class="font-grotesk font-bold text-2xl" style="color: #F0F4FF;">
            {len(results)} Cities Found
          </p>
        </div>
        <div class="glass rounded-xl px-4 py-2 text-sm" style="border: 1px solid rgba(0,212,170,0.2);">
          <span style="color: #6B7A9F;">Budget:</span>
          <span class="font-grotesk font-bold ml-1" style="color: #00D4AA;">${budget}/mo</span>
        </div>
      </div>

      <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-5">
    """

    for i, r in enumerate(results):
        # Score styling
        if r['score'] > 8:
            score_class = "score-high"
        elif r['score'] > 6:
            score_class = "score-mid"
        else:
            score_class = "score-low"

        # Budget usage bar
        usage_pct = min(100, int((r['monthly_cost'] / budget) * 100))
        bar_color = "#00D4AA" if usage_pct < 80 else "#FF6B35" if usage_pct < 100 else "#EF4444"

        # Tag pill colors cycling
        tag_colors = ["tag-teal", "tag-orange", "tag-steel"]
        tags_html = ""
        for idx, tag in enumerate(r['tags']):
            pill_class = tag_colors[idx % len(tag_colors)]
            tags_html += f'<span class="tag-pill {pill_class}">{tag}</span>'

        # Internet / transport labels
        internet_label = "Fast" if r['internet_cost'] < 20 else "Good" if r['internet_cost'] < 35 else "Pricey"
        internet_color = "#00D4AA" if r['internet_cost'] < 20 else "#F0F4FF" if r['internet_cost'] < 35 else "#FF6B35"
        transport_label = "Cheap" if r['transport_cost'] < 30 else "Fair" if r['transport_cost'] < 50 else "Costly"
        transport_color = "#00D4AA" if r['transport_cost'] < 30 else "#F0F4FF" if r['transport_cost'] < 50 else "#FF6B35"

        # Cluster badge
        cluster_colors = {
            'High-Cost': ('rgba(239,68,68,0.12)', '#EF4444', 'rgba(239,68,68,0.3)'),
            'Mid-Range': ('rgba(255,107,53,0.12)', '#FF6B35', 'rgba(255,107,53,0.3)'),
            'Budget-Friendly': ('rgba(0,212,170,0.12)', '#00D4AA', 'rgba(0,212,170,0.3)'),
        }
        c_bg, c_text, c_border = cluster_colors.get(r['cluster'], cluster_colors['Mid-Range'])

        delay_ms = i * 60

        html += f"""
        <div class="city-card fade-up" style="animation-delay: {delay_ms}ms; padding: 28px;">

          <!-- Header row -->
          <div class="flex items-start justify-between gap-3 mb-4">
            <div class="min-w-0">
              <h3 class="font-grotesk font-bold text-base leading-tight mb-0.5 truncate" style="color: #F0F4FF;" title="{r['city']}, {r['country']}">
                {r['city']}
              </h3>
              <p class="text-xs" style="color: #6B7A9F;">{r['country']}</p>
            </div>
            <div class="score-ring {score_class}" title="Match score {r['score']}/10">
              {r['score']}
            </div>
          </div>

          <!-- Cluster badge -->
          <div class="mb-4">
            <span style="display:inline-flex; align-items:center; padding: 3px 10px; border-radius:999px; font-size:0.7rem; font-weight:700; letter-spacing:0.06em; background:{c_bg}; color:{c_text}; border:1px solid {c_border};">
              {r['cluster'].upper()}
            </span>
          </div>

          <!-- Stats -->
          <div class="flex mb-4 rounded-xl overflow-hidden" style="background: rgba(10,14,23,0.5); border: 1px solid rgba(255,255,255,0.05);">
            <div class="stat-item flex-1 min-w-0 p-2.5" style="border-right: 1px solid rgba(255,255,255,0.06);">
              <span class="stat-label" style="font-size:0.62rem;">Monthly</span>
              <span class="stat-value block truncate" style="font-size:0.75rem;">${r['monthly_cost']}</span>
            </div>
            <div class="stat-item flex-1 min-w-0 p-2.5" style="border-right: 1px solid rgba(255,255,255,0.06);">
              <span class="stat-label" style="font-size:0.62rem;">Rent</span>
              <span class="stat-value block truncate" style="font-size:0.75rem;">${round(r['rent'])}</span>
            </div>
            <div class="stat-item flex-1 min-w-0 p-2.5">
              <span class="stat-label" style="font-size:0.62rem;">Salary</span>
              <span class="stat-value block truncate" style="font-size:0.75rem;">${round(r['salary'])}</span>
            </div>
          </div>

          <!-- Budget usage bar -->
          <div class="mb-4">
            <div class="flex justify-between text-xs mb-1.5" style="color: #6B7A9F;">
              <span>Budget usage</span>
              <span style="color: {bar_color}; font-weight: 600;">{usage_pct}%</span>
            </div>
            <div class="budget-bar-track">
              <div class="budget-bar-fill" style="width: {usage_pct}%; background: linear-gradient(90deg, {bar_color}, {bar_color}cc);"></div>
            </div>
          </div>

          <!-- Internet + Transport -->
          <div class="flex gap-4 mb-4 text-xs">
            <div class="flex items-center gap-1.5">
              <svg xmlns="http://www.w3.org/2000/svg" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="{internet_color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12.55a11 11 0 0 1 14.08 0"/><path d="M1.42 9a16 16 0 0 1 21.16 0"/><path d="M8.53 16.11a6 6 0 0 1 6.95 0"/><line x1="12" x2="12" y1="20" y2="20"/></svg>
              <span style="color: {internet_color}; font-weight: 600;">{internet_label}</span>
              <span style="color: #6B7A9F;">WiFi</span>
            </div>
            <div class="flex items-center gap-1.5">
              <svg xmlns="http://www.w3.org/2000/svg" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="{transport_color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect width="16" height="16" x="4" y="3" rx="2"/><path d="M4 11h16"/><path d="M12 3v8"/><path d="m8 19-2 3"/><path d="m18 22-2-3"/><path d="M8 15h0"/><path d="M16 15h0"/></svg>
              <span style="color: {transport_color}; font-weight: 600;">{transport_label}</span>
              <span style="color: #6B7A9F;">Transit</span>
            </div>
          </div>

          <!-- Tags -->
          {f'<div class="flex flex-wrap gap-1.5">{tags_html}</div>' if tags_html else ''}

        </div>
        """

    html += "</div></div>"

    # Charts + Map section
    html += f"""
    <div class="mt-14 space-y-10 fade-up delay-300">

      <!-- Bar chart -->
      <div>
        <div class="flex items-center gap-3 mb-5">
          <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#00D4AA" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="18" x2="18" y1="20" y2="10"/><line x1="12" x2="12" y1="20" y2="4"/><line x1="6" x2="6" y1="20" y2="14"/></svg>
          <div class="section-label">Cost Breakdown</div>
          <div class="flex-1 h-line"></div>
        </div>
        <div class="glass rounded-2xl p-4 overflow-hidden" style="border: 1px solid rgba(0,212,170,0.12);">
          <img src="/static/charts/bar_chart.png"
               alt="Cost breakdown bar chart for recommended cities"
               class="w-full rounded-xl"
               style="max-height: 400px; object-fit: contain;" />
        </div>
      </div>

      <!-- Global map -->
      <div>
        <div class="flex items-center gap-3 mb-5">
          <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#00D4AA" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><path d="M12 2a14.5 14.5 0 0 0 0 20 14.5 14.5 0 0 0 0-20"/><path d="M2 12h20"/></svg>
          <div class="section-label">Global Cost Map</div>
          <div class="flex-1 h-line"></div>
        </div>
        <div class="rounded-2xl overflow-hidden" style="border: 2px solid rgba(0,212,170,0.15); box-shadow: 0 0 40px rgba(0,212,170,0.05);">
          <iframe src="/static/map.html"
                  class="w-full"
                  style="height: 560px; border: none; display: block;"
                  title="Global city cost tier map"
                  loading="lazy">
          </iframe>
        </div>
      </div>

    </div>
    """

    return html


if __name__ == '__main__':
    app.run(debug=True)
# META_HISTORY: chore: clean up unused imports and standardize formatting
