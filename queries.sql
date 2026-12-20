-- ======================================================================
-- Analytical Queries (bluestock_mf.db)
-- ======================================================================

-- q1_top5_funds_by_aum
SELECT fund_house, scheme_name, aum_crore, expense_ratio_pct, risk_grade
FROM fact_performance
ORDER BY aum_crore DESC
LIMIT 5;

-- q2_avg_nav_per_month
SELECT strftime('%Y-%m', f.date_key) AS year_month,
       ROUND(AVG(f.nav), 4) AS avg_nav,
       COUNT(*) AS fund_count
FROM fact_nav f
GROUP BY year_month
ORDER BY year_month;

-- q3_sip_yoy_growth
SELECT month,
       sip_inflow_crore,
       yoy_growth_pct
FROM (
    SELECT month, sip_inflow_crore, yoy_growth_pct,
           ROW_NUMBER() OVER (PARTITION BY substr(month,1,4) ORDER BY month) AS rn
    FROM monthly_sip_inflows
)
WHERE rn = 1
ORDER BY month;

-- q4_transactions_by_state
SELECT state, city_tier, COUNT(*) AS tx_count, SUM(amount_inr) AS total_amount_inr
FROM fact_transactions
GROUP BY state, city_tier
ORDER BY total_amount_inr DESC;

-- q5_low_expense_funds
SELECT scheme_name, fund_house, category, expense_ratio_pct
FROM fact_performance
WHERE expense_ratio_pct < 1.0
ORDER BY expense_ratio_pct;

-- q6_top_fund_houses_by_aum
SELECT fund_house, SUM(aum_crore) AS total_aum_crore, COUNT(*) AS num_schemes
FROM fact_performance
GROUP BY fund_house
ORDER BY total_aum_crore DESC;

-- q7_funds_with_high_sharpe
SELECT scheme_name, fund_house, sharpe_ratio, sortino_ratio, return_3yr_pct
FROM fact_performance
WHERE sharpe_ratio > 1.0
ORDER BY sharpe_ratio DESC;

-- q8_monthly_sip_inflow_trend
SELECT month, sip_inflow_crore, active_sip_accounts_crore
FROM monthly_sip_inflows
ORDER BY month;

-- q9_transactions_by_type
SELECT transaction_type, COUNT(*) AS tx_count, SUM(amount_inr) AS total_amount_inr
FROM fact_transactions
GROUP BY transaction_type
ORDER BY total_amount_inr DESC;

-- q10_nav_volatility_by_fund
SELECT f.amfi_code, d.scheme_name,
       ROUND(MIN(f.nav), 4) AS min_nav,
       ROUND(MAX(f.nav), 4) AS max_nav,
       ROUND(MAX(f.nav) - MIN(f.nav), 4) AS nav_range
FROM fact_nav f
JOIN dim_fund d ON f.amfi_code = d.amfi_code
GROUP BY f.amfi_code, d.scheme_name
ORDER BY nav_range DESC
LIMIT 10;

