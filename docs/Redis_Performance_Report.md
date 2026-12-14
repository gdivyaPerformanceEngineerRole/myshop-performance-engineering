# MyShop - Redis Performance Optimization

## Objective
Evaluate the impact of Redis caching on application
performance and system resource utilization.

## Test Configuration
- Tool: Apache JMeter
- Virtual users: 200
- Ramp-up: 200 seconds
- Duration: 1100 seconds
- Target iteration cycle: 90 seconds
- Backend: FastAPI
- Database: PostgreSQL
- Cache: Redis
- Monitoring: Windows PerfMon

## Performance Comparison

| Metric | Baseline | With Redis |
|---|---:|---:|
| API Requests | 18259 | 18347 |
| Throughput (req/sec) | 16.65 | 16.75 |
| Average CPU (%) | 61.10 | 55.42 |
| Maximum CPU (%) | 100 | 100 |
| Minimum CPU (%) | 18.83 | 18.05 |

## Key Findings
- Average system CPU decreased by 9.3%.
- Throughput increased by approximately 0.6%.
- Peak CPU utilization remained at 100%.
- Redis caching was implemented for the products API.
- PostgreSQL fallback was implemented.

## Conclusion
The Redis-enabled test showed lower average system
CPU utilization while maintaining similar throughput.

Repeated controlled tests are required to establish
whether Redis alone caused the improvement.

## Future Improvements
- Investigate login response time.
- Analyze database connection pool utilization.
- Monitor Redis cache hit ratio.
- Integrate Splunk and Dynatrace.
