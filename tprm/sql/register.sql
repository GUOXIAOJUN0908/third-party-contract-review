-- Third-party register: one row per agreement, built from the fields the model extracted and the supplier tiers.
CREATE VIEW register AS
SELECT f.contract_id, f.supplier, f.supplier_group, t.service, t.criticality, f.annual_fee_sgd, f.start_date,
       f.expiry_date, f.hosting_provider,
       CAST(julianday(f.expiry_date) - julianday((SELECT as_of FROM settings)) AS INTEGER) AS days_to_expiry,
       (SELECT COUNT(*) FROM findings c WHERE c.contract_id = f.contract_id AND c.status <> 'met') AS gaps,
       (SELECT COUNT(*) FROM findings c WHERE c.contract_id = f.contract_id AND c.status = 'missing') AS missing
FROM fields f JOIN tiers t USING (contract_id);

-- Gaps by requirement, all agreements and high-criticality ones.
CREATE VIEW gaps_by_requirement AS
SELECT c.requirement,
       SUM(c.status = 'partial') AS partial, SUM(c.status = 'missing') AS missing, SUM(c.status <> 'met') AS gaps,
       SUM(c.status <> 'met' AND r.criticality = 'high') AS high_criticality_gaps
FROM findings c JOIN register r USING (contract_id)
GROUP BY c.requirement;

-- Concentration: share of annual spend that depends on one supplier group or one hosting provider.
CREATE VIEW concentration AS
WITH exposures AS (
    SELECT 'supplier group' AS kind, supplier_group AS name, contract_id, criticality, annual_fee_sgd FROM register
    UNION ALL
    SELECT 'hosting provider', hosting_provider, contract_id, criticality, annual_fee_sgd FROM register
)
SELECT kind, name, COUNT(*) AS contracts, SUM(criticality = 'high') AS high_criticality,
       SUM(annual_fee_sgd) AS spend,
       1.0 * SUM(annual_fee_sgd) / SUM(SUM(annual_fee_sgd)) OVER (PARTITION BY kind) AS share,
       RANK() OVER (PARTITION BY kind ORDER BY SUM(annual_fee_sgd) DESC) AS rank_in_kind
FROM exposures
GROUP BY kind, name;

-- Where the supplier's own questionnaire says yes but the agreement has a gap.
CREATE VIEW contradicted_claims AS
SELECT q.contract_id, q.requirement, c.status
FROM questionnaire q JOIN findings c ON c.contract_id = q.contract_id AND c.requirement = q.requirement
WHERE q.supplier_says = 'yes' AND c.status <> 'met';

-- Key risk indicators. Thresholds are illustrative: amber and red are lower bounds.
CREATE VIEW kri AS
WITH v(id, indicator, value, amber, red) AS (
    SELECT 1, 'High-criticality agreements without a 24-hour incident notice',
           (SELECT 1.0 * SUM(c.status <> 'met') / COUNT(*) FROM findings c JOIN register r USING (contract_id)
            WHERE r.criticality = 'high' AND c.requirement = 'R10'), 0.10, 0.25
    UNION ALL
    SELECT 2, 'High-criticality agreements without full regulator audit access',
           (SELECT 1.0 * SUM(c.status <> 'met') / COUNT(*) FROM findings c JOIN register r USING (contract_id)
            WHERE r.criticality = 'high' AND c.requirement = 'R04'), 0.10, 0.25
    UNION ALL
    SELECT 3, 'Share of spend hosted by the largest infrastructure provider',
           (SELECT MAX(share) FROM concentration WHERE kind = 'hosting provider'), 0.40, 0.60
    UNION ALL
    SELECT 4, 'Share of spend with the largest supplier group',
           (SELECT MAX(share) FROM concentration WHERE kind = 'supplier group'), 0.20, 0.30
    UNION ALL
    SELECT 5, 'Supplier "yes" answers contradicted by the agreement',
           (SELECT 1.0 * (SELECT COUNT(*) FROM contradicted_claims) / COUNT(*) FROM questionnaire WHERE supplier_says = 'yes'),
           0.10, 0.20
)
SELECT *, CASE WHEN value >= red THEN 'red' WHEN value >= amber THEN 'amber' ELSE 'green' END AS rating FROM v;
