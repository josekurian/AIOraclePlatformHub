# Performance, Reliability, And Resilience Tuning

## Performance Targets

Track performance by workflow family:

- gateway latency
- model latency
- tool latency
- queue wait time
- approval wait time
- cache hit rate
- token use
- retry count
- completion rate

## Reliability Patterns

- Use idempotency keys for external actions.
- Store workflow checkpoints after every engine call.
- Retry transient failures with bounded backoff.
- Use circuit breakers for unhealthy engines or tools.
- Route to degraded read-only behavior when writes are unavailable.
- Preserve dead-letter events for replay.
- Require rollback or compensation for approved writes.

## Resilience Assistants

| Assistant | Purpose |
| --- | --- |
| `sla_monitor_assistant.v1` | Detects workflow latency and SLA risk. |
| `retry_planner_assistant.v1` | Suggests retry, replay, or fallback strategy. |
| `dead_letter_replay_assistant.v1` | Builds replay packages for failed workflow runs. |
| `rollback_coordinator_assistant.v1` | Coordinates compensation plans after partial execution. |
| `cost_latency_tuning_assistant.v1` | Recommends routing, caching, and batching improvements. |

## Release Gates

Every production workflow needs load tests, fault injection tests, retry tests, rollback tests, and dashboard coverage before promotion.

