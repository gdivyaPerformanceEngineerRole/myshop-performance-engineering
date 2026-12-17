MyShop — E-Commerce Performance Engineering Project
Project Overview
MyShop is a hands-on e-commerce application developed to practice backend development, performance testing, and Site Reliability Engineering (SRE). The objective is to simulate realistic user workloads, identify bottlenecks, and improve application reliability.

Project Status: Phase 3 — Performance Testing in Progress. Backend, database integration, core shopping functionality and initial JMeter script validation are implemented.
Technology Stack
Technology	Purpose
Python	Backend programming and test data generation
FastAPI	REST API development
Uvicorn	ASGI application server
PostgreSQL	Relational database
psycopg	Database connectivity
python-dotenv	Environment configuration
JWT	Customer authentication
HTML, CSS, JavaScript	Frontend development
Apache JMeter	Performance testing
Groovy	Dynamic pacing and runtime validation
Git and GitHub	Version control


Application Architecture
Browser / JMeter
       |
       | HTTP / REST API
       v
Uvicorn + FastAPI
       |
       | psycopg / connection pool
       v
PostgreSQL
Implemented Functionality
- FastAPI application and PostgreSQL integration.
- Database connectivity verification.
- Product listing, search and product details.
- Customer login and token-based authentication.
- Shopping cart, checkout and order history.
- End-to-end JMeter API test script.
Initial API Endpoints
Method	Endpoint	Description
GET	/	Application entry point
GET	/test-db	Database connectivity verification (initial implementation)
GET	/products	Retrieve products


For the current API routes and request schemas, consult the FastAPI Swagger documentation at /docs.
Running the Application Locally
Create and activate a Python virtual environment. Install the project's dependencies from requirements.txt if available. The backend uses FastAPI, Uvicorn, psycopg, psycopg-pool, python-dotenv, PyJWT and pwdlib with Argon2 support.

Configure a local .env file using your own values:
DB_HOST=localhost
DB_PORT=5432
DB_NAME=myshop_db
DB_USER=postgres
DB_PASSWORD=your_local_password
JWT_SECRET_KEY=your_local_secret
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
Initialize the PostgreSQL schema and test data using the project database setup. Start the application from the directory containing main.py:
uvicorn main:app --reload
Open http://127.0.0.1:8000/docs to explore the API. Never commit the local .env file or real credentials.
JMeter End-to-End Business Journey
1. Login
2. Browse products
3. Search products
4. View product details
5. Add to cart
6. View cart
7. Checkout
8. View order history
Script Implementation
- CSV-based parameterization with end-of-file handling.
- Dynamic correlation of JWT access tokens and order identifiers.
- Response assertions and business response validation.
- Random think time to simulate user behaviour.
- Dynamic pacing using thread-local JMeter variables and Groovy.
- Runtime logging and PostgreSQL order count validation.
Dynamic Pacing Implementation and Validation — December 4, 2026
Test Configuration
Parameter	Value
Virtual users	5
Ramp-up	10 seconds
Iterations per user	3
Available test customer records	200
Expected business journeys	15
Target cycle time	90 seconds
Target steady-state journeys per hour	200 (assumed for pacing validation)


Pacing Calculation
Target journeys per user per hour = 200 / 5 = 40
Target cycle time = 3600 / 40 = 90 seconds
Dynamic delay = max(0, target cycle time - elapsed journey time)
Elapsed journey time includes the activity between the iteration start and the pacing calculation, including configured think times. If elapsed time exceeds the target cycle time, no additional pacing delay is applied.

Example from the validation log:
Elapsed journey time: 24,026 ms
Calculated pacing delay: 65,974 ms
Total target cycle time: 90,000 ms
The 200 journeys/hour value is a theoretical steady-state target, not a measured hourly throughput from the short validation run.
Database Validation
Metric	Result
Test customer records	200
Expected new orders	15
Orders created during the test window	15
Order count validation	Passed


SELECT COUNT(*) AS total_test_customers
FROM public.customers
WHERE username LIKE 'loadtest_user_%';

SELECT COUNT(*) AS total_orders
FROM public.orders;

SELECT COUNT(*) AS latest_test_orders
FROM public.orders
WHERE created_at >= '2026-12-04 12:17:18'
  AND created_at < '2026-12-04 12:22:00';
The timestamp query assumes the database timestamps align with the test clock. The order count matched the expected number of journeys; this is aggregate validation, not individual order reconciliation.
Test Evidence
- JMeter Summary Report.
- JMeter Aggregate Report.
- Dynamic pacing validation log.
- Database validation queries (sql/database_validation.sql).
Review the saved reports for exact response-time, throughput and error-rate measurements. Only sanitized evidence should be published. Exclude credentials, access tokens, customer-level data and sensitive log content.
Technical Challenges Resolved
- Database authentication failure caused by missing password configuration.
- HTTP 500 error caused by an incorrect SQL table name.
- Database connectivity verification before product retrieval.
- Dynamic token correlation and CSV parameterization.
- Dynamic pacing calculation and runtime validation.
- Git and GitHub setup.
Performance Engineering Roadmap
Phase 1 — Backend Foundation (Completed)
- [x] FastAPI setup
- [x] PostgreSQL integration
- [x] Database connectivity verification
- [x] Product listing API
Phase 2 — Core E-Commerce Functionality (Implemented)
- [x] Product details and search
- [x] Customer authentication
- [x] Shopping cart
- [x] Checkout and order history
- [ ] Further frontend and functional validation
Phase 3 — Performance Testing (In Progress)
- [x] End-to-end JMeter scripting
- [x] Parameterization and correlation
- [x] Response assertions
- [x] Random think time and dynamic pacing
- [x] Initial PostgreSQL order count validation
- [ ] Formal workload modelling and transaction volumes
- [ ] Define non-functional requirements (NFRs)
- [ ] Non-GUI execution and HTML reporting
- [ ] Baseline testing
- [ ] Load, stress, spike and endurance testing
- [ ] Bottleneck investigation and optimization
Phase 4 — Monitoring and SRE (Planned)
- [ ] Docker containerization
- [ ] Kubernetes deployment
- [ ] Prometheus and Grafana monitoring
- [ ] Dynatrace and Splunk integration
- [ ] Reliability and failure-recovery experiments
Learning Objective
This project emphasizes practical implementation, architecture understanding, independent troubleshooting, workload modelling, performance analysis and evidence-based optimization.

The current milestone validates the test script and pacing approach. It does not establish production capacity or demonstrate compliance with performance NFRs. Future updates will document workload assumptions, performance targets, test results, monitoring dashboards and optimization findings.
## Redis Performance Evaluation - December 2026

### 200-User Load Test Comparison

| Metric | Baseline | Redis |
|---|---:|---:|
| Requests | 18,259 | 17,059 |
| Average response time | 163.64 ms | 201.98 ms |
| P95 response time | 596 ms | 727 ms |
| Maximum response time | 14,163 ms | 14,007 ms |
| Error rate | 0% | 0% |
| Browse Products average | 37.92 ms | 77.18 ms |
| Browse Products P95 | 53 ms | 80 ms |

### Redis Cache Observations

- Cache hits: 2,313
- Cache misses: 5
- Observed cache hit ratio: 99.78%
- Redis server GET execution: 0.030 ms
- Python Redis GET round-trip: 1.604 ms
- Cache TTL: 300 seconds

### Findings

Redis caching was operational, but the
end-to-end response times did not improve.

Both tests recorded zero failed HTTP samples.

Application logging overhead, thread contention,
and environmental differences require further
investigation.

The exact root cause remains unconfirmed.
Redis counters are cumulative, and the isolated
GET measurement was taken outside the load test.

### Monitoring

Integrated FastAPI application logging with Splunk
for endpoint-level response time, HTTP status,
request rate, error rate and latency analysis.

