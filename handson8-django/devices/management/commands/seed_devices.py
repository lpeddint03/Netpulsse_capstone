from django.core.management.base import BaseCommand
from django.db import transaction

from devices.models import Device


DEMO_DEVICES = (
    ("RTR001", "Chennai Core Router", "Router", "10.8.1.1", "Online", "Chennai"),
    ("RTR002", "Bengaluru Edge Router", "Router", "10.8.2.1", "Online", "Bengaluru"),
    ("RTR003", "Hyderabad Branch Router", "Router", "10.8.3.1", "Offline", "Hyderabad"),
    ("RTR004", "Coimbatore WAN Router", "Router", "10.8.4.1", "Online", "Coimbatore"),
    ("RTR005", "Mumbai Gateway Router", "Router", "10.8.5.1", "Online", "Mumbai"),
    ("SWT001", "Chennai Access Switch", "Switch", "10.8.1.2", "Online", "Chennai"),
    ("SWT002", "Bengaluru Core Switch", "Switch", "10.8.2.2", "Offline", "Bengaluru"),
    ("SWT003", "Hyderabad Access Switch", "Switch", "10.8.3.2", "Online", "Hyderabad"),
    ("SWT004", "Coimbatore Lab Switch", "Switch", "10.8.4.2", "Online", "Coimbatore"),
    ("SWT005", "Mumbai Distribution Switch", "Switch", "10.8.5.2", "Online", "Mumbai"),
    ("SRV001", "Chennai Application Server", "Server", "10.8.1.10", "Online", "Chennai"),
    ("SRV002", "Bengaluru Database Server", "Server", "10.8.2.10", "Online", "Bengaluru"),
    ("SRV003", "Hyderabad Backup Server", "Server", "10.8.3.10", "Offline", "Hyderabad"),
    ("SRV004", "Coimbatore Monitoring Server", "Server", "10.8.4.10", "Online", "Coimbatore"),
    ("SRV005", "Mumbai Mail Server", "Server", "10.8.5.10", "Offline", "Mumbai"),
)


class Command(BaseCommand):
    help = "Create 15 demo devices without overwriting existing device IDs."

    @transaction.atomic
    def handle(self, *args, **options):
        created_count = 0
        for device_id, name, device_type, ip, status, location in DEMO_DEVICES:
            _, created = Device.objects.get_or_create(
                device_id=device_id,
                defaults={
                    "device_name": name,
                    "device_type": device_type,
                    "ip_address": ip,
                    "status": status,
                    "location": location,
                },
            )
            created_count += int(created)
        self.stdout.write(self.style.SUCCESS(
            f"Created: {created_count} | Existing: {len(DEMO_DEVICES) - created_count}"
            f" | Current total: {Device.objects.count()}"
        ))
