-- Relational Financial Statement Schema (ANSI SQL / SQLite & MySQL Compatible)
-- Stores normalized multi-year historical statements and market inputs for DCF valuation.

CREATE TABLE IF NOT EXISTS companies (
    ticker          VARCHAR(16) PRIMARY KEY,
    company_name    VARCHAR(100) NOT NULL,
    sector          VARCHAR(60) NOT NULL,
    currency        VARCHAR(8) NOT NULL DEFAULT 'INR Cr',
    shares_out_cr   DECIMAL(12, 2) NOT NULL,
    current_price   DECIMAL(12, 2) NOT NULL,
    beta            DECIMAL(6, 3) NOT NULL,
    tax_rate        DECIMAL(6, 4) NOT NULL,
    risk_free_rate  DECIMAL(6, 4) NOT NULL,
    erp             DECIMAL(6, 4) NOT NULL,
    cost_of_debt    DECIMAL(6, 4) NOT NULL,
    terminal_growth DECIMAL(6, 4) NOT NULL,
    exit_ev_ebitda  DECIMAL(6, 2) NOT NULL,
    rev_growth_y1   DECIMAL(6, 4) NOT NULL,
    rev_growth_fade DECIMAL(6, 4) NOT NULL,
    target_ebit_mgn DECIMAL(6, 4) NOT NULL
);

CREATE TABLE IF NOT EXISTS income_statements (
    ticker              VARCHAR(16) NOT NULL,
    fiscal_year         INT NOT NULL,
    revenue             DECIMAL(14, 2) NOT NULL,
    cogs                DECIMAL(14, 2) NOT NULL,
    opex                DECIMAL(14, 2) NOT NULL,
    depreciation        DECIMAL(14, 2) NOT NULL,
    interest_expense    DECIMAL(14, 2) NOT NULL,
    tax_expense         DECIMAL(14, 2) NOT NULL,
    PRIMARY KEY (ticker, fiscal_year),
    FOREIGN KEY (ticker) REFERENCES companies (ticker)
);

CREATE TABLE IF NOT EXISTS balance_sheets (
    ticker              VARCHAR(16) NOT NULL,
    fiscal_year         INT NOT NULL,
    cash                DECIMAL(14, 2) NOT NULL,
    receivables         DECIMAL(14, 2) NOT NULL,
    inventory           DECIMAL(14, 2) NOT NULL,
    ppe_net             DECIMAL(14, 2) NOT NULL,
    payables            DECIMAL(14, 2) NOT NULL,
    total_debt          DECIMAL(14, 2) NOT NULL,
    shareholders_equity DECIMAL(14, 2) NOT NULL,
    PRIMARY KEY (ticker, fiscal_year),
    FOREIGN KEY (ticker) REFERENCES companies (ticker)
);

CREATE TABLE IF NOT EXISTS cash_flows (
    ticker              VARCHAR(16) NOT NULL,
    fiscal_year         INT NOT NULL,
    capex               DECIMAL(14, 2) NOT NULL,
    change_in_nwc       DECIMAL(14, 2) NOT NULL,
    PRIMARY KEY (ticker, fiscal_year),
    FOREIGN KEY (ticker) REFERENCES companies (ticker)
);
