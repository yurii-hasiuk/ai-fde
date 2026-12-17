CREATE TABLE financials (
    company  text    NOT NULL,
    year     int     NOT NULL,
    quarter  text    NOT NULL CHECK (quarter IN ('Q1', 'Q2', 'Q3', 'Q4', 'FY')),
    revenue  numeric NOT NULL,   -- млн грн
    ebitda   numeric NOT NULL,
    net_debt numeric NOT NULL,
    PRIMARY KEY (company, year, quarter)
);

INSERT INTO financials VALUES
    ('Acme', 2024, 'FY', 4100, 861, 900),
    ('Acme', 2025, 'Q1', 1050, 231, 880),
    ('Acme', 2025, 'Q2', 1120, 252, 840),
    ('Acme', 2025, 'Q3', 1180, 274, 800),
    ('Acme', 2025, 'Q4', 1250, 301, 750),
    ('Acme', 2025, 'FY', 4600, 1058, 750),
    ('Globex', 2024, 'FY', 2900, 435, 1200),
    ('Globex', 2025, 'FY', 3100, 496, 1100);

-- Роль лише на читання: головний шар захисту text-to-SQL
CREATE ROLE analyst_ro LOGIN PASSWORD 'analyst_ro';
GRANT CONNECT ON DATABASE finance TO analyst_ro;
GRANT USAGE ON SCHEMA public TO analyst_ro;
GRANT SELECT ON ALL TABLES IN SCHEMA public TO analyst_ro;
ALTER ROLE analyst_ro SET default_transaction_read_only = on;
