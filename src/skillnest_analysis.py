"""
SkillNest Learning — End-to-End EdTech Data Analytics & Gen AI Pipeline
Run from repository root:
    python src/skillnest_analysis.py
"""
import os
import sys
import json
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from skillnest_etl import load_and_clean_all

OUT_DIR = 'outputs'
CHART_DIR = os.path.join(OUT_DIR, 'charts')
os.makedirs(CHART_DIR, exist_ok=True)

NAVY = '#1B365D'
TEAL = '#008080'
CORAL = '#D9534F'
AMBER = '#E69F00'
SLATE = '#64748B'

plt.rcParams.update({
    'font.family': 'DejaVu Sans',
    'axes.edgecolor': '#CBD5E1',
    'axes.linewidth': 0.8,
    'axes.facecolor': 'white',
    'figure.facecolor': 'white',
    'grid.color': '#E2E8F0',
    'grid.linestyle': '--',
    'grid.linewidth': 0.6,
})


def main():
    raw_dir = os.path.join('data', 'raw')
    data = load_and_clean_all(raw_dir)
    enr = data['enrollments']
    pay = data['payments']
    crs = data['courses']
    lrn = data['learners']
    ins = data['instructors']
    mkt = data['marketing_campaigns']
    ses = data['learning_sessions']
    rev = data['course_reviews']
    tkt = data['support_tickets']
    audit = data['audit_log']

    audit.to_csv(os.path.join(OUT_DIR, 'data_quality_audit_log.csv'), index=False)

    master = (enr
        .merge(crs[['course_id', 'course_title', 'category', 'level', 'course_format',
                    'instructor_id', 'duration_hours', 'language', 'has_certificate',
                    'has_projects', 'last_updated_date']], on='course_id', how='left')
        .merge(lrn[['learner_id', 'city', 'state', 'age', 'gender', 'learner_type',
                    'prior_experience', 'device_type', 'acquisition_channel']], on='learner_id', how='left')
        .merge(pay[['enrollment_id', 'payment_method', 'payment_status', 'payment_amount',
                    'emi_months', 'gateway_fee', 'refund_amount', 'refund_reason',
                    'over_refund_leakage_inr']], on='enrollment_id', how='left')
        .merge(ins[['instructor_id', 'instructor_name', 'employment_type',
                    'revenue_share_pct', 'rating']].rename(columns={'rating': 'instructor_profile_rating'}),
               on='instructor_id', how='left')
    )
    master['year'] = master['enrollment_datetime'].dt.year
    master['ym'] = master['enrollment_datetime'].dt.to_period('M').astype(str)

    retained = master[master['enrollment_status'].isin(['Completed', 'Dropped', 'In Progress'])].copy()
    mature = master[master['enrollment_status'].isin(['Completed', 'Dropped'])].copy()
    paid_all = master[master['enrollment_status'].isin(['Completed', 'Dropped', 'In Progress', 'Refunded'])].copy()

    tables = ['learners', 'instructors', 'courses', 'marketing_campaigns',
              'enrollments', 'payments', 'learning_sessions', 'course_reviews', 'support_tickets']
    total_raw_rows = sum(pd.read_csv(os.path.join(raw_dir, f'{t}.csv')).shape[0] for t in tables)

    gross_collected = pay.loc[pay['payment_status'].isin(['Success', 'Refunded']), 'payment_amount'].sum()
    total_refunds = pay.loc[pay['payment_status'] == 'Refunded', 'refund_amount'].sum()
    over_refund_leak = pay['over_refund_leakage_inr'].sum()
    gw_fees = pay.loc[pay['payment_status'].isin(['Success', 'Refunded']), 'gateway_fee'].sum()
    net_rev = retained['net_price'].sum()
    rev_2024 = retained.loc[retained['year'] == 2024, 'net_price'].sum()
    rev_2025 = retained.loc[retained['year'] == 2025, 'net_price'].sum()
    yoy_growth = (rev_2025 - rev_2024) / rev_2024 * 100
    inst_payout = (retained['net_price'] * retained['revenue_share_pct'].fillna(35) / 100).sum()
    mkt_spend = mkt['budget'].sum()
    mkt_rev = mkt['revenue_attributed'].sum()
    contrib_margin = net_rev - inst_payout - gw_fees - mkt_spend
    mature_comp_rate = (mature['enrollment_status'] == 'Completed').mean() * 100
    refund_rate = (enr['enrollment_status'] == 'Refunded').sum() / len(paid_all) * 100

    # --- Chart 1: Monthly Net Revenue ---
    monthly = retained.groupby('ym')['net_price'].sum() / 1e5
    fig, ax = plt.subplots(figsize=(10.5, 4.8))
    x = np.arange(len(monthly))
    ax.plot(x, monthly.values, color=NAVY, linewidth=2.4, marker='o', markersize=5)
    ax.fill_between(x, monthly.values, color=TEAL, alpha=0.10)
    ax.axvline(11.5, color=SLATE, linestyle='--', linewidth=1, alpha=0.8)
    ax.text(11.5, monthly.max() * 1.03, '  2025 ->', fontsize=9, fontweight='bold', color=SLATE, va='bottom')
    ax.text(11.5, monthly.max() * 1.03, '<- 2024  ', fontsize=9, fontweight='bold', color=SLATE, ha='right', va='bottom')
    peak_idx = int(np.argmax(monthly.values))
    ax.scatter([peak_idx], [monthly.values[peak_idx]], color=CORAL, s=60, zorder=5)
    ax.annotate(f"Peak: ₹{monthly.values[peak_idx]:.1f}L\n({monthly.index[peak_idx]})",
                xy=(peak_idx, monthly.values[peak_idx]),
                xytext=(peak_idx - 4.0, monthly.values[peak_idx] - 7),
                fontsize=8.5, fontweight='bold', color=CORAL,
                arrowprops=dict(arrowstyle='->', color=CORAL, lw=1.2))
    ax.set_xticks(x[::2])
    ax.set_xticklabels(monthly.index[::2], rotation=35, ha='right', fontsize=8.5)
    ax.set_ylabel('Net Revenue (₹ Lakhs)', fontsize=10, fontweight='bold')
    ax.set_title(f'SkillNest Monthly Net Revenue (2024–2025) | YoY Growth: +{yoy_growth:.1f}%',
                 fontsize=12, fontweight='bold', color=NAVY, pad=14)
    ax.set_ylim(0, monthly.max() * 1.18)
    ax.grid(axis='y', alpha=0.7)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    plt.tight_layout()
    plt.savefig(os.path.join(CHART_DIR, '01_monthly_net_revenue.png'), dpi=160)
    plt.close()

    # --- Chart 2: Category Net Revenue vs Mature Completion Rate ---
    cat_rev = retained.groupby('category')['net_price'].sum() / 1e5
    cat_comp = mature.groupby('category')['enrollment_status'].apply(lambda s: (s == 'Completed').mean() * 100)
    cat_df = pd.DataFrame({'net_rev_lakh': cat_rev, 'comp_pct': cat_comp}).sort_values('net_rev_lakh', ascending=True)

    fig, ax1 = plt.subplots(figsize=(10.5, 5.4))
    y = np.arange(len(cat_df))
    bars = ax1.barh(y, cat_df['net_rev_lakh'], color=NAVY, alpha=0.9, height=0.62, label='Net Revenue (₹ Lakhs)')
    for bar, val in zip(bars, cat_df['net_rev_lakh']):
        ax1.text(val + 3, bar.get_y() + bar.get_height()/2, f'₹{val:.1f}L',
                 va='center', fontsize=8.3, color=NAVY, fontweight='bold')
    ax1.set_yticks(y)
    ax1.set_yticklabels(cat_df.index, fontsize=9)
    ax1.set_xlabel('Net Revenue (₹ Lakhs)', fontsize=10, fontweight='bold', color=NAVY)
    ax1.set_xlim(0, cat_df['net_rev_lakh'].max() * 1.18)
    ax1.grid(axis='x', alpha=0.5)
    ax1.spines['top'].set_visible(False)

    ax2 = ax1.twiny()
    ax2.plot(cat_df['comp_pct'], y, color=CORAL, marker='D', markersize=6,
             linewidth=1.6, linestyle='--', label='Mature Completion Rate (%)')
    ax2.set_xlabel('Mature Completion Rate (%)', fontsize=10, fontweight='bold', color=CORAL)
    ax2.set_xlim(22, 42)
    ax2.spines['top'].set_color(CORAL)
    ax2.tick_params(axis='x', colors=CORAL)
    ax1.set_title('Course Category Performance: Net Revenue vs Mature Completion Rate',
                  fontsize=12, fontweight='bold', color=NAVY, pad=26)
    l1, lb1 = ax1.get_legend_handles_labels()
    l2, lb2 = ax2.get_legend_handles_labels()
    ax1.legend(l1 + l2, lb1 + lb2, loc='lower right', frameon=True, fontsize=8.5)
    plt.tight_layout()
    plt.savefig(os.path.join(CHART_DIR, '02_category_revenue_completion.png'), dpi=160)
    plt.close()

    # --- Chart 3: Marketing Channel Blended ROI ---
    mkt_ch = mkt.groupby('channel').agg(budget=('budget', 'sum'), rev=('revenue_attributed', 'sum'))
    mkt_ch['roi_pct'] = (mkt_ch['rev'] - mkt_ch['budget']) / mkt_ch['budget'] * 100
    mkt_ch = mkt_ch.sort_values('roi_pct', ascending=True)

    fig, ax = plt.subplots(figsize=(10, 5.0))
    colors_roi = [CORAL if v < 0 else (AMBER if v < 120 else TEAL) for v in mkt_ch['roi_pct']]
    bars = ax.barh(mkt_ch.index, mkt_ch['roi_pct'], color=colors_roi, height=0.62)
    ax.axvline(0, color='#0F172A', linewidth=1)
    for bar, val in zip(bars, mkt_ch['roi_pct']):
        offset = 8 if val >= 0 else -8
        ha = 'left' if val >= 0 else 'right'
        ax.text(val + offset, bar.get_y() + bar.get_height()/2, f'{val:+.1f}%',
                va='center', ha=ha, fontsize=8.5, fontweight='bold', color='#1E293B')
    ax.set_xlabel('Blended ROI (%)', fontsize=10, fontweight='bold')
    ax.set_title('Marketing Channel Blended ROI (%) — 400 Campaigns (2024–2025)',
                 fontsize=12, fontweight='bold', color=NAVY, pad=12)
    ax.set_xlim(-105, mkt_ch['roi_pct'].max() * 1.18)
    ax.grid(axis='x', alpha=0.6)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    plt.tight_layout()
    plt.savefig(os.path.join(CHART_DIR, '03_marketing_roi_by_channel.png'), dpi=160)
    plt.close()

    # --- Chart 4: Payment Method Failure Rate & Lost Gross Order Value ---
    pm_fail = pay.groupby('payment_method').agg(
        txns=('payment_id', 'count'),
        fail_rate=('payment_status', lambda s: (s == 'Failed').mean() * 100),
        lost_lakh=('payment_amount', lambda s: s[pay.loc[s.index, 'payment_status'] == 'Failed'].sum() / 1e5)
    ).sort_values('fail_rate', ascending=False)

    fig, ax1 = plt.subplots(figsize=(9.5, 4.8))
    x = np.arange(len(pm_fail))
    bar_colors = [CORAL if v > 8 else (AMBER if v > 5.5 else TEAL) for v in pm_fail['fail_rate']]
    bars = ax1.bar(x, pm_fail['fail_rate'], width=0.55, color=bar_colors)
    for b, fr, ll in zip(bars, pm_fail['fail_rate'], pm_fail['lost_lakh']):
        ax1.text(b.get_x() + b.get_width()/2, fr + 0.35, f'{fr:.2f}%\n(₹{ll:.1f}L)',
                 ha='center', va='bottom', fontsize=8, fontweight='bold', color='#1E293B')
    ax1.set_xticks(x)
    ax1.set_xticklabels(pm_fail.index, fontsize=9, rotation=15)
    ax1.set_ylabel('Checkout Failure Rate (%)', fontsize=10, fontweight='bold')
    ax1.set_ylim(0, pm_fail['fail_rate'].max() * 1.28)
    ax1.set_title(f"Payment Method Failure Rate & Lost Order Value (Total Failed: ₹{pm_fail['lost_lakh'].sum():.2f}L)",
                  fontsize=11.5, fontweight='bold', color=NAVY, pad=12)
    ax1.grid(axis='y', alpha=0.6)
    ax1.spines['top'].set_visible(False)
    ax1.spines['right'].set_visible(False)
    plt.tight_layout()
    plt.savefig(os.path.join(CHART_DIR, '04_payment_failure_rates.png'), dpi=160)
    plt.close()

    # --- Chart 5: NLP Complaint Themes ---
    texts = rev['review_text'].dropna().astype(str).str.lower()
    complaint_patterns = {
        'Instructor Pacing / Clarity': r'assumes too much prior knowledge|explanations were confusing|rushes through topics|monotone and hard to follow|samajh nahi',
        'Outdated Content & Old Tools': r"outdated|years ago|old versions|needs an urgent update|content purana|screenshots don't match",
        'Weak Projects / Missing Feedback': r'assignments were repetitive|feedback was missing|projects were too basic|no real datasets|not enough practical exercises|mostly theory',
        'Overpriced / Low Value for Money': r'not worth the money|overpriced for what|pricing is high|waste of money|value nahi mila|free videos online',
        'Video Playback / Tech Glitches': r'video playback is very poor|lectures stop midway|baar baar buffer|app crashes|playback issues|audio quality',
        'Low Certificate Recognition': r'certificate did not carry much weight|certificate has no value',
        'Slow Doubt Resolution': r'doubt clear karne|doubts took|no mentor response|support was slow|unanswered doubts'
    }
    themes = pd.Series({k: int(texts.str.contains(v, regex=True).sum()) for k, v in complaint_patterns.items()}).sort_values(ascending=True)

    fig, ax = plt.subplots(figsize=(9.8, 4.6))
    bars = ax.barh(themes.index, themes.values, color=NAVY, height=0.6)
    for bar, val in zip(bars, themes.values):
        ax.text(val + 25, bar.get_y() + bar.get_height()/2,
                f'{val:,} ({val/len(texts)*100:.1f}%)', va='center', fontsize=8.5, fontweight='bold', color='#1E293B')
    ax.set_xlabel('Number of Mentions (Across Non-Empty Reviews)', fontsize=9.5, fontweight='bold')
    ax.set_title('Verified Negative Complaint Themes — English & Hinglish NLP Mining',
                 fontsize=11.5, fontweight='bold', color=NAVY, pad=12)
    ax.set_xlim(0, themes.max() * 1.24)
    ax.grid(axis='x', alpha=0.6)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    plt.tight_layout()
    plt.savefig(os.path.join(CHART_DIR, '05_nlp_complaint_themes.png'), dpi=160)
    plt.close()

    # --- Chart 6: Support Ticket Impact on Refund & Completion ---
    paid_enr = paid_all.copy()
    paid_enr['has_ticket'] = paid_enr['enrollment_id'].isin(tkt['enrollment_id'].dropna())
    tkt_imp = paid_enr.groupby('has_ticket').agg(
        refund_pct=('enrollment_status', lambda s: (s == 'Refunded').mean() * 100),
        comp_pct=('enrollment_status', lambda s: (s == 'Completed').mean() * 100),
        n=('enrollment_id', 'count')
    )
    labels = [
        f"No Support Ticket\n(n={tkt_imp.loc[False, 'n']:,})",
        f"Raised Support Ticket\n(n={tkt_imp.loc[True, 'n']:,})"
    ]
    x = np.arange(2)
    w = 0.34
    fig, ax = plt.subplots(figsize=(8.2, 4.6))
    b1 = ax.bar(x - w/2, [tkt_imp.loc[False, 'refund_pct'], tkt_imp.loc[True, 'refund_pct']], w, color=CORAL, label='Refund Rate (%)')
    b2 = ax.bar(x + w/2, [tkt_imp.loc[False, 'comp_pct'], tkt_imp.loc[True, 'comp_pct']], w, color=TEAL, label='Completion Rate (%)')
    for bar_set in (b1, b2):
        for bar in bar_set:
            val = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2, val + 0.6, f'{val:.2f}%', ha='center', fontsize=9, fontweight='bold')
    mult = tkt_imp.loc[True, 'refund_pct'] / tkt_imp.loc[False, 'refund_pct']
    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=9.5, fontweight='bold')
    ax.set_ylabel('Rate (%)', fontsize=10, fontweight='bold')
    ax.set_ylim(0, 36)
    ax.set_title(f'Support Ticket Impact: {mult:.1f}x Higher Refund Rate on Ticketed Enrollments',
                 fontsize=11.5, fontweight='bold', color=NAVY, pad=12)
    ax.legend(frameon=True, fontsize=9)
    ax.grid(axis='y', alpha=0.6)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    plt.tight_layout()
    plt.savefig(os.path.join(CHART_DIR, '06_support_ticket_refund_impact.png'), dpi=160)
    plt.close()

    # Export summary tables
    summary = {
        'raw_total_rows': int(total_raw_rows),
        'anomalies_fixed_categories': int(len(audit)),
        'records_remediated': int(audit['Records_Affected'].sum()),
        'cleaned_enrollments': int(len(enr)),
        'gross_collected_cr': round(gross_collected / 1e7, 2),
        'total_refunds_lakh': round(total_refunds / 1e5, 2),
        'over_refund_leakage_inr': round(over_refund_leak, 2),
        'net_rev_cr': round(net_rev / 1e7, 2),
        'rev_2024_cr': round(rev_2024 / 1e7, 2),
        'rev_2025_cr': round(rev_2025 / 1e7, 2),
        'yoy_growth_pct': round(yoy_growth, 1),
        'inst_payout_cr': round(inst_payout / 1e7, 2),
        'mkt_spend_cr': round(mkt_spend / 1e7, 2),
        'mkt_rev_cr': round(mkt_rev / 1e7, 2),
        'gw_fees_lakh': round(gw_fees / 1e5, 2),
        'contribution_margin_cr': round(contrib_margin / 1e7, 2),
        'contribution_margin_pct': round(contrib_margin / net_rev * 100, 1),
        'mature_completion_rate_pct': round(mature_comp_rate, 2),
        'refund_rate_pct': round(refund_rate, 2),
        'refund_multiplier': round(mult, 1),
        'blended_roas': round(mkt_rev / mkt_spend, 2),
        'neg_roi_campaigns': int((mkt['clean_roi_pct'] < 0).sum()),
        'wasted_budget_lakh': round(mkt.loc[mkt['clean_roi_pct'] < 0, 'budget'].sum() / 1e5, 2),
        'failed_checkout_lakh': round(pm_fail['lost_lakh'].sum(), 2),
        'non_empty_reviews': int(len(texts)),
    }
    with open(os.path.join(OUT_DIR, 'kpi_summary.json'), 'w') as f:
        json.dump(summary, f, indent=2)

    print("SUCCESS — SkillNest analysis & charts generated.")
    print(json.dumps(summary, indent=2))


if __name__ == '__main__':
    main()
