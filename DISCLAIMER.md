# Risk, Regulatory & Legal Disclaimer

> **IMPORTANT — READ CAREFULLY BEFORE RUNNING BACKTESTS, PAPER EXECUTION, OR LIVE BROKER ADAPTERS**

## 1. Software Purpose — Not Financial Advice

QuantLoom is open-source quantitative research, backtesting, paper simulation, and execution automation software provided strictly for educational, research, and personal software engineering purposes.

- Nothing in this repository, documentation, sample strategy templates, or API responses constitutes financial, investment, trading, tax, or legal advice.
- Historical backtest results (including Sharpe ratio, Sortino ratio, CAGR, and drawdown curves) and paper trading fills are hypothetical and do **not** guarantee future live performance. Market liquidity, latency, partial fills, and exchange outages can materially degrade live outcomes.

## 2. Regulatory Non-Affiliation (SEBI / SEC / Global)

- QuantLoom and its authors are **NOT** registered as an Investment Advisor (RIA), Research Analyst, Portfolio Manager, or Stockbroker with the **Securities and Exchange Board of India (SEBI)**, the **U.S. Securities and Exchange Commission (SEC)**, **FINRA**, **CFTC**, or any other financial regulator worldwide.
- QuantLoom does not pool funds, manage third-party capital, provide investment tips, or act as a broker-dealer.

## 3. User Compliance Responsibility (BYOK & Static IP / TOTP Rules)

QuantLoom operates strictly on a **Bring Your Own Key (BYOK)** self-hosted model. You are **solely responsible** for:

1. **SEBI 2026 Retail Algorithmic Trading Compliance (India / NSE / BSE / NFO):** Whitelisting your server's outbound static IPv4 address with your broker, completing daily TOTP + MPIN authentication, adhering to order-rate ceilings (< 10 orders/sec), and obtaining any required broker/exchange strategy approvals prior to live deployment.
2. **Exchange & Market Data Terms:** Complying with the API terms of service, rate limits, redistribution restrictions, and licensing requirements of Binance, Alpaca, Finnhub, Kotak Neo, or any third-party venue you connect.
3. **Key Security:** Generating and protecting your own `MASTER_ENCRYPTION_KEY`, `QUANTLOOM_API_TOKEN`, and API secrets, and never committing `.env` files or database files to version control.

## 4. Limitation of Liability

AS SET FORTH IN THE [MIT LICENSE](LICENSE), THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY TRADING LOSSES, CAPITAL DRAWDOWNS, MISSED FILLS, SOFTWARE DEFECTS, OR REGULATORY PENALTIES ARISING FROM USE OF THIS SOFTWARE.
