#!/usr/bin/env python3
"""
Idempotent alert seed script for NetPulse Hands-on 7.

This script:
1. Backs up the database before making changes (optional)
2. Seeds demo alerts for demonstration of analytics
3. Ensures seed is idempotent (can be run multiple times without duplicating alerts)
4. Demonstrates JOIN, GROUP BY, HAVING, and latest-alert queries
"""

import shutil
import sys
from datetime import datetime, timezone, timedelta
from pathlib import Path

from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker

from app.db.database import Base
from app.db.models import DeviceRow, AlertRow


DB_PATH = Path("./netpulse.db")
BACKUP_PATH = Path("./netpulse_backup.db")

DEMO_ALERTS = [
    {
        "device_name": "Cisco-Core-Router-01",
        "device_type": "router",
        "message": "[DEMO] High CPU utilization detected",
        "timestamp_offset": timedelta(hours=-2),
    },
    {
        "device_name": "Cisco-Core-Router-01",
        "device_type": "router",
        "message": "[DEMO] Memory threshold exceeded",
        "timestamp_offset": timedelta(hours=-1),
    },
    {
        "device_name": "Office-Router-03",
        "device_type": "router",
        "message": "[DEMO] Interface down event",
        "timestamp_offset": timedelta(hours=-3),
    },
    {
        "device_name": "Floor-Switch-02",
        "device_type": "switch",
        "message": "[DEMO] VLAN misconfiguration detected",
        "timestamp_offset": timedelta(minutes=-30),
    },
]


def backup_database() -> None:
    if not DB_PATH.exists():
        print(f"⚠️  Database not found at {DB_PATH}")
        return

    if BACKUP_PATH.exists():
        print(f"✓ Backup already exists at {BACKUP_PATH}")
        return

    shutil.copy2(DB_PATH, BACKUP_PATH)
    print(f"✅ Database backed up to {BACKUP_PATH}")


def seed_alerts() -> None:
    engine = create_engine(
        f"sqlite:///{DB_PATH.absolute()}",
        connect_args={"check_same_thread": False},
    )
    Base.metadata.create_all(bind=engine)
    SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    session = SessionLocal()

    try:
        for alert_spec in DEMO_ALERTS:
            device = session.scalar(
                select(DeviceRow).where(
                    DeviceRow.name == alert_spec["device_name"]
                )
            )

            if device is None:
                print(
                    f"⚠️  Device '{alert_spec['device_name']}' not found. Skipping alert."
                )
                continue

            demo_message = alert_spec["message"]
            existing = session.scalar(
                select(AlertRow).where(
                    (AlertRow.device_id == device.device_id)
                    & (AlertRow.message == demo_message)
                )
            )

            if existing is not None:
                print(
                    f"✓ Alert already exists for {device.name}: '{demo_message}'"
                )
                continue

            now = datetime.now(tz=timezone.utc)
            alert_time = now + alert_spec["timestamp_offset"]

            alert = AlertRow(
                device_id=device.device_id,
                message=demo_message,
                timestamp=alert_time,
            )
            session.add(alert)
            print(f"✅ Seeded alert for {device.name}: '{demo_message}'")

        session.commit()
        print("\n✅ All demo alerts seeded successfully!")

    except Exception as e:
        session.rollback()
        print(f"❌ Error seeding alerts: {e}")
        raise
    finally:
        session.close()


def verify_analytics() -> None:
    from app.repositories.analytics_repository import AnalyticsRepository

    engine = create_engine(
        f"sqlite:///{DB_PATH.absolute()}",
        connect_args={"check_same_thread": False},
    )
    SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    session = SessionLocal()

    try:
        repo = AnalyticsRepository(session)
        analytics = repo.get_analytics()

        print("\n📊 ANALYTICS SUMMARY:")
        print(f"  Total devices: {analytics.total_devices}")
        print(f"  Total alerts: {analytics.total_alerts}")
        print(
            f"  Devices with repeated alerts: {len(analytics.repeated_alert_devices)}"
        )

        if analytics.repeated_alert_devices:
            print("\n  Repeated-alert devices (GROUP BY... HAVING COUNT(*) > 1):")
            for device in analytics.repeated_alert_devices:
                print(
                    f"    - {device.name} ({device.device_type}): {device.alert_count} alerts"
                )

        if analytics.latest_alerts:
            print("\n  Latest alerts per device (subquery with MAX timestamp):")
            for alert in analytics.latest_alerts[:5]:
                print(f"    - {alert.name}: {alert.message}")

    finally:
        session.close()


def cleanup_demo_alerts() -> None:
    engine = create_engine(
        f"sqlite:///{DB_PATH.absolute()}",
        connect_args={"check_same_thread": False},
    )
    SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    session = SessionLocal()

    try:
        for alert_spec in DEMO_ALERTS:
            device = session.scalar(
                select(DeviceRow).where(
                    DeviceRow.name == alert_spec["device_name"]
                )
            )

            if device is None:
                continue

            demo_message = alert_spec["message"]
            alerts_to_delete = session.scalars(
                select(AlertRow).where(
                    (AlertRow.device_id == device.device_id)
                    & (AlertRow.message == demo_message)
                )
            ).all()

            for alert in alerts_to_delete:
                session.delete(alert)
                print(f"🗑️  Deleted demo alert: {device.name} - '{demo_message}'")

        session.commit()
        print("\n✅ Demo alerts cleaned up successfully!")

    except Exception as e:
        session.rollback()
        print(f"❌ Error cleaning up alerts: {e}")
        raise
    finally:
        session.close()


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser(
        description="Seed demo alerts for NetPulse Hands-on 7 analytics demonstration"
    )
    parser.add_argument(
        "--backup",
        action="store_true",
        help="Backup the database before seeding (creates netpulse_backup.db)",
    )
    parser.add_argument(
        "--verify",
        action="store_true",
        help="Verify analytics after seeding",
    )
    parser.add_argument(
        "--cleanup",
        action="store_true",
        help="Remove all demo alerts and restore from backup",
    )

    args = parser.parse_args()

    if args.cleanup:
        print("🧹 Cleaning up demo alerts...\n")
        cleanup_demo_alerts()
        if BACKUP_PATH.exists():
            print(f"\n💡 To restore from backup: cp {BACKUP_PATH} {DB_PATH}")
        return

    if args.backup:
        backup_database()

    print("\n🌱 Seeding demo alerts...\n")
    seed_alerts()

    if args.verify:
        verify_analytics()

    print("\n💡 TIP: Run with --verify to see analytics after seeding")
    print("💡 TIP: Run with --cleanup to remove all demo alerts")


if __name__ == "__main__":
    main()
