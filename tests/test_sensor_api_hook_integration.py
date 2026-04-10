from __future__ import annotations

import os
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

import pytest

from plugins.hooks.sensor_api_hook import SensorAPIHook


@pytest.mark.integration
def test_sensor_api_hook_real_api(monkeypatch):
    """
    Test d'integration reel (sans mock de donnees).

    Prerequis:
    - API capteurs joignable (docker compose up)
    - Variables d'env:
      SENSOR_API_BASE_URL=http://localhost:5000 (ou URL interne)
      SENSOR_API_TOKEN=... (optionnel)
    """
    base_url = os.getenv("SENSOR_API_BASE_URL")
    if not base_url:
        pytest.skip("Set SENSOR_API_BASE_URL to run real integration test.")

    token = os.getenv("SENSOR_API_TOKEN", "")

    def _conn(_self, _conn_id):
        return SimpleNamespace(
            host=base_url,
            password=token,
            extra_dejson={"timeout": 20},
        )

    monkeypatch.setattr(SensorAPIHook, "get_connection", _conn)
    hook = SensorAPIHook(sensor_api_conn_id="sensor_api")

    sensors = hook.get_sensors()
    assert isinstance(sensors, list)

    since = datetime.now(timezone.utc) - timedelta(minutes=20)
    measurements = hook.get_measurements(since=since)
    assert isinstance(measurements, list)

