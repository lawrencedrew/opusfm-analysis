import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import os
import warnings
warnings.filterwarnings('ignore')

# ── Setup ──────────────────────────────────────────────────────────────────────
FILE   = os.path.expanduser('~/Downloads/OPUSFM TASK DATA 15-04-26.xlsx')
OUTDIR = os.path.expanduser('~/opusfm_analysis/report')
os.makedirs(OUTDIR, exist_ok=True)

print("Loading data …")
df = pd.read_excel(FILE)
print(f"  {len(df):,} rows  ×  {len(df.columns)} columns\n")

# ── Helpers ────────────────────────────────────────────────────────────────────
BLUE   = '#1f77b4'
ORANGE = '#ff7f0e'
GREEN  = '#2ca02c'
RED    = '#d62728'

def savefig(name):
    path = os.path.join(OUTDIR, name)
    plt.tight_layout()
    plt.savefig(path, dpi=130, bbox_inches='tight')
    plt.close()
    print(f"  saved → {path}")

def pct(n, total):
    return f"{n:,}  ({n/total*100:.1f}%)"

# ════════════════════════════════════════════════════════════════════════════════
# 1. OVERVIEW
# ════════════════════════════════════════════════════════════════════════════════
print("=" * 60)
print("1. OVERVIEW")
print("=" * 60)

total        = len(df)
date_min     = df['logdate'].min().strftime('%d %b %Y')
date_max     = df['logdate'].max().strftime('%d %b %Y')
completed    = (df['taskStatus'] == 'Complete').sum()
clients      = df['clientName'].nunique()
buildings    = df['buildingName'].nunique()
engineers    = df['FirstEngineer'].nunique()
regions      = df['Region'].nunique()

print(f"  Date range        : {date_min}  →  {date_max}")
print(f"  Total tasks       : {total:,}")
print(f"  Completed         : {pct(completed, total)}")
print(f"  Unique clients    : {clients:,}")
print(f"  Unique buildings  : {buildings:,}")
print(f"  Unique engineers  : {engineers:,}")
print(f"  Regions           : {regions}")
print()

# ════════════════════════════════════════════════════════════════════════════════
# 2. TASK STATUS & TYPE
# ════════════════════════════════════════════════════════════════════════════════
print("=" * 60)
print("2. TASK STATUS & TYPE")
print("=" * 60)

status_counts = df['taskStatus'].value_counts()
type_counts   = df['LoggedTaskType'].value_counts()

print("\n  Task Status:")
for k, v in status_counts.items():
    print(f"    {k:<20} {pct(v, total)}")

print("\n  Task Type:")
for k, v in type_counts.items():
    print(f"    {k:<20} {pct(v, total)}")
print()

fig, axes = plt.subplots(1, 2, figsize=(13, 5))
fig.suptitle('Task Status & Type', fontsize=14, fontweight='bold')

axes[0].pie(status_counts, labels=status_counts.index, autopct='%1.1f%%', startangle=140)
axes[0].set_title('Task Status')

axes[1].pie(type_counts, labels=type_counts.index, autopct='%1.1f%%', startangle=140)
axes[1].set_title('Task Type')

savefig('01_task_status_type.png')

# ════════════════════════════════════════════════════════════════════════════════
# 3. SLA PERFORMANCE
# ════════════════════════════════════════════════════════════════════════════════
print("=" * 60)
print("3. SLA PERFORMANCE")
print("=" * 60)

att_sla = df['attSla'].value_counts()
com_sla = df['comSla'].value_counts()

att_pass = df['attSla'].str.contains('Pass|Within', na=False).sum()
att_fail = df['attSla'].str.contains('Fail', na=False).sum()
com_pass = df['comSla'].str.contains('Pass|Within', na=False).sum()
com_fail = df['comSla'].str.contains('Fail', na=False).sum()
att_total = att_pass + att_fail
com_total = com_pass + com_fail

print(f"\n  Attendance SLA  Pass: {pct(att_pass, att_total)}    Fail: {pct(att_fail, att_total)}")
print(f"  Completion SLA  Pass: {pct(com_pass, com_total)}    Fail: {pct(com_fail, com_total)}")

# SLA by Region
sla_region = df.groupby('Region').apply(
    lambda x: pd.Series({
        'att_pass_pct': x['attSla'].str.contains('Pass|Within', na=False).mean() * 100,
        'com_pass_pct': x['comSla'].str.contains('Pass|Within', na=False).mean() * 100,
        'tasks':        len(x)
    })
).sort_values('com_pass_pct', ascending=True)

print("\n  Completion SLA Pass % by Region:")
for region, row in sla_region.iterrows():
    bar = '█' * int(row['com_pass_pct'] / 5)
    print(f"    {region:<25} {row['com_pass_pct']:5.1f}%  {bar}")
print()

fig, axes = plt.subplots(1, 2, figsize=(14, 5))
fig.suptitle('SLA Performance', fontsize=14, fontweight='bold')

# Overall SLA bars
sla_df = pd.DataFrame({
    'Pass': [att_pass / att_total * 100, com_pass / com_total * 100],
    'Fail': [att_fail / att_total * 100, com_fail / com_total * 100]
}, index=['Attendance SLA', 'Completion SLA'])
sla_df.plot(kind='bar', ax=axes[0], color=[GREEN, RED], edgecolor='white', width=0.5)
axes[0].set_title('Overall SLA Pass vs Fail (%)')
axes[0].set_ylabel('Percentage')
axes[0].set_ylim(0, 110)
axes[0].tick_params(axis='x', rotation=0)
for p in axes[0].patches:
    axes[0].annotate(f'{p.get_height():.1f}%', (p.get_x() + p.get_width() / 2, p.get_height() + 1),
                     ha='center', va='bottom', fontsize=9)

# Completion SLA by region
axes[1].barh(sla_region.index, sla_region['com_pass_pct'], color=BLUE, edgecolor='white')
axes[1].set_xlabel('Completion SLA Pass %')
axes[1].set_title('Completion SLA Pass % by Region')
axes[1].set_xlim(0, 105)
for i, (region, row) in enumerate(sla_region.iterrows()):
    axes[1].text(row['com_pass_pct'] + 0.5, i, f"{row['com_pass_pct']:.1f}%", va='center', fontsize=8)

savefig('02_sla_performance.png')

# ════════════════════════════════════════════════════════════════════════════════
# 4. COMPLIANCE
# ════════════════════════════════════════════════════════════════════════════════
print("=" * 60)
print("4. COMPLIANCE")
print("=" * 60)

comp = df['Compliance'].value_counts()
comp_total = comp.sum()
comp_y = comp.get('Y', 0)
comp_n = comp.get('N', 0)
print(f"\n  Compliant (Y)     : {pct(comp_y, comp_total)}")
print(f"  Non-Compliant (N) : {pct(comp_n, comp_total)}")

# Compliance by discipline (top 15)
comp_disc = df[df['Compliance'].isin(['Y','N'])].groupby('Disc2Discipline').apply(
    lambda x: (x['Compliance'] == 'Y').mean() * 100
).sort_values(ascending=True).tail(15)

print("\n  Compliance % (top 15 disciplines by compliance rate):")
for disc, rate in comp_disc.items():
    bar = '█' * int(rate / 5)
    print(f"    {disc:<45} {rate:5.1f}%  {bar}")
print()

fig, axes = plt.subplots(1, 2, figsize=(14, 6))
fig.suptitle('Compliance', fontsize=14, fontweight='bold')

axes[0].pie([comp_y, comp_n], labels=['Compliant', 'Non-Compliant'],
            colors=[GREEN, RED], autopct='%1.1f%%', startangle=90)
axes[0].set_title('Overall Compliance')

axes[1].barh(comp_disc.index, comp_disc.values, color=BLUE, edgecolor='white')
axes[1].set_xlabel('Compliance %')
axes[1].set_title('Compliance % by Discipline (Top 15)')
axes[1].set_xlim(0, 110)
for i, (disc, rate) in enumerate(comp_disc.items()):
    axes[1].text(rate + 0.5, i, f"{rate:.1f}%", va='center', fontsize=7)

savefig('03_compliance.png')

# ════════════════════════════════════════════════════════════════════════════════
# 5. FIRST FIX RATE & RECALLS
# ════════════════════════════════════════════════════════════════════════════════
print("=" * 60)
print("5. FIRST FIX RATE & RECALLS")
print("=" * 60)

ff_total  = df['firstFix'].isin(['First Fix', 'Not First Fix']).sum()
ff_pass   = (df['firstFix'] == 'First Fix').sum()
ff_fail   = (df['firstFix'] == 'Not First Fix').sum()
rec_total = df['recallTask'].isin(['Recall', 'Not Recall']).sum()
recall    = (df['recallTask'] == 'Recall').sum()
warranty  = (df['warrantyTask'] == 'Warranty').sum()

print(f"\n  First Fix         : {pct(ff_pass, ff_total)}")
print(f"  Not First Fix     : {pct(ff_fail, ff_total)}")
print(f"  Recall Tasks      : {pct(recall, rec_total)}")
print(f"  Warranty Tasks    : {warranty:,}")

# First fix by discipline (top 10 task volume disciplines)
top_discs = df['Disc2Discipline'].value_counts().head(10).index
ff_by_disc = df[df['Disc2Discipline'].isin(top_discs)].groupby('Disc2Discipline').apply(
    lambda x: (x['firstFix'] == 'First Fix').mean() * 100
).sort_values()

print("\n  First Fix % (top 10 disciplines by volume):")
for disc, rate in ff_by_disc.items():
    bar = '█' * int(rate / 5)
    print(f"    {disc:<45} {rate:5.1f}%  {bar}")
print()

fig, axes = plt.subplots(1, 2, figsize=(14, 6))
fig.suptitle('First Fix Rate & Recalls', fontsize=14, fontweight='bold')

axes[0].pie([ff_pass, ff_fail], labels=['First Fix', 'Not First Fix'],
            colors=[GREEN, ORANGE], autopct='%1.1f%%', startangle=90)
axes[0].set_title('Overall First Fix Rate')

axes[1].barh(ff_by_disc.index, ff_by_disc.values, color=BLUE, edgecolor='white')
axes[1].set_xlabel('First Fix %')
axes[1].set_title('First Fix % by Discipline (Top 10 by Volume)')
axes[1].set_xlim(0, 110)
for i, (disc, rate) in enumerate(ff_by_disc.items()):
    axes[1].text(rate + 0.5, i, f"{rate:.1f}%", va='center', fontsize=8)

savefig('04_first_fix_recalls.png')

# ════════════════════════════════════════════════════════════════════════════════
# 6. COST ANALYSIS
# ════════════════════════════════════════════════════════════════════════════════
print("=" * 60)
print("6. COST ANALYSIS")
print("=" * 60)

total_cost      = df['costValue'].sum()
total_applied   = df['appliedValue'].sum()
total_materials = df['CostOfMaterials'].sum()
total_quoted    = df['OriginalQuotedValue'].sum()
avg_cost        = df['costValue'].mean()

print(f"\n  Total Cost Value       : £{total_cost:>14,.2f}")
print(f"  Total Applied Value    : £{total_applied:>14,.2f}")
print(f"  Total Materials Cost   : £{total_materials:>14,.2f}")
print(f"  Total Original Quoted  : £{total_quoted:>14,.2f}")
print(f"  Avg Cost per Task      : £{avg_cost:>14,.2f}")

# Cost by Region
cost_region = df.groupby('Region')['costValue'].sum().sort_values(ascending=False)
print("\n  Cost Value by Region:")
for region, cost in cost_region.items():
    print(f"    {region:<25}  £{cost:>12,.2f}")
print()

# Cost by discipline (top 10)
cost_disc = df.groupby('Disc2Discipline')['costValue'].sum().sort_values(ascending=False).head(10)

fig, axes = plt.subplots(1, 2, figsize=(14, 6))
fig.suptitle('Cost Analysis', fontsize=14, fontweight='bold')

axes[0].bar(cost_region.index, cost_region.values / 1_000, color=BLUE, edgecolor='white')
axes[0].set_title('Total Cost Value by Region (£k)')
axes[0].set_ylabel('£ (thousands)')
axes[0].tick_params(axis='x', rotation=45)
axes[0].yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f'£{x:,.0f}k'))

axes[1].barh(cost_disc.index[::-1], cost_disc.values[::-1] / 1_000, color=ORANGE, edgecolor='white')
axes[1].set_xlabel('£ (thousands)')
axes[1].set_title('Top 10 Disciplines by Cost Value (£k)')
axes[1].xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f'£{x:,.0f}k'))

savefig('05_cost_analysis.png')

# ════════════════════════════════════════════════════════════════════════════════
# 7. ENGINEER PERFORMANCE
# ════════════════════════════════════════════════════════════════════════════════
print("=" * 60)
print("7. ENGINEER PERFORMANCE")
print("=" * 60)

eng = df[df['FirstEngineer'].notna()].groupby('FirstEngineer').agg(
    tasks         = ('TaskNumber', 'count'),
    first_fix_pct = ('firstFix',  lambda x: (x == 'First Fix').mean() * 100),
    recall_pct    = ('recallTask', lambda x: (x == 'Recall').mean() * 100),
    avg_tos_hr    = ('TOS(Hr)',    'mean'),
    com_sla_pct   = ('comSla',    lambda x: x.str.contains('Pass|Within', na=False).mean() * 100)
).sort_values('tasks', ascending=False)

print(f"\n  Top 20 engineers by task volume:\n")
print(f"  {'Engineer':<30} {'Tasks':>6}  {'1st Fix':>8}  {'Recall':>8}  {'Comp SLA':>9}  {'Avg TOS(hr)':>11}")
print("  " + "-" * 80)
for eng_name, row in eng.head(20).iterrows():
    print(f"  {eng_name:<30} {int(row['tasks']):>6}  {row['first_fix_pct']:>7.1f}%  {row['recall_pct']:>7.1f}%  {row['com_sla_pct']:>8.1f}%  {row['avg_tos_hr']:>11.2f}")
print()

# Top 15 by tasks for charts
top_eng = eng.head(15)

fig, axes = plt.subplots(2, 2, figsize=(16, 10))
fig.suptitle('Engineer Performance (Top 15 by Task Volume)', fontsize=14, fontweight='bold')

axes[0,0].barh(top_eng.index[::-1], top_eng['tasks'][::-1], color=BLUE, edgecolor='white')
axes[0,0].set_title('Task Count')
axes[0,0].set_xlabel('Tasks')

axes[0,1].barh(top_eng.index[::-1], top_eng['first_fix_pct'][::-1], color=GREEN, edgecolor='white')
axes[0,1].set_title('First Fix Rate (%)')
axes[0,1].set_xlabel('%')
axes[0,1].set_xlim(0, 110)

axes[1,0].barh(top_eng.index[::-1], top_eng['com_sla_pct'][::-1], color=ORANGE, edgecolor='white')
axes[1,0].set_title('Completion SLA Pass (%)')
axes[1,0].set_xlabel('%')
axes[1,0].set_xlim(0, 110)

axes[1,1].barh(top_eng.index[::-1], top_eng['avg_tos_hr'][::-1], color=RED, edgecolor='white')
axes[1,1].set_title('Avg Time on Site (Hours)')
axes[1,1].set_xlabel('Hours')

savefig('06_engineer_performance.png')

# ════════════════════════════════════════════════════════════════════════════════
# 8. REGIONAL BREAKDOWN
# ════════════════════════════════════════════════════════════════════════════════
print("=" * 60)
print("8. REGIONAL BREAKDOWN")
print("=" * 60)

region_stats = df.groupby('Region').agg(
    tasks         = ('TaskNumber', 'count'),
    first_fix_pct = ('firstFix',  lambda x: (x == 'First Fix').mean() * 100),
    recall_pct    = ('recallTask', lambda x: (x == 'Recall').mean() * 100),
    com_sla_pct   = ('comSla',    lambda x: x.str.contains('Pass|Within', na=False).mean() * 100),
    avg_tos_hr    = ('TOS(Hr)',   'mean'),
    total_cost    = ('costValue', 'sum')
).sort_values('tasks', ascending=False)

print(f"\n  {'Region':<25} {'Tasks':>7}  {'1st Fix':>8}  {'Recall':>8}  {'Comp SLA':>9}  {'Avg TOS':>8}  {'Cost £':>12}")
print("  " + "-" * 90)
for reg, row in region_stats.iterrows():
    print(f"  {reg:<25} {int(row['tasks']):>7,}  {row['first_fix_pct']:>7.1f}%  {row['recall_pct']:>7.2f}%  {row['com_sla_pct']:>8.1f}%  {row['avg_tos_hr']:>7.2f}h  £{row['total_cost']:>10,.0f}")
print()

fig, axes = plt.subplots(2, 2, figsize=(16, 10))
fig.suptitle('Regional Breakdown', fontsize=14, fontweight='bold')

rs = region_stats.sort_values('tasks')
axes[0,0].barh(rs.index, rs['tasks'], color=BLUE, edgecolor='white')
axes[0,0].set_title('Task Volume by Region')
axes[0,0].set_xlabel('Tasks')

rs2 = region_stats.sort_values('com_sla_pct')
axes[0,1].barh(rs2.index, rs2['com_sla_pct'], color=GREEN, edgecolor='white')
axes[0,1].set_title('Completion SLA Pass % by Region')
axes[0,1].set_xlabel('%')
axes[0,1].set_xlim(0, 110)
for i, (reg, row) in enumerate(rs2.iterrows()):
    axes[0,1].text(row['com_sla_pct'] + 0.3, i, f"{row['com_sla_pct']:.1f}%", va='center', fontsize=7)

rs3 = region_stats.sort_values('first_fix_pct')
axes[1,0].barh(rs3.index, rs3['first_fix_pct'], color=ORANGE, edgecolor='white')
axes[1,0].set_title('First Fix % by Region')
axes[1,0].set_xlabel('%')
axes[1,0].set_xlim(0, 110)

rs4 = region_stats.sort_values('total_cost', ascending=False)
axes[1,1].bar(rs4.index, rs4['total_cost'] / 1_000, color=RED, edgecolor='white')
axes[1,1].set_title('Total Cost by Region (£k)')
axes[1,1].set_ylabel('£ (thousands)')
axes[1,1].tick_params(axis='x', rotation=45)
axes[1,1].yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f'£{x:,.0f}k'))

savefig('07_regional_breakdown.png')

# ════════════════════════════════════════════════════════════════════════════════
# 9. TASK TRENDS OVER TIME
# ════════════════════════════════════════════════════════════════════════════════
print("=" * 60)
print("9. TASK TRENDS OVER TIME")
print("=" * 60)

df['yearmonth'] = df['logdate'].dt.to_period('M')
monthly = df.groupby('yearmonth').agg(
    tasks         = ('TaskNumber', 'count'),
    com_sla_pass  = ('comSla', lambda x: x.str.contains('Pass|Within', na=False).mean() * 100),
    first_fix     = ('firstFix', lambda x: (x == 'First Fix').mean() * 100),
    total_cost    = ('costValue', 'sum')
).reset_index()
monthly['yearmonth_str'] = monthly['yearmonth'].astype(str)

print(f"\n  {'Month':<12} {'Tasks':>7}  {'Comp SLA%':>10}  {'1st Fix%':>9}  {'Cost £':>12}")
print("  " + "-" * 57)
for _, row in monthly.iterrows():
    print(f"  {row['yearmonth_str']:<12} {int(row['tasks']):>7,}  {row['com_sla_pass']:>9.1f}%  {row['first_fix']:>8.1f}%  £{row['total_cost']:>10,.0f}")
print()

fig, axes = plt.subplots(2, 2, figsize=(16, 10))
fig.suptitle('Monthly Trends', fontsize=14, fontweight='bold')

x = range(len(monthly))
xticks = list(x)
xlabels = monthly['yearmonth_str'].tolist()

axes[0,0].bar(x, monthly['tasks'], color=BLUE, edgecolor='white')
axes[0,0].set_title('Tasks Logged per Month')
axes[0,0].set_ylabel('Tasks')
axes[0,0].set_xticks(xticks); axes[0,0].set_xticklabels(xlabels, rotation=45, ha='right', fontsize=7)

axes[0,1].plot(x, monthly['com_sla_pass'], marker='o', color=GREEN, linewidth=2)
axes[0,1].set_title('Completion SLA Pass % per Month')
axes[0,1].set_ylabel('%')
axes[0,1].set_ylim(0, 105)
axes[0,1].set_xticks(xticks); axes[0,1].set_xticklabels(xlabels, rotation=45, ha='right', fontsize=7)
axes[0,1].axhline(y=monthly['com_sla_pass'].mean(), color='red', linestyle='--', alpha=0.6, label=f"Avg {monthly['com_sla_pass'].mean():.1f}%")
axes[0,1].legend(fontsize=8)

axes[1,0].plot(x, monthly['first_fix'], marker='o', color=ORANGE, linewidth=2)
axes[1,0].set_title('First Fix % per Month')
axes[1,0].set_ylabel('%')
axes[1,0].set_ylim(0, 105)
axes[1,0].set_xticks(xticks); axes[1,0].set_xticklabels(xlabels, rotation=45, ha='right', fontsize=7)
axes[1,0].axhline(y=monthly['first_fix'].mean(), color='red', linestyle='--', alpha=0.6, label=f"Avg {monthly['first_fix'].mean():.1f}%")
axes[1,0].legend(fontsize=8)

axes[1,1].bar(x, monthly['total_cost'] / 1_000, color=RED, edgecolor='white')
axes[1,1].set_title('Total Cost per Month (£k)')
axes[1,1].set_ylabel('£ (thousands)')
axes[1,1].set_xticks(xticks); axes[1,1].set_xticklabels(xlabels, rotation=45, ha='right', fontsize=7)
axes[1,1].yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f'£{x:,.0f}k'))

savefig('08_monthly_trends.png')

# ════════════════════════════════════════════════════════════════════════════════
# 10. TOP DISCIPLINES
# ════════════════════════════════════════════════════════════════════════════════
print("=" * 60)
print("10. TOP DISCIPLINES")
print("=" * 60)

disc_stats = df.groupby('Disc2Discipline').agg(
    tasks         = ('TaskNumber', 'count'),
    first_fix_pct = ('firstFix',  lambda x: (x == 'First Fix').mean() * 100),
    com_sla_pct   = ('comSla',    lambda x: x.str.contains('Pass|Within', na=False).mean() * 100),
    avg_tos_hr    = ('TOS(Hr)',   'mean'),
    total_cost    = ('costValue', 'sum')
).sort_values('tasks', ascending=False).head(15)

print(f"\n  {'Discipline':<45} {'Tasks':>7}  {'1st Fix':>8}  {'Comp SLA':>9}  {'Cost £':>12}")
print("  " + "-" * 90)
for disc, row in disc_stats.iterrows():
    print(f"  {disc:<45} {int(row['tasks']):>7,}  {row['first_fix_pct']:>7.1f}%  {row['com_sla_pct']:>8.1f}%  £{row['total_cost']:>10,.0f}")
print()

fig, axes = plt.subplots(1, 2, figsize=(16, 7))
fig.suptitle('Top 15 Disciplines by Task Volume', fontsize=14, fontweight='bold')

ds = disc_stats.sort_values('tasks')
axes[0].barh(ds.index, ds['tasks'], color=BLUE, edgecolor='white')
axes[0].set_title('Task Count')
axes[0].set_xlabel('Tasks')

ds2 = disc_stats.sort_values('total_cost')
axes[1].barh(ds2.index, ds2['total_cost'] / 1_000, color=ORANGE, edgecolor='white')
axes[1].set_title('Total Cost (£k)')
axes[1].set_xlabel('£ (thousands)')
axes[1].xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f'£{x:,.0f}k'))

savefig('09_top_disciplines.png')

# ════════════════════════════════════════════════════════════════════════════════
# 11. TIME ON SITE
# ════════════════════════════════════════════════════════════════════════════════
print("=" * 60)
print("11. TIME ON SITE")
print("=" * 60)

tos = df['TOS(Hr)'].dropna()
print(f"\n  Mean TOS (hrs)   : {tos.mean():.2f}")
print(f"  Median TOS (hrs) : {tos.median():.2f}")
print(f"  Max TOS (hrs)    : {tos.max():.2f}")
print(f"  Std Dev          : {tos.std():.2f}")

tos_disc = df.groupby('Disc2Discipline')['TOS(Hr)'].mean().sort_values(ascending=False).head(15)
print("\n  Avg TOS (hrs) by Discipline (Top 15):")
for disc, hr in tos_disc.items():
    bar = '█' * int(hr * 2)
    print(f"    {disc:<45} {hr:.2f}h  {bar}")
print()

fig, axes = plt.subplots(1, 2, figsize=(14, 6))
fig.suptitle('Time on Site Analysis', fontsize=14, fontweight='bold')

tos_clipped = tos.clip(upper=tos.quantile(0.99))
axes[0].hist(tos_clipped, bins=50, color=BLUE, edgecolor='white')
axes[0].set_title('Distribution of Time on Site (hrs, clipped at 99th pct)')
axes[0].set_xlabel('Hours')
axes[0].set_ylabel('Frequency')
axes[0].axvline(tos.mean(), color=RED, linestyle='--', label=f'Mean: {tos.mean():.2f}h')
axes[0].axvline(tos.median(), color=GREEN, linestyle='--', label=f'Median: {tos.median():.2f}h')
axes[0].legend()

td = tos_disc.sort_values()
axes[1].barh(td.index, td.values, color=ORANGE, edgecolor='white')
axes[1].set_title('Avg Time on Site by Discipline (Top 15)')
axes[1].set_xlabel('Hours')

savefig('10_time_on_site.png')

# ════════════════════════════════════════════════════════════════════════════════
# SUMMARY
# ════════════════════════════════════════════════════════════════════════════════
print("=" * 60)
print("ANALYSIS COMPLETE")
print("=" * 60)
print(f"\n  All charts saved to: {OUTDIR}")
print(f"\n  Key Metrics:")
print(f"    Total Tasks         : {total:,}")
print(f"    Completion Rate     : {completed/total*100:.1f}%")
print(f"    Attendance SLA Pass : {att_pass/att_total*100:.1f}%")
print(f"    Completion SLA Pass : {com_pass/com_total*100:.1f}%")
print(f"    First Fix Rate      : {ff_pass/ff_total*100:.1f}%")
print(f"    Recall Rate         : {recall/rec_total*100:.2f}%")
print(f"    Compliance Rate     : {comp_y/comp_total*100:.1f}%")
print(f"    Total Cost Value    : £{total_cost:,.2f}")
print()
