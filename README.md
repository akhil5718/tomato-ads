# Tomato Boost | Local analysis

After running check.py, open the generated Dashboard.html directly for both dashboards and example answers. Select RCHE093 for the largest spender. The restaurant selector is a demo with access to all restaurants. Do not expose real merchant information through this interface.

For unrestricted question entry, run python app.py from this folder and open http://127.0.0.1:8767/ in a browser. Python 3.11 standard library only. Run locally. No account or external services. The API takes POST /api/ask with {"question":"CTR by city"} and returns answer, value and sql. Numbers are fractions for rates. For rankings the value is the first label. For multi-part questions the answer includes the remaining fields. The page renders grouped results and requests a weekly series for ordinary scalar metrics. Special analyses give text and SQL only.

## Reproduce

The SQLite database, raw export and generated offline dashboard stay local and are excluded from Git. Use the Tomato Ads v1 ZIP from the challenge brief. In a fresh folder with the project source and no boost.db, extract the seven original CSVs together and run these commands from the source directory, replacing the path with the extracted folder.

    python build.py "path/to/csvs"
    python test.py
    python study.py
    python check.py
    python app.py

The build expects this specific export. Keep the database and raw files private. study.py produces answers.csv with questions, answers and SQL plus console estimates. Run incident.sql in SQLite for the checkout analysis. check.py tests the HTTP handler with in-memory requests and creates the offline dashboard. report.py recreates the fixed two-page memo with ReportLab, required only to regenerate the PDF. Update its narrative manually if data changes.

## Dictionary and QA

- raw_* preserves the incoming CSV grain. restaurants has one restaurant_id, name, city, cuisine, rating, average item price, onboarding date, early launch flag and ever-advertiser flag. campaigns has one campaign_id linked to restaurant_id, inclusive start/end, bid and daily budget in INR and objective. Active means scheduled within that interval. Actual spend uses clicks, including 368 before start worth INR 3,560.54. All 411 buyers recorded clicks.
- calendar keys are canonical city and IST date, with rainfall in mm, festival indicators and Monday-based study week starting April 6. Early cities are Bengaluru, Hyderabad, Chennai and Pune (week 9). Remaining cities launched week 17. sessions counts visits by city, date, platform and version. No customer session linkage is assumed.
- orders contains attempts by order_id, customer_id, restaurant_id, order timestamp, channel, version, payment method, status, items, discount and fee in INR. Collapse 813,135 rows to 811,935 IDs, preferring populated customers. Use restaurant city for Bangalore, Calcutta, New Delhi and Bombay aliases. Missing customers (397) remain in totals and cannot match a click. 766,975 delivered. Failure and cancellation denominators include every unique attempt.
- impressions by campaign-day gives served and viewable counts. clicks contains unique click_id, campaign, customer, restaurant, time, platform and billed INR. ads adds delivered conversions and revenue per click. weekly is city-level delivered volume and value. daily stacks facts at their native dimensions with zero metric contributions from other sources. summary aggregates by week and restaurant to avoid multiplying spend across orders.
- models.sql and cube.sql build these tables. test.py checks uniqueness, key completeness, relationships and aggregate reconciliation. No order-level customer data is returned by the API.

## Metric decisions

GMV sums delivered item value before discounts, excluding delivery fees, to measure food sold. AOV divides by deliveries. Q9 compares all orders after each city's launch for ever-buyers versus others, with buyer pre-launch AOV as context. The INR 0.36 difference is descriptive. Q13 rounds up to 42 advertisers. Week changes compare the prior week. Q10 uses the study calendar.

CTR uses all served impressions because the click log has no viewability link. CVR counts clicks with at least one delivery divided by all clicks. For sales ROAS divide attributed GMV by recorded click cost. Assign each delivery once to the latest same-customer and restaurant click in the preceding 24 hours, including ties at recorded time and breaking ties by descending click ID. This allows delayed meal decisions while limiting unrelated repeats. Q15 uses that same window. Ad outcomes use click date. Late clicks lack full follow-up. 42,150 converting clicks account for 42,176 deliveries. Sales' actual rules were unspecified.

## Identification and incident

Difference-in-differences uses each city's weeks 9–16 total minus weeks 1–8, comparing mean changes in early versus late cities and multiplying by four. Incremental ROAS divides net GMV lift by early spend in weeks 9–16, treated as fixed. No already-treated controls. City-level standard errors use independent group variances divided by city counts, scaled by four, with conservative t(3) critical value 3.18245. The interval assumes independent cities and approximately normal changes. It cannot address systematic rollout selection.

Pre-period weekly order gaps were -4, 4, 25, 44, 66, 39, 34 and -16. The four-week placebo yields +210 orders and INR 241k (95% interval -830k to +1,313k). Similar levels and a noisy placebo are weak support. There were 36 pre-launch clicks. Dropping weeks 8 and 16 gives 1,515 orders and INR 863k on equal seven-week windows. Differential weather, holidays, spillovers and nonrandom rollout remain threats. Self-selection rules out interpreting buyer comparisons as causal. The clean comparison ends before Kolkata's incident.

Kolkata's GMV bridge replaces traffic, delivered orders per session and basket value in sequence. Components depend on order. The recovery scenario uses other Android UPI users in the same city-week as a benchmark. Expected excess failures times their conditional delivery rate times affected failed basket value gives INR 334,333. Affected failures were observed August 24–29. Repeated attempts, version mix and provider differences limit causal interpretation. See memo.pdf.

## Analyst evaluation and limits

The analyst is a deterministic natural-language SQL compiler with metric patterns and formulas in metrics.yaml (JSON-compatible YAML). It uses allowlisted dimensions, predefined complex queries and SQLite read-only mode. No LLM or package downloads. SQL never comes from a free-form model. Unsupported filters can go unrecognized, so inspect the SQL and scope. Questions with ambiguous performance criteria need a metric. The 20 local cases in evaluation.csv initially scored 19/20 and now score 20/20, including refusal and clarification. These are developer checks, not blind accuracy. The analyst initially asked for clarification on pre-discount food value. The GMV definition now recognizes this phrasing and returns INR 440,228,493. In separate testing "at least once" triggered a lowest-rank query. The parser now excludes that phrase.

Bonus views include a rolling four-week GMV forecast with an empirical error band and a weekly payment alert above 8% on at least 20 attempts. Forecast uses all 26 weeks regardless of the KPI week filter. The error band assumes stable errors. No budget optimizer is included.

## Three-line project summary

Built a tested SQLite model, two interactive dashboards and a read-only natural-language SQL analyst.
Estimated 0.48x incremental ROAS in the early rollout versus 3.00x attributed, with substantial uncertainty.
Traced Kolkata's decline to Android 7.4.0 UPI failures and estimated INR 334k in potentially recoverable GMV.



## Live verification

From this directory start python app.py, then in a second terminal here run python live_test.py. This exercises real loopback HTTP requests for the 20 evaluation cases, all 15 business question headlines, invalid requests, dashboard HTML, data and memo. Run python test.py before the live tests to refresh evaluation.csv. Stop the server with Ctrl+C in its terminal. Restart it after changing metrics.yaml.
