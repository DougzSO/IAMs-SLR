import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Rectangle
import seaborn as sns


# Set style for scientific publications
plt.style.use('seaborn-v0_8-whitegrid')
sns.set_palette("husl")
#plt.style.use('default')
#sns.set_style("whitegrid")
plt.rcParams['font.family'] = 'serif'
plt.rcParams['font.serif'] = ['Times New Roman']
plt.rcParams['font.size'] = 12
plt.rcParams['axes.labelsize'] = 14
plt.rcParams['axes.titlesize'] = 16
plt.rcParams['xtick.labelsize'] = 12
plt.rcParams['ytick.labelsize'] = 12
plt.rcParams['legend.fontsize'] = 12
plt.rcParams['figure.titlesize'] = 18

# Data provided
springer_data = {
    'Year': [2025, 2024, 2023, 2022, 2021, 2020, 2019, 2018, 2017, 2016, 2015, 2014, 2013, 2012, 2011, 2010],
    'Articles': [234, 276, 132, 82, 31, 11, 3, 1, 0, 0, 0, 0, 0, 0, 0, 0]
}

scopus_data = {
    'Year': [2025, 2024, 2023, 2022, 2021, 2020, 2019, 2018, 2017, 2016, 2015, 2014, 2013, 2012, 2011, 2010],
    'Articles': [0, 138, 107, 96, 88, 66, 56, 47, 26, 24, 15, 20, 18, 9, 3, 0]
}

# Create DataFrames
df_springer = pd.DataFrame(springer_data)
df_scopus = pd.DataFrame(scopus_data)

# Combine data
df_combined = pd.merge(df_springer, df_scopus, on='Year', how='outer', suffixes=('_Springer', '_Scopus'))
df_combined['Total'] = df_combined['Articles_Springer'] + df_combined['Articles_Scopus']
df_combined = df_combined.sort_values('Year')

# Calculate important metrics
pre_2016_scopus = df_combined[df_combined['Year'] < 2016]['Articles_Scopus'].sum()
post_2016_scopus = df_combined[df_combined['Year'] >= 2016]['Articles_Scopus'].sum()
scopus_increase = (post_2016_scopus / pre_2016_scopus - 1) * 100

pre_2023_springer = df_combined[df_combined['Year'] < 2023]['Articles_Springer'].sum()
post_2023_springer = df_combined[df_combined['Year'] >= 2023]['Articles_Springer'].sum()
springer_increase = (post_2023_springer / pre_2023_springer) if pre_2023_springer > 0 else float('inf')

total_post_2020 = df_combined[df_combined['Year'] >= 2020]['Total'].sum()
percentage_post_2020 = (total_post_2020 / df_combined['Total'].sum()) * 100

# Print metrics for the paper
print("Metrics for the paper section:")
print(f"- {scopus_increase:.0f}% increase in Scopus post-Paris Agreement (2016)")
print(f"- {springer_increase:.1f}x increase in Springer Nature post-IPCC AR6 (2023)")
print(f"- {percentage_post_2020:.0f}% of publications since 2020")

# Figure 1: Complete temporal distribution
fig, ax = plt.subplots(figsize=(12, 7))

# Define bar width
bar_width = 0.35
x_pos = np.arange(len(df_combined['Year']))

# Create bars
bars1 = ax.bar(x_pos - bar_width/2, df_combined['Articles_Scopus'], bar_width, 
               label='Scopus', alpha=0.8, color='#3498db', edgecolor='black', linewidth=0.5)
bars2 = ax.bar(x_pos + bar_width/2, df_combined['Articles_Springer'], bar_width, 
               label='Springer Nature', alpha=0.8, color='#2ecc71', edgecolor='black', linewidth=0.5)

# Add policy events
agreement_years = [2016, 2023]  # Paris Agreement and IPCC AR6
agreement_labels = ['Paris Agreement', 'IPCC AR6']
colors = ['#f39c12', '#9b59b6']

for i, year in enumerate(agreement_years):
    if year in df_combined['Year'].values:
        idx = df_combined[df_combined['Year'] == year].index[0]
        ax.axvline(x=idx, color=colors[i], linestyle='--', alpha=0.7, linewidth=2)
        ax.text(idx, ax.get_ylim()[1] * 0.95, agreement_labels[i], 
                rotation=90, verticalalignment='top', fontweight='bold', 
                color=colors[i], fontsize=11)

# Customize the chart
ax.set_xlabel('Year', fontsize=14, fontweight='bold')
ax.set_ylabel('Number of Articles', fontsize=14, fontweight='bold')
ax.set_title('Temporal Distribution of Integrated Assessment Model Publications', fontsize=16, fontweight='bold')
ax.set_xticks(x_pos)
ax.set_xticklabels(df_combined['Year'], rotation=45)
ax.legend(frameon=True, fancybox=True, shadow=True)

# Add grid
ax.grid(True, alpha=0.3)

# Add values on bars
for bar in bars1:
    height = bar.get_height()
    if height > 0:
        ax.text(bar.get_x() + bar.get_width()/2., height + 5,
                f'{int(height)}', ha='center', va='bottom', fontsize=9)

for bar in bars2:
    height = bar.get_height()
    if height > 0:
        ax.text(bar.get_x() + bar.get_width()/2., height + 5,
                f'{int(height)}', ha='center', va='bottom', fontsize=9)

# Add note about Springer metadata
ax.text(0.02, 0.98, 'Note: Only 536 of 1002 Springer records had complete temporal metadata', 
        transform=ax.transAxes, fontsize=10, verticalalignment='top',
        bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))

plt.tight_layout()
plt.savefig('temporal_distribution.png', dpi=600, bbox_inches='tight')
plt.savefig('temporal_distribution.eps', format='eps', dpi=600, bbox_inches='tight')
plt.show()

# Figure 2: Cumulative trend
fig, ax = plt.subplots(figsize=(12, 7))

# Calculate cumulative values
df_combined['Cumulative_Scopus'] = df_combined['Articles_Scopus'].cumsum()
df_combined['Cumulative_Springer'] = df_combined['Articles_Springer'].cumsum()
df_combined['Cumulative_Total'] = df_combined['Total'].cumsum()

# Plot cumulative lines
ax.plot(df_combined['Year'], df_combined['Cumulative_Scopus'], 
        label='Scopus (Cumulative)', linewidth=2.5, marker='o', color='#3498db', markersize=6)
ax.plot(df_combined['Year'], df_combined['Cumulative_Springer'], 
        label='Springer Nature (Cumulative)', linewidth=2.5, marker='s', color='#2ecc71', markersize=6)
ax.plot(df_combined['Year'], df_combined['Cumulative_Total'], 
        label='Total (Cumulative)', linewidth=3, marker='^', color='#e74c3c', markersize=6)

# Add policy events
for i, year in enumerate(agreement_years):
    if year in df_combined['Year'].values:
        ax.axvline(x=year, color=colors[i], linestyle='--', alpha=0.7, linewidth=2)
        ax.text(year, ax.get_ylim()[1] * 0.1, agreement_labels[i], 
                rotation=90, verticalalignment='bottom', fontweight='bold', 
                color=colors[i], fontsize=11)

# Customize the chart
ax.set_xlabel('Year', fontsize=14, fontweight='bold')
ax.set_ylabel('Cumulative Publications', fontsize=14, fontweight='bold')
ax.set_title('Cumulative Growth of Integrated Assessment Model Publications', fontsize=16, fontweight='bold')
ax.legend(frameon=True, fancybox=True, shadow=True)
ax.grid(True, alpha=0.3)

# Add annotations for inflection points
for year in agreement_years:
    if year in df_combined['Year'].values:
        row = df_combined[df_combined['Year'] == year].iloc[0]
        ax.annotate(f'{int(row["Cumulative_Total"])} articles',
                   xy=(year, row['Cumulative_Total']),
                   xytext=(10, 10), textcoords='offset points',
                   bbox=dict(boxstyle='round,pad=0.3', fc='yellow', alpha=0.7),
                   arrowprops=dict(arrowstyle='->', connectionstyle='arc3,rad=0'))

plt.tight_layout()
plt.savefig('cumulative_growth.png', dpi=600, bbox_inches='tight')
plt.savefig('cumulative_growth.eps', format='eps', dpi=600, bbox_inches='tight')
plt.show()

# Figure 3: Period comparison (before/after events)
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))

# Data for first chart (Scopus)
periods_scopus = ['Pre-2016', 'Post-2016']
values_scopus = [pre_2016_scopus, post_2016_scopus]
colors_scopus = ['#e74c3c', '#3498db']

bars1 = ax1.bar(periods_scopus, values_scopus, color=colors_scopus, alpha=0.7, edgecolor='black', linewidth=0.5)
ax1.set_title('Scopus: Publications Before and After Paris Agreement', fontweight='bold')
ax1.set_ylabel('Number of Articles')

# Add values on bars
for bar in bars1:
    height = bar.get_height()
    ax1.text(bar.get_x() + bar.get_width()/2., height + 5,
            f'{int(height)}', ha='center', va='bottom')

# Data for second chart (Springer)
periods_springer = ['Pre-2023', 'Post-2023']
values_springer = [pre_2023_springer, post_2023_springer]
colors_springer = ['#e74c3c', '#2ecc71']

bars2 = ax2.bar(periods_springer, values_springer, color=colors_springer, alpha=0.7, edgecolor='black', linewidth=0.5)
ax2.set_title('Springer Nature: Publications Before and After IPCC AR6', fontweight='bold')
ax2.set_ylabel('Number of Articles')

# Add values on bars
for bar in bars2:
    height = bar.get_height()
    ax2.text(bar.get_x() + bar.get_width()/2., height + 5,
            f'{int(height)}', ha='center', va='bottom')

plt.tight_layout()
plt.savefig('period_comparison.png', dpi=600, bbox_inches='tight')
plt.savefig('period_comparison.eps', format='eps', dpi=600, bbox_inches='tight')
plt.show()

# Save metrics to file for reference
with open('study_metrics.txt', 'w') as f:
    f.write("Metrics calculated for the bibliometric study:\n")
    f.write("================================================\n\n")
    f.write(f"1. Increase in Scopus post-Paris Agreement (2016): {scopus_increase:.0f}%\n")
    f.write(f"   - Pre-2016: {pre_2016_scopus} articles\n")
    f.write(f"   - Post-2016: {post_2016_scopus} articles\n\n")
    f.write(f"2. Increase in Springer Nature post-IPCC AR6 (2023): {springer_increase:.1f}x\n")
    f.write(f"   - Pre-2023: {pre_2023_springer} articles\n")
    f.write(f"   - Post-2023: {post_2023_springer} articles\n\n")
    f.write(f"3. Publications since 2020: {total_post_2020} articles ({percentage_post_2020:.0f}% of total)\n")