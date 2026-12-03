import pytest
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterator

from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session, sessionmaker

import app.main as app_main
from app.db.database import Base, get_session
from app.db.models import AlertRow, DeviceRow
from app.repositories.analytics_repository import AnalyticsRepository
from app.models import DeviceCreate, AlertResponse


@pytest.fixture
def session_factory(tmp_path: Path) -> Iterator[sessionmaker[Session]]:
    engine = create_engine(
        f"sqlite:///{tmp_path}/test_analytics.db",
        connect_args={"check_same_thread": False},
    )
    Base.metadata.create_all(bind=engine)
    factory = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    yield factory
    Base.metadata.drop_all(bind=engine)
    engine.dispose()


@pytest.fixture
def client(
    session_factory: sessionmaker[Session],
    monkeypatch: pytest.MonkeyPatch,
) -> Iterator[TestClient]:
    from app.db import database as db_module
    
    monkeypatch.setattr(app_main, "engine", session_factory.kw["bind"])

    def reject_production_connection(*_args, **_kwargs):
        raise AssertionError("TestClient must not connect to the production database")

    monkeypatch.setattr(db_module.engine, "connect", reject_production_connection)

    def override_get_session() -> Iterator[Session]:
        session = session_factory()
        try:
            yield session
            session.commit()
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

    app_main.app.dependency_overrides[get_session] = override_get_session
    try:
        with TestClient(app_main.app) as test_client:
            yield test_client
    finally:
        app_main.app.dependency_overrides.clear()


@pytest.fixture
def session(session_factory: sessionmaker[Session]) -> Iterator[Session]:
    session = session_factory()
    yield session
    session.close()


def _add_test_device(
    session: Session,
    name: str,
    device_type: str,
    ip_address: str,
    status: str = "online",
) -> DeviceRow:
    device = DeviceRow(
        name=name,
        device_type=device_type,
        ip_address=ip_address,
        status=status,
    )
    session.add(device)
    session.flush()
    return device


def _add_test_alert(
    session: Session,
    device_id: int,
    message: str,
    timestamp: datetime,
) -> AlertRow:
    alert = AlertRow(
        device_id=device_id,
        message=message,
        timestamp=timestamp,
    )
    session.add(alert)
    session.flush()
    return alert


class TestAnalyticsRepositoryEmpty:
    def test_empty_database(self, session: Session) -> None:
        repo = AnalyticsRepository(session)
        analytics = repo.get_analytics()

        assert analytics.total_devices == 0
        assert analytics.online_count == 0
        assert analytics.offline_count == 0
        assert analytics.device_type_counts == []
        assert analytics.total_alerts == 0
        assert analytics.alerts_per_device == {}
        assert analytics.repeated_alert_devices == []
        assert analytics.latest_alerts == []


class TestAnalyticsRepositoryGrouped:
    def test_device_type_counts(self, session: Session) -> None:
        _add_test_device(session, "Router1", "router", "192.168.1.1", "online")
        _add_test_device(session, "Router2", "router", "192.168.1.2", "offline")
        _add_test_device(session, "Switch1", "switch", "192.168.1.3", "online")
        _add_test_device(session, "Server1", "server", "192.168.1.4", "online")
        session.commit()

        repo = AnalyticsRepository(session)
        analytics = repo.get_analytics()

        assert analytics.total_devices == 4
        assert analytics.online_count == 3
        assert analytics.offline_count == 1

        type_counts = {tc.device_type: tc for tc in analytics.device_type_counts}
        assert type_counts["router"].online_count == 1
        assert type_counts["router"].offline_count == 1
        assert type_counts["switch"].online_count == 1
        assert type_counts["switch"].offline_count == 0
        assert type_counts["server"].online_count == 1
        assert type_counts["server"].offline_count == 0

    def test_device_type_counts_sorted(self, session: Session) -> None:
        _add_test_device(session, "Server1", "server", "192.168.1.1")
        _add_test_device(session, "Router1", "router", "192.168.1.2")
        _add_test_device(session, "Switch1", "switch", "192.168.1.3")
        session.commit()

        repo = AnalyticsRepository(session)
        analytics = repo.get_analytics()

        type_names = [tc.device_type for tc in analytics.device_type_counts]
        assert type_names == ["router", "server", "switch"]


class TestAnalyticsRepositoryJoins:
    def test_alerts_per_device_no_alerts(self, session: Session) -> None:
        _add_test_device(session, "Device1", "router", "192.168.1.1")
        _add_test_device(session, "Device2", "switch", "192.168.1.2")
        _add_test_device(session, "Device3", "server", "192.168.1.3")
        session.commit()

        repo = AnalyticsRepository(session)
        analytics = repo.get_analytics()

        assert analytics.total_alerts == 0
        assert len(analytics.alerts_per_device) == 3
        assert analytics.alerts_per_device["Device1"] == 0
        assert analytics.alerts_per_device["Device2"] == 0
        assert analytics.alerts_per_device["Device3"] == 0

    def test_alerts_per_device_with_alerts(self, session: Session) -> None:
        device1 = _add_test_device(session, "Device1", "router", "192.168.1.1")
        device2 = _add_test_device(session, "Device2", "switch", "192.168.1.2")
        device3 = _add_test_device(session, "Device3", "server", "192.168.1.3")

        now = datetime.now(tz=timezone.utc)
        _add_test_alert(session, device1.device_id, "Alert 1", now)
        _add_test_alert(session, device2.device_id, "Alert 2", now)
        _add_test_alert(session, device2.device_id, "Alert 3", now)
        session.commit()

        repo = AnalyticsRepository(session)
        analytics = repo.get_analytics()

        assert analytics.total_alerts == 3
        assert analytics.alerts_per_device["Device1"] == 1
        assert analytics.alerts_per_device["Device2"] == 2
        assert analytics.alerts_per_device["Device3"] == 0


class TestAnalyticsRepositoryRepeated:
    def test_repeated_alert_devices(self, session: Session) -> None:
        device1 = _add_test_device(session, "Device1", "router", "192.168.1.1")
        device2 = _add_test_device(session, "Device2", "switch", "192.168.1.2")
        device3 = _add_test_device(session, "Device3", "server", "192.168.1.3")

        now = datetime.now(tz=timezone.utc)
        _add_test_alert(session, device1.device_id, "Alert 1", now)
        _add_test_alert(session, device2.device_id, "Alert 2", now)
        _add_test_alert(session, device2.device_id, "Alert 3", now)
        _add_test_alert(session, device3.device_id, "Alert 4", now)
        _add_test_alert(session, device3.device_id, "Alert 5", now)
        _add_test_alert(session, device3.device_id, "Alert 6", now)
        session.commit()

        repo = AnalyticsRepository(session)
        analytics = repo.get_analytics()

        repeated = analytics.repeated_alert_devices
        assert len(repeated) == 2

        repeated_by_name = {r.name: r for r in repeated}
        assert repeated_by_name["Device3"].alert_count == 3
        assert repeated_by_name["Device2"].alert_count == 2

    def test_repeated_alert_devices_ordered(self, session: Session) -> None:
        device1 = _add_test_device(session, "Device1", "router", "192.168.1.1")
        device2 = _add_test_device(session, "Device2", "switch", "192.168.1.2")

        now = datetime.now(tz=timezone.utc)
        _add_test_alert(session, device1.device_id, "Alert 1", now)
        _add_test_alert(session, device1.device_id, "Alert 2", now)
        _add_test_alert(session, device2.device_id, "Alert 3", now)
        _add_test_alert(session, device2.device_id, "Alert 4", now)
        _add_test_alert(session, device2.device_id, "Alert 5", now)
        session.commit()

        repo = AnalyticsRepository(session)
        analytics = repo.get_analytics()

        repeated = analytics.repeated_alert_devices
        assert len(repeated) == 2
        assert repeated[0].name == "Device2"
        assert repeated[0].alert_count == 3
        assert repeated[1].name == "Device1"
        assert repeated[1].alert_count == 2


class TestAnalyticsRepositoryLatest:
    def test_latest_alerts_no_alerts(self, session: Session) -> None:
        _add_test_device(session, "Device1", "router", "192.168.1.1")
        session.commit()

        repo = AnalyticsRepository(session)
        analytics = repo.get_analytics()

        assert analytics.latest_alerts == []

    def test_latest_alerts_per_device(self, session: Session) -> None:
        device1 = _add_test_device(session, "Device1", "router", "192.168.1.1")
        device2 = _add_test_device(session, "Device2", "switch", "192.168.1.2")
        device3 = _add_test_device(session, "Device3", "server", "192.168.1.3")

        from datetime import timedelta
        now = datetime.now(tz=timezone.utc)
        _add_test_alert(session, device1.device_id, "Alert 1 - Old", now - timedelta(seconds=2))
        _add_test_alert(session, device1.device_id, "Alert 1 - New", now)
        _add_test_alert(session, device2.device_id, "Alert 2 - New", now)
        _add_test_alert(session, device3.device_id, "Alert 3 - New", now)
        session.commit()

        repo = AnalyticsRepository(session)
        analytics = repo.get_analytics()

        latest = analytics.latest_alerts
        assert len(latest) >= 2
        messages = {lat.message for lat in latest}
        assert "Alert 1 - New" in messages
        assert "Alert 1 - Old" not in messages


class TestAnalyticsEndpoint:
    def test_get_analytics_empty(self, client: TestClient) -> None:
        response = client.get("/analytics/devices")
        assert response.status_code == 200
        data = response.json()

        assert data["total_devices"] == 0
        assert data["online_count"] == 0
        assert data["offline_count"] == 0
        assert data["device_type_counts"] == []
        assert data["total_alerts"] == 0
        assert data["alerts_per_device"] == {}
        assert data["repeated_alert_devices"] == []
        assert data["latest_alerts"] == []

    def test_get_analytics_with_devices(self, client: TestClient) -> None:
        client.post(
            "/devices",
            json={
                "name": "Router1",
                "device_type": "router",
                "ip_address": "192.168.1.1",
                "status": "online",
            },
        )
        client.post(
            "/devices",
            json={
                "name": "Router2",
                "device_type": "router",
                "ip_address": "192.168.1.2",
                "status": "offline",
            },
        )
        client.post(
            "/devices",
            json={
                "name": "Switch1",
                "device_type": "switch",
                "ip_address": "192.168.1.3",
                "status": "online",
            },
        )

        response = client.get("/analytics/devices")
        assert response.status_code == 200
        data = response.json()

        assert data["total_devices"] == 3
        assert data["online_count"] == 2
        assert data["offline_count"] == 1
        assert len(data["device_type_counts"]) == 2

        type_counts = {tc["device_type"]: tc for tc in data["device_type_counts"]}
        assert type_counts["router"]["online_count"] == 1
        assert type_counts["router"]["offline_count"] == 1
        assert type_counts["switch"]["online_count"] == 1

    def test_analytics_response_schema(self, client: TestClient) -> None:
        response = client.get("/analytics/devices")
        assert response.status_code == 200
        data = response.json()

        required_keys = {
            "total_devices",
            "online_count",
            "offline_count",
            "device_type_counts",
            "total_alerts",
            "alerts_per_device",
            "repeated_alert_devices",
            "latest_alerts",
        }
        assert required_keys.issubset(set(data.keys()))
