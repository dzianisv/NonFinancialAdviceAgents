# Tax ledger — <TAX_YEAR> (PRIVATE — keep outside any public repo)

Last updated: <YYYY-MM-DD>
Filing status: <single | MFJ | MFS | HOH>
States: <STATE> (residency changes this year: <none | moved from X to Y on date>)

## Prior-year baseline
| Item | Value | Source |
|---|---|---|
| Prior-year total tax (Form 1040 line 24) | <$> | <actual return file; amended return if any> |
| Prior-year AGI (Form 1040 line 11) | <$> | <return file> |
| Safe-harbor % (110% if AGI > $150,000; > $75,000 MFS) | <100% / 110%> | <computed> |

## Roll-forward issuers (from last year's return)
| Issuer | Form | Last year amount | This year status | Source |
|---|---|---|---|---|
| <EMPLOYER_1> | W-2 | <$> | expected | <return> |
| <BROKER_1> | 1099-B / DIV / INT | <$> | expected | <return> |
| <EXCHANGE_1> | 1099-DA / 1099-MISC | <$> | expected | <return> |
| <PARTNERSHIP_1> | K-1 | <$> | expected | <return> |

Status: expected / received / entered-in-return / verified-on-transcript / n/a (reason)

## Income inventory (required before a safe-harbor verdict)
One row per institution and income type; include closed and transferred accounts.

| Institution | Income type | Months covered | Amount | Term (gains) | Source document | Status |
|---|---|---|---|---|---|---|
| <EMPLOYER_1> | wages | <from–to> | <$> | — | <paystub / W-2> | <verified / missing> |
| <BROKER_1> | <dividends / money-market / sweep / interest / transfer bonus / realized gains> | <from–to> | <$> | <short / long / n/a> | <statement / 1099> | <verified / missing> |
| <BANK_1> | <interest / T-bill interest / sign-up bonus> | <from–to> | <$> | — | <statement / 1099> | <verified / missing> |
| <AGENCY_1> | <unemployment compensation / state-paid benefit / other government payment> | <from–to> | <$> | — | <1099-G / benefit statement / deposit> | <verified / missing> |
| <EQUITY_PORTAL> | <vest / exercise / tender proceeds> | <from–to> | <$> | <short / long / n/a> | <portal record> | <verified / missing> |

## Taxable event log (record as events happen)
| Date | Event | Issuer / portal | Shares / amount | Value per unit | Tax withheld | Expected form | Source |
|---|---|---|---|---|---|---|---|
| <date> | <RSU vest> | <EQUITY_PORTAL> | <n> | <$> | <$> | W-2 | <mail/file> |
| <date> | <option exercise> | <EQUITY_PORTAL> | <n> | <$> | <$> | W-2 (NSO) / Form 6251 (ISO) | <mail/file> |
| <date> | <tender offer / sale> | <BROKER> | <n> | <$> | — | 1099-B (check stepped-up basis) | <mail/file> |
| <date> | <crypto disposal> | <EXCHANGE> | <n> | <$> | — | 1099-DA | <explorer/CSV> |
| <date> | <foreign gift > $100,000> | <person/country> | <$> | — | — | Form 3520 | <note> |
| <date> | <residency move> | <STATE_FROM → STATE_TO> | — | — | — | part-year state returns | <note> |

## YTD payments
| Date | Type | Federal | State | Confirmation (last 4) | Source | Status |
|---|---|---|---|---|---|---|
| <date> | W-2 withholding YTD (<EMPLOYER>) | <$> | <$> | — | <paystub> | <verified / unverified> |
| <date> | Estimated payment (Direct Pay / EFTPS) | <$> | <$> | <####> | <receipt mail> | <verified / unverified> |

## Quarterly safe-harbor log
| Check date | Quarter | Required cumulative | Withholding (source) | Paid to date | Shortfall | Confidence |
|---|---|---|---|---|---|---|
| <date> | <Q1 / Q2 / Q3 / Q4 / full year> | <$> | <$> (<source>) | <$> | <$> | <EXACT / ESTIMATE / UNVERIFIED / at risk> |

When a check is superseded, record the new result and why it replaced the earlier one.

## Open human-only checklist
- [ ] <issuer> — <form> — <URL/place> — <why>
