import pandas as pd
import matplotlib.pyplot as plt

# Load CSV
df = pd.read_csv('image_color_analysis_multi_sic.csv')

# Filter out zero-color rows
df = df[(df['green_pixels'] > 0) | (df['red_pixels'] > 0) | (df['blue_pixels'] > 0)]

# Count raw data points per SIC (before aggregation)
raw_counts = df.groupby('sic').size().to_dict()

# Calculate percentages
df['total_pixels'] = df['green_pixels'] + df['red_pixels'] + df['blue_pixels']
df['green_pct'] = df['green_pixels'] / df['total_pixels']
df['red_pct'] = df['red_pixels'] / df['total_pixels']
df['blue_pct'] = df['blue_pixels'] / df['total_pixels']

# Aggregate by accession first
df_avg = df.groupby(['sic', 'industry', 'accession', 'filing_date'])[['green_pct', 'red_pct', 'blue_pct']].mean().reset_index()

# Convert filing_date to datetime and extract year
df_avg['filing_date'] = pd.to_datetime(df_avg['filing_date'])
df_avg['year'] = df_avg['filing_date'].dt.year

# Filter to 2010 onwards
df_avg = df_avg[df_avg['year'] >= 2010]

# Aggregate by year and SIC
df_yearly = df_avg.groupby(['sic', 'industry', 'year'])[['green_pct', 'red_pct', 'blue_pct']].mean().reset_index()

# Calculate ratio
df_yearly['green_vs_others'] = (2 * df_yearly['green_pct']) / (df_yearly['red_pct'] + df_yearly['blue_pct'])

# Filter to only keep selected SICs (remove paper, retail, finance)
selected_sics = [3711, 2911, 4911, 1311, 7372, 2834]
df_yearly_filtered = df_yearly[df_yearly['sic'].isin(selected_sics)]

# Get global y-axis limits
y_min = df_yearly_filtered['green_vs_others'].min()
y_max = df_yearly_filtered['green_vs_others'].max()

# Create facet grid (2x3)
fig, axes = plt.subplots(2, 3, figsize=(18, 8), sharey=True)
axes = axes.flatten()

for idx, sic in enumerate(selected_sics):
    ax = axes[idx]
    data = df_yearly_filtered[df_yearly_filtered['sic'] == sic]
    
    if not data.empty:
        industry_name = data['industry'].iloc[0]
        n_raw = raw_counts.get(sic, 0)
        ax.plot(data['year'], data['green_vs_others'], marker='o', linewidth=2, color='green')
        ax.set_title(f"{industry_name} ({sic})\nn={n_raw:,} images", fontsize=10, fontweight='bold')
        ax.grid(True, alpha=0.3)
        ax.set_ylim(y_min * 0.9, y_max * 1.1)
        ax.tick_params(axis='x', rotation=45)

fig.text(0.5, 0.04, 'Year', ha='center', fontsize=12)
fig.text(0.04, 0.5, 'Ratio: 2×Green/(Red+Blue)', va='center', rotation='vertical', fontsize=12)
fig.suptitle('Greenwashing Analysis: Green Color Usage by Industry (2010+)', fontsize=14, fontweight='bold', y=0.98)
plt.tight_layout(rect=[0.05, 0.05, 1, 0.95])
plt.savefig('greenwashing_facet_grid_filtered.png', dpi=300, bbox_inches='tight')
plt.close()