import pandas as pd
import numpy as np

def load_and_clean_all(data_dir='data/raw'):
    raw = {
        'learners': pd.read_csv(f'{data_dir}/learners.csv'),
        'instructors': pd.read_csv(f'{data_dir}/instructors.csv'),
        'courses': pd.read_csv(f'{data_dir}/courses.csv'),
        'marketing_campaigns': pd.read_csv(f'{data_dir}/marketing_campaigns.csv'),
        'enrollments': pd.read_csv(f'{data_dir}/enrollments.csv'),
        'payments': pd.read_csv(f'{data_dir}/payments.csv'),
        'learning_sessions': pd.read_csv(f'{data_dir}/learning_sessions.csv'),
        'course_reviews': pd.read_csv(f'{data_dir}/course_reviews.csv'),
        'support_tickets': pd.read_csv(f'{data_dir}/support_tickets.csv'),
    }

    audit = []
    def log(table, issue, count, action):
        audit.append({'Table': table, 'Issue': issue, 'Records_Affected': int(count), 'Remediation': action})

    # 1. LEARNERS
    lrn = raw['learners'].copy()
    log('learners', 'Duplicate learner_id rows', lrn.duplicated(subset='learner_id').sum(), 'Dropped exact duplicates')
    lrn = lrn.drop_duplicates(subset='learner_id', keep='first').copy()

    c_raw = lrn['city'].copy()
    lrn['city'] = lrn['city'].astype(str).str.strip().str.title().replace({'Bombay': 'Mumbai', 'Bangalore': 'Bengaluru'})
    log('learners', 'City casing, whitespace & legacy names (Bombay/Bangalore)', (c_raw != lrn['city']).sum(), 'Standardized city names')

    g_raw = lrn['gender'].copy()
    g_map = {'Male':'Male','male':'Male','MALE':'Male','M':'Male','Female':'Female','female':'Female','FEMALE':'Female','F':'Female','Other':'Other'}
    lrn['gender'] = lrn['gender'].map(g_map).fillna('Not Disclosed')
    log('learners', 'Gender casing/abbreviation variants & nulls', (g_raw.fillna('') != lrn['gender']).sum(), 'Standardized to 4 clean values')

    bad_age = (lrn['age'] < 15) | (lrn['age'] > 70)
    n_age = bad_age.sum() + lrn['age'].isna().sum()
    lrn.loc[bad_age, 'age'] = np.nan
    med_age = int(lrn['age'].median())
    lrn['age'] = lrn['age'].fillna(med_age).astype(int)
    log('learners', 'Impossible ages (<15 or >70) & nulls', n_age, f'Nullified outliers & imputed median ({med_age})')

    d_iso = pd.to_datetime(lrn['signup_date'], format='%Y-%m-%d', errors='coerce')
    n_alt = d_iso.isna().sum()
    d_iso.loc[d_iso.isna()] = pd.to_datetime(lrn.loc[d_iso.isna(), 'signup_date'], format='%d-%m-%Y', errors='coerce')
    lrn['signup_date'] = d_iso
    log('learners', 'Mixed signup_date formats (DD-MM-YYYY vs YYYY-MM-DD)', n_alt, 'Unified to ISO datetime')

    log('learners', 'Missing acquisition_channel', lrn['acquisition_channel'].isna().sum(), 'Imputed as Unknown')
    lrn['acquisition_channel'] = lrn['acquisition_channel'].fillna('Unknown')

    # 2. INSTRUCTORS
    ins = raw['instructors'].copy()
    bad_exp = ins['years_experience'] < 0
    log('instructors', 'Negative years_experience', bad_exp.sum(), 'Imputed with valid median experience')
    ins.loc[bad_exp, 'years_experience'] = int(ins.loc[~bad_exp, 'years_experience'].median())

    bad_rat = (ins['rating'] <= 0) | (ins['rating'] > 5)
    log('instructors', 'Out-of-range ratings (0.0 or >5.0)', bad_rat.sum(), 'Imputed with valid median rating')
    ins.loc[bad_rat, 'rating'] = round(ins.loc[~bad_rat, 'rating'].median(), 1)

    log('instructors', 'Missing revenue_share_pct', ins['revenue_share_pct'].isna().sum(), 'Imputed with employment_type median')
    ins['revenue_share_pct'] = ins.groupby('employment_type')['revenue_share_pct'].transform(lambda s: s.fillna(s.median()))
    ins['joined_date'] = pd.to_datetime(ins['joined_date'])

    # 3. COURSES
    crs = raw['courses'].copy()
    cat_map = {'Data and Analytics': 'Data & Analytics', 'AI & ML': 'AI & Machine Learning', 'cloud devops': 'Cloud & DevOps'}
    log('courses', 'Non-standard category names', crs['category'].isin(cat_map).sum(), 'Mapped to 10 canonical categories')
    crs['category'] = crs['category'].replace(cat_map)

    log('courses', 'Missing level (4) & language (5)', crs['level'].isna().sum() + crs['language'].isna().sum(), 'Imputed with modal values')
    crs['level'] = crs['level'].fillna('Intermediate')
    crs['language'] = crs['language'].fillna('English')

    bad_p = crs['list_price'] <= 0
    enr_pmap = raw['enrollments'].groupby('course_id')['list_price'].median()
    for idx in crs[bad_p].index:
        cid = crs.loc[idx, 'course_id']
        crs.loc[idx, 'list_price'] = int(enr_pmap[cid]) if (cid in enr_pmap.index and enr_pmap[cid] > 0) else int(crs.loc[~bad_p, 'list_price'].median())
    log('courses', 'Zero or negative list_price', bad_p.sum(), 'Backfilled from valid transaction prices')

    bad_d = crs['duration_hours'] <= 0
    log('courses', 'Zero duration_hours', bad_d.sum(), 'Imputed with median duration')
    crs.loc[bad_d, 'duration_hours'] = int(crs.loc[~bad_d, 'duration_hours'].median())
    crs['launch_date'] = pd.to_datetime(crs['launch_date'])
    crs['last_updated_date'] = pd.to_datetime(crs['last_updated_date'])

    # 4. MARKETING CAMPAIGNS
    mkt = raw['marketing_campaigns'].copy()
    mc_raw = mkt['city'].copy()
    mkt['city'] = mkt['city'].replace({'PAN-INDIA':'Pan-India','All India':'Pan-India','Pan India':'Pan-India'})
    log('marketing_campaigns', 'Inconsistent Pan-India city labels', (mc_raw != mkt['city']).sum(), 'Standardized to Pan-India')

    mkt['start_date'] = pd.to_datetime(mkt['start_date'])
    mkt['end_date'] = pd.to_datetime(mkt['end_date'])
    swapped = mkt['end_date'] < mkt['start_date']
    log('marketing_campaigns', 'end_date earlier than start_date', swapped.sum(), 'Swapped start_date and end_date')
    mkt.loc[swapped, ['start_date', 'end_date']] = mkt.loc[swapped, ['end_date', 'start_date']].values

    bad_clk = mkt['clicks'] > mkt['impressions']
    log('marketing_campaigns', 'clicks > impressions (CTR > 100%)', bad_clk.sum(), 'Set invalid CTR to NaN & flagged')
    mkt['target_segment'] = mkt['target_segment'].fillna('All Learners')
    log('marketing_campaigns', 'Zero budget (5), null impressions (4), null roi_pct (5)', (mkt['budget']<=0).sum() + mkt['impressions'].isna().sum() + mkt['roi_pct'].isna().sum(), 'Recomputed clean ROI where budget > 0')
    mkt['clean_roi_pct'] = np.where(mkt['budget'] > 0, (mkt['revenue_attributed'] - mkt['budget']) / mkt['budget'] * 100, np.nan)
    mkt['valid_ctr_pct'] = np.where((mkt['impressions'].notna()) & (mkt['impressions'] > 0) & (mkt['clicks'] <= mkt['impressions']), mkt['clicks'] / mkt['impressions'] * 100, np.nan)

    # 5. ENROLLMENTS
    enr = raw['enrollments'].copy()
    n_ed = enr.duplicated().sum()
    enr = enr.drop_duplicates().copy()
    n_id = enr.duplicated(subset='enrollment_id').sum()
    enr = enr.sort_values(['enrollment_id', 'progress_pct'], ascending=[True, False]).drop_duplicates(subset='enrollment_id', keep='first').copy()
    log('enrollments', 'Duplicate rows (exact + stale progress snapshots)', n_ed + n_id, 'Deduplicated keeping highest progress')

    es_raw = enr['enrollment_status'].copy()
    es_map = {'Dropped':'Dropped','dropped':'Dropped','Completed':'Completed','COMPLETED':'Completed','completed':'Completed',
              'In Progress':'In Progress','In progress':'In Progress','in_progress':'In Progress','Payment Failed':'Payment Failed','Refunded':'Refunded'}
    enr['enrollment_status'] = enr['enrollment_status'].map(es_map)
    log('enrollments', 'Inconsistent enrollment_status casing', (es_raw != enr['enrollment_status']).sum(), 'Standardized to 5 statuses')

    o_lrn = ~enr['learner_id'].isin(lrn['learner_id'])
    o_crs = ~enr['course_id'].isin(crs['course_id'])
    o_cmp = enr['campaign_id'].notna() & (~enr['campaign_id'].isin(mkt['campaign_id']))
    log('enrollments', 'Orphan FKs (40 learner, 15 course, 12 campaign)', o_lrn.sum()+o_crs.sum()+o_cmp.sum(), 'Flagged orphan IDs; nullified CMP999')
    enr['is_orphan_learner'] = o_lrn
    enr['is_orphan_course'] = o_crs
    enr.loc[o_cmp, 'campaign_id'] = np.nan

    bad_disc = (enr['discount_pct'] < 0) | (enr['discount_pct'] > 100)
    log('enrollments', 'Invalid discount_pct (<0% or >100%)', bad_disc.sum(), 'Recalculated from discount_amount / list_price')
    enr.loc[bad_disc, 'discount_pct'] = np.round(enr.loc[bad_disc, 'discount_amount'] / enr.loc[bad_disc, 'list_price'] * 100).astype(int)

    exp_pay = np.round(enr['net_price'] + enr['gst_amount'], 2)
    bad_pay = (enr['amount_payable'] - exp_pay).abs() > 1
    log('enrollments', 'amount_payable != net_price + gst_amount', bad_pay.sum(), 'Recalculated amount_payable')
    enr.loc[bad_pay, 'amount_payable'] = exp_pay[bad_pay]

    bad_pr = (enr['progress_pct'] < 0) | (enr['progress_pct'] > 100)
    log('enrollments', 'Out-of-bounds progress_pct (<0% or >100%)', bad_pr.sum(), 'Clipped to [0, 100]')
    enr['progress_pct'] = enr['progress_pct'].clip(0, 100)
    enr.loc[enr['enrollment_status'] == 'Completed', 'progress_pct'] = 100.0
    enr.loc[enr['enrollment_status'] == 'Payment Failed', 'progress_pct'] = 0.0

    enr['enrollment_datetime'] = pd.to_datetime(enr['enrollment_datetime'])
    enr['completion_date'] = pd.to_datetime(enr['completion_date'], errors='coerce')
    enr['last_active_date'] = pd.to_datetime(enr['last_active_date'], errors='coerce')
    bad_cd = enr['completion_date'] < enr['enrollment_datetime'].dt.normalize()
    log('enrollments', 'completion_date earlier than enrollment_datetime', bad_cd.sum(), 'Set impossible completion_date to NaT')
    enr.loc[bad_cd, 'completion_date'] = pd.NaT

    # 6. PAYMENTS
    pay = raw['payments'].copy()
    log('payments', 'Duplicate payment_id rows', pay.duplicated(subset='payment_id').sum(), 'Dropped exact duplicates')
    pay = pay.drop_duplicates(subset='payment_id', keep='first').copy()

    pm_raw = pay['payment_method'].copy()
    pm_map = {'upi':'UPI','debit card':'Debit Card','credit card':'Credit Card','net banking':'Net Banking','wallet':'Wallet','emi':'EMI','nan':'Unknown','n/a':'Unknown'}
    pay['payment_method'] = pay['payment_method'].astype(str).str.strip().str.lower().map(pm_map).fillna('Unknown')
    log('payments', 'Payment method variants (24) & nulls', (pm_raw.fillna('') != pay['payment_method']).sum(), 'Standardized to 6 methods + Unknown')

    ps_raw = pay['payment_status'].copy()
    pay['payment_status'] = pay['payment_status'].str.strip().str.title()
    log('payments', 'Payment status casing variants', (ps_raw != pay['payment_status']).sum(), 'Standardized to Success/Failed/Refunded')

    o_pay = ~pay['enrollment_id'].isin(enr['enrollment_id'])
    log('payments', 'Orphan enrollment_id in payments', o_pay.sum(), 'Flagged 20 orphan payment records')
    pay['is_orphan_enrollment'] = o_pay

    over_ref = pay['refund_amount'] > pay['payment_amount']
    log('payments', 'Over-refunds (refund_amount > payment_amount)', over_ref.sum(), 'Capped at payment_amount & flagged')
    pay['over_refund_leakage_inr'] = np.where(over_ref, pay['refund_amount'] - pay['payment_amount'], 0.0)
    pay.loc[over_ref, 'refund_amount'] = pay.loc[over_ref, 'payment_amount']
    pay['payment_datetime'] = pd.to_datetime(pay['payment_datetime'])
    pay['refund_date'] = pd.to_datetime(pay['refund_date'], errors='coerce')

    # 7. LEARNING SESSIONS
    ses = raw['learning_sessions'].copy()
    log('learning_sessions', 'Duplicate session_id rows', ses.duplicated(subset='session_id').sum(), 'Dropped exact duplicates')
    ses = ses.drop_duplicates(subset='session_id', keep='first').copy()

    neg_d = ses['duration_min'] < 0
    hi_d = ses['duration_min'] > 300
    log('learning_sessions', 'Invalid duration_min (negative or >300 min)', neg_d.sum() + hi_d.sum(), 'Replaced negative w/ median; capped >300')
    ses.loc[neg_d, 'duration_min'] = int(ses.loc[~neg_d & ~hi_d, 'duration_min'].median())
    ses['duration_min'] = ses['duration_min'].clip(upper=300)

    neg_l = ses['lessons_completed'] < 0
    log('learning_sessions', 'Negative lessons_completed', neg_l.sum(), 'Floored at 0')
    ses.loc[neg_l, 'lessons_completed'] = 0

    hi_q = ses['quiz_score_pct'] > 100
    log('learning_sessions', 'quiz_score_pct > 100%', hi_q.sum(), 'Capped at 100%')
    ses['quiz_score_pct'] = ses['quiz_score_pct'].clip(upper=100.0)

    log('learning_sessions', 'Missing device_type', ses['device_type'].isna().sum(), 'Imputed as Unknown')
    ses['device_type'] = ses['device_type'].fillna('Unknown')
    ses['session_datetime'] = pd.to_datetime(ses['session_datetime'])

    # 8. COURSE REVIEWS
    rev = raw['course_reviews'].copy()
    log('course_reviews', 'Duplicate review_id rows', rev.duplicated(subset='review_id').sum(), 'Dropped exact duplicates')
    rev = rev.drop_duplicates(subset='review_id', keep='first').copy()

    bad_r = (rev['rating'] < 1) | (rev['rating'] > 5)
    bad_ir = (rev['instructor_rating'] < 1) | (rev['instructor_rating'] > 5)
    log('course_reviews', 'Out-of-range rating & instructor_rating', bad_r.sum() + bad_ir.sum(), 'Nullified invalid scores outside [1, 5]')
    rev.loc[bad_r, 'rating'] = np.nan
    rev.loc[bad_ir, 'instructor_rating'] = np.nan
    rev['review_date'] = pd.to_datetime(rev['review_date'])

    # 9. SUPPORT TICKETS
    tkt = raw['support_tickets'].copy()
    log('support_tickets', 'Duplicate ticket_id rows', tkt.duplicated(subset='ticket_id').sum(), 'Dropped exact duplicates')
    tkt = tkt.drop_duplicates(subset='ticket_id', keep='first').copy()

    pr_raw = tkt['priority'].copy()
    st_raw = tkt['status'].copy()
    tkt['priority'] = tkt['priority'].str.strip().str.title()
    tkt['status'] = tkt['status'].str.strip().str.title()
    log('support_tickets', 'Inconsistent priority & status casing', (pr_raw != tkt['priority']).sum() + (st_raw != tkt['status']).sum(), 'Standardized casing')

    bad_res = tkt['resolution_hours'] < 0
    log('support_tickets', 'Negative resolution_hours', bad_res.sum(), 'Set impossible negative times to NaN')
    tkt.loc[bad_res, 'resolution_hours'] = np.nan

    bad_csat = (tkt['csat_score'] < 1) | (tkt['csat_score'] > 5)
    log('support_tickets', 'Out-of-range csat_score', bad_csat.sum(), 'Nullified invalid scores outside [1, 5]')
    tkt.loc[bad_csat, 'csat_score'] = np.nan
    tkt['created_datetime'] = pd.to_datetime(tkt['created_datetime'])

    return {
        'learners': lrn, 'instructors': ins, 'courses': crs,
        'marketing_campaigns': mkt, 'enrollments': enr, 'payments': pay,
        'learning_sessions': ses, 'course_reviews': rev, 'support_tickets': tkt,
        'audit_log': pd.DataFrame(audit)
    }
