from datetime import datetime, timezone
from typing import Union

from sqlalchemy import func, select, and_, desc, case
from sqlalchemy.orm import Session

from app.db.models import AlertRow, DeviceRow
from app.models import (
    AnalyticsResponse,
    DeviceTypeCount,
    RepeatedAlertDevice,
    LatestAlert,
)


class AnalyticsRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def get_analytics(self) -> AnalyticsResponse:
        total_devices = self._get_total_devices()
        online_count = self._get_online_count()
        offline_count = self._get_offline_count()
        device_type_counts = self._get_device_type_counts()
        total_alerts = self._get_total_alerts()
        alerts_per_device = self._get_alerts_per_device()
        repeated_alert_devices = self._get_repeated_alert_devices()
        latest_alerts = self._get_latest_alerts()

        return AnalyticsResponse(
            total_devices=total_devices,
            online_count=online_count,
            offline_count=offline_count,
            device_type_counts=device_type_counts,
            total_alerts=total_alerts,
            alerts_per_device=alerts_per_device,
            repeated_alert_devices=repeated_alert_devices,
            latest_alerts=latest_alerts,
        )

    def _get_total_devices(self) -> int:
        result = self._session.scalar(
            select(func.count(DeviceRow.device_id))
        )
        return result or 0

    def _get_online_count(self) -> int:
        result = self._session.scalar(
            select(func.count(DeviceRow.device_id)).where(
                DeviceRow.status == "online"
            )
        )
        return result or 0

    def _get_offline_count(self) -> int:
        result = self._session.scalar(
            select(func.count(DeviceRow.device_id)).where(
                DeviceRow.status == "offline"
            )
        )
        return result or 0

    def _get_device_type_counts(self) -> list[DeviceTypeCount]:
        statement = select(
            DeviceRow.device_type,
            func.count(
                func.nullif(
                    case(
                        (DeviceRow.status == "online", DeviceRow.device_id),
                        else_=None,
                    ),
                    None,
                )
            ).label("online_count"),
            func.count(
                func.nullif(
                    case(
                        (DeviceRow.status == "offline", DeviceRow.device_id),
                        else_=None,
                    ),
                    None,
                )
            ).label("offline_count"),
        ).group_by(DeviceRow.device_type).order_by(DeviceRow.device_type)

        rows = self._session.execute(statement).all()
        return [
            DeviceTypeCount(
                device_type=row[0],
                online_count=int(row[1] or 0),
                offline_count=int(row[2] or 0),
            )
            for row in rows
        ]

    def _get_total_alerts(self) -> int:
        result = self._session.scalar(
            select(func.count(AlertRow.alert_id))
        )
        return result or 0

    def _get_alerts_per_device(self) -> dict[str, int]:
        statement = select(
            DeviceRow.device_id,
            DeviceRow.name,
            func.count(AlertRow.alert_id).label("alert_count"),
        ).join(
            AlertRow,
            AlertRow.device_id == DeviceRow.device_id,
            isouter=True,
        ).group_by(
            DeviceRow.device_id,
            DeviceRow.name,
        ).order_by(DeviceRow.device_id)

        rows = self._session.execute(statement).all()
        return {str(row[1]): int(row[2] or 0) for row in rows}

    def _get_repeated_alert_devices(self) -> list[RepeatedAlertDevice]:
        statement = select(
            DeviceRow.device_id,
            DeviceRow.name,
            DeviceRow.device_type,
            func.count(AlertRow.alert_id).label("alert_count"),
        ).join(
            AlertRow,
            AlertRow.device_id == DeviceRow.device_id,
        ).group_by(
            DeviceRow.device_id,
            DeviceRow.name,
            DeviceRow.device_type,
        ).having(
            func.count(AlertRow.alert_id) > 1
        ).order_by(desc(func.count(AlertRow.alert_id)))

        rows = self._session.execute(statement).all()
        return [
            RepeatedAlertDevice(
                device_id=row[0],
                name=row[1],
                device_type=row[2],
                alert_count=int(row[3]),
            )
            for row in rows
        ]

    def _get_latest_alerts(self, limit: int = 5) -> list[LatestAlert]:
        subquery = (
            select(AlertRow.alert_id)
            .where(
                AlertRow.device_id == DeviceRow.device_id
            )
            .order_by(desc(AlertRow.timestamp))
            .limit(1)
            .correlate(DeviceRow)
            .scalar_subquery()
        )

        statement = select(
            DeviceRow.device_id,
            DeviceRow.name,
            AlertRow.message,
            AlertRow.timestamp,
        ).join(
            AlertRow,
            and_(
                AlertRow.device_id == DeviceRow.device_id,
                AlertRow.alert_id == subquery,
            ),
        ).order_by(desc(AlertRow.timestamp)).limit(limit)

        rows = self._session.execute(statement).all()
        return [
            LatestAlert(
                device_id=row[0],
                name=row[1],
                message=row[2],
                timestamp=self._ensure_timezone(row[3]),
            )
            for row in rows
        ]

    @staticmethod
    def _ensure_timezone(dt: datetime) -> datetime:
        if dt.tzinfo is None:
            return dt.replace(tzinfo=timezone.utc)
        return dt
