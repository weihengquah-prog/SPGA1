# PART 3: DATA VISUALISATION
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

try:
    trapezoid = np.trapezoid
except AttributeError:
    trapezoid = np.trapz

# Load cleaned dataset and sort chronologically
df = pd.read_csv('pv_dataset_cleaned.csv')
df['Date'] = pd.to_datetime(df['Date'], dayfirst=True, format='mixed')
df = df.sort_values(['Site', 'Date', 'Hour'])
sites = ['Rooftop', 'Carport', 'Ground']
colours = {'Rooftop': 'tab:red', 'Carport': 'tab:blue', 'Ground': 'tab:green'}

# Compute daily energy (kWh) and hourly ramp rate (kW/h) for plotting
daily = pd.DataFrame([
    {'Date': date, 'Site': site, 'Energy_kWh': trapezoid(g['Output_kW'], g['Hour'])}
    for (date, site), g in df.groupby(['Date', 'Site'])
])
best_day = daily.groupby('Date')['Energy_kWh'].sum().idxmax()

df['Ramp_kWh'] = df.groupby(['Site', 'Date'])['Output_kW'].transform(
    lambda s: np.gradient(s.values, df.loc[s.index, 'Hour'].values)
)
worst = df.loc[df['Ramp_kWh'].idxmin()]
drop_date, drop_site, drop_hour = worst['Date'], worst['Site'], worst['Hour']

# 3.1 Hourly output over the month (one subplot per site)
df['Datetime'] = df['Date'] + pd.to_timedelta(df['Hour'], unit='h')
fig, axes = plt.subplots(3, 1, sharex=True, sharey=True, figsize=(12, 7.5))
for ax, site in zip(axes, sites):
    d = df[df['Site'] == site]
    ax.plot(d['Datetime'], d['Output_kW'], color=colours[site], linewidth=0.8)
    ax.set(title=f'{site} - Hourly PV Output, September 2026', ylabel='Output (kW)')
    ax.grid(True)
axes[-1].set_xlabel('Date')
plt.tight_layout(); plt.savefig('fig_3_1_hourly_output.png', dpi=150); plt.show()

# 3.2 Multi-line plot of daily energy across all three sites
plt.figure(figsize=(11, 4.2))
for site in sites:
    d = daily[daily['Site'] == site]
    plt.plot(d['Date'], d['Energy_kWh'], marker='o', markersize=4, color=colours[site], label=site)
plt.title('Daily Energy of Each Site, September 2026')
plt.xlabel('Date'); plt.ylabel('Daily energy (kWh)'); plt.legend(); plt.grid(True)
plt.xticks(rotation=45); plt.tight_layout(); plt.savefig('fig_3_2_daily_energy.png', dpi=150); plt.show()

# 3.3 Best day power curve of each site with shaded energy area
fig, axes = plt.subplots(1, 3, sharey=True, figsize=(14, 4.2))
for ax, site in zip(axes, sites):
    day = df[(df['Site'] == site) & (df['Date'] == best_day)]
    e = trapezoid(day['Output_kW'], day['Hour'])
    ax.plot(day['Hour'], day['Output_kW'], marker='o', color=colours[site])
    ax.fill_between(day['Hour'], day['Output_kW'], alpha=0.3, color=colours[site], label=f'Energy = {e:.1f} kWh')
    ax.set(title=f'{site} - {best_day.date()}', xlabel='Hour of day'); ax.legend(); ax.grid(True)
axes[0].set_ylabel('Output (kW)')
plt.suptitle('Best Day: Power Curves and Daily Energy')
plt.tight_layout(); plt.savefig('fig_3_3_best_day.png', dpi=150); plt.show()

# 3.4 Day with largest drop: stacked power curve and ramp rate
day = df[(df['Site'] == drop_site) & (df['Date'] == drop_date)]
fig, (ax1, ax2) = plt.subplots(2, 1, sharex=True, figsize=(9, 5.5))
ax1.plot(day['Hour'], day['Output_kW'], marker='o', color=colours[drop_site])
ax1.axvline(drop_hour, color='black', linestyle='--', label='Largest drop')
ax1.set(ylabel='Output (kW)', title=f'{drop_site} - {drop_date.date()}: Power Curve and Ramp Rate')
ax1.legend(); ax1.grid(True)
ax2.plot(day['Hour'], day['Ramp_kWh'], marker='s', color='red')
ax2.axhline(0, color='grey', linewidth=0.8); ax2.axvline(drop_hour, color='black', linestyle='--')
ax2.set(ylabel='Ramp rate (kW/h)', xlabel='Hour of day'); ax2.grid(True)
plt.tight_layout(); plt.savefig('fig_3_4_largest_drop.png', dpi=150); plt.show()

# 3.5 Scatter plots: Output vs Irradiance & Panel Temperature by site
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 4.5))
for site in sites:
    d = df[df['Site'] == site]
    ax1.scatter(d['Irradiance_Wm2'], d['Output_kW'], s=10, color=colours[site], alpha=0.6, label=site)
    ax2.scatter(d['Panel_Temp_C'], d['Output_kW'], s=10, color=colours[site], alpha=0.6, label=site)
ax1.set(title='Irradiance vs PV Output', xlabel='Irradiance (W/m²)', ylabel='Output (kW)')
ax2.set(title='Panel Temperature vs PV Output', xlabel='Panel temperature (°C)', ylabel='Output (kW)')
for ax in (ax1, ax2): ax.legend(); ax.grid(True)
plt.tight_layout(); plt.savefig('fig_3_5_scatter.png', dpi=150); plt.show()
