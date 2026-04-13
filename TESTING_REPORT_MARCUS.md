# Testing Report — Marcus

Date: 2026-04-13

## Summary
- OK Stack Docker running (12 containers Up, core services healthy)
- OK Seed data (8 districts, 20 sensors)
- OK Pytest (6/6 passed, 12 warnings deprecations Airflow 3.x)
- OK 5 SmartCity DAGs loaded
- OK Grafana reachable, datasources + dashboards provisioned
- OK Prometheus reachable, 3/3 targets UP
- OK Sensor API functional
- NOT OK Git history check (1 occurrence of "claude" found in `git log --all -p`)

## Details

### 1. Docker stack status
Command: `docker compose ps`

Observed containers (12):
- Airflow: `airflow-apiserver`, `airflow-scheduler`, `airflow-triggerer`, `airflow-dag-processor` (API server healthy)
- Databases: `timescaledb` (healthy), `postgres-airflow` (healthy)
- Monitoring: `grafana`, `prometheus`, `statsd-exporter`, `postgres-exporter`
- Storage/API: `minio` (healthy), `sensor-simulator` (healthy)

Note: the guide mentions `airflow-webserver`; in this stack Airflow 3 is exposed via `airflow-apiserver` on port 8080.

### 2. TimescaleDB extension / hypertables
Command: `docker compose exec timescaledb psql -U smartcity_user -d smartcity -c "SELECT * FROM timescaledb_information.hypertables;"`

Result:
- Hypertables present: `fact_measurement`
- Table `fact_alert` exists but is not listed as a hypertable in `timescaledb_information.hypertables`

Expected in guide:
- `fact_measurement` (OK)
- `fact_alert` (NOT as hypertable)

### 3. Seed data
Commands:
- `SELECT COUNT(*) FROM dim_location;` → 8 (OK)
- `SELECT COUNT(*) FROM dim_sensor;` → 20 (OK)

### 4. Pytest results
Command: `docker compose exec airflow-scheduler pytest /opt/airflow/tests/ -v`

Result:
- 6 passed
- 12 warnings (Airflow 3.x deprecations) — expected

Note (local fix): `pytest` was not initially available in the Airflow container; it was added to `_PIP_ADDITIONAL_REQUIREMENTS` in the compose so that the command in the guide works as-is.

### 5. DAGs loaded
Command: `docker compose exec airflow-scheduler airflow dags list | grep smartcity`

DAGs found (5):
- `smartcity_sensors_dims_refresh_daily`
- `smartcity_measurements_batch_ingest`
- `smartcity_alert_check_batch`
- `smartcity_kafka_consumer`
- `smartcity_sensors_offline_check`

Catchup:
- Verified by pytest `test_no_catchup_true` (OK)

### 6. Airflow UI / API access
- HTTP check: `http://localhost:8080/` returns 200

Manual checks required (screenshots):
- Open `http://localhost:8080` in browser
- Confirm the 5 SmartCity DAGs visible
- Take screenshot as requested

### 7. Grafana
- Health: `GET http://localhost:3000/api/health` → 200 (OK)
- Datasources (admin/admin): `Prometheus`, `TimescaleDB` (OK)
- Dashboards provisioned: `SmartCity — CSU Overview`, `SmartCity — Alerts` (OK)

Manual checks required (screenshots):
- Open `http://localhost:3000` (admin/admin)
- Take screenshots for datasource status and dashboards list

### 8. Prometheus targets
- API: `GET http://localhost:9090/api/v1/targets`
- Active targets: 3
- UP: 3
- Jobs UP: `airflow-statsd`, `prometheus`, `timescaledb`

Manual check (optional): `http://localhost:9090` → Status → Targets

### 9. Sensor API
Commands:
- `GET http://localhost:5001/health` with bearer token → returns `{ "service": "sensor-simulator", "status": "ok" }` (OK, minor format diff vs guide)
- `GET http://localhost:5001/sensors` with bearer token → 20 sensors (OK)

### 10. Git history check
Commands:
- `git log --all -p | grep -i "Claude\|Anthropic" | wc -l` → 1 (NOT OK)
- `git log --all | grep "Co-Authored-By" | wc -l` → 0 (OK)

The match comes from a `.claude/` entry present in the git history (e.g. early infra commit).

## Conclusion
Project is runnable locally and core functionality is validated via tests and service checks.
Remaining actions:
- Take the required screenshots (Airflow UI + Grafana)
- Decide whether to treat the git history "claude" occurrence as a blocker (history rewrite / branch cleanup) or as an acceptable false-positive.
