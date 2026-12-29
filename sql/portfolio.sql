-- Positive status codes flag delays. Keep the outcome out of the screen.
CREATE VIEW metrics AS
SELECT ID, LIMIT_BAL AS line, PAY_0 AS status, BILL_AMT1 AS bill,
       1.0*BILL_AMT1/LIMIT_BAL AS utilization,
       (PAY_2>0)+(PAY_3>0)+(PAY_4>0)+(PAY_5>0)+(PAY_6>0) AS prior_delays
FROM cards;

-- Cross products avoid rounding errors around 30% and 60%.
CREATE VIEW segments AS
SELECT *, CASE
 WHEN status>0 THEN 'Recent delay'
 WHEN bill>line THEN 'Above limit'
 WHEN status<0 OR bill<0 THEN 'Other status or credit'
 WHEN 10*bill<=3*line THEN 'Low use'
 WHEN 10*bill<=6*line THEN 'Moderate use'
 ELSE 'High use' END AS segment
FROM metrics;

CREATE VIEW strategy AS
SELECT *, CASE segment WHEN 'High use' THEN 10
                       WHEN 'Moderate use' THEN 5 ELSE 0 END AS pct
FROM segments;

CREATE VIEW exposure AS
SELECT *, line*pct/100.0 AS baseline,
 CASE WHEN prior_delays=0 THEN line*pct/100.0 ELSE 0 END AS screened
FROM strategy;

CREATE VIEW audit AS
SELECT e.*, c.outcome FROM exposure e JOIN cards c USING(ID);
