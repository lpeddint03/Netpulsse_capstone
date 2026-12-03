from io import StringIO
from ipaddress import ip_address

from django.contrib import admin
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.core.management import call_command
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.test import TestCase
from django.urls import reverse

from .admin import DeviceAdmin
from .models import Device


def make_device(**overrides):
    values = {
        "device_id": "RTR001",
        "device_name": "Chennai Core Router",
        "device_type": Device.DeviceType.ROUTER,
        "ip_address": "10.8.1.1",
        "location": "Chennai",
    }
    values.update(overrides)
    return Device.objects.create(**values)


class DeviceModelTests(TestCase):
    def test_default_status_created_time_and_string(self):
        device = make_device()
        self.assertEqual(device.status, Device.Status.ONLINE)
        self.assertIsNotNone(device.created_at)
        self.assertEqual(str(device), "RTR001 - Chennai Core Router")

    def test_device_id_is_unique(self):
        make_device()
        with self.assertRaises(IntegrityError), transaction.atomic():
            make_device()

    def test_invalid_ip_and_choice_rejected_by_validation(self):
        device = make_device()
        device.ip_address = "not-an-address"
        device.device_type = "Firewall"
        device.status = "Unknown"
        with self.assertRaises(ValidationError) as caught:
            device.full_clean()
        self.assertEqual(
            set(caught.exception.message_dict),
            {"ip_address", "device_type", "status"},
        )

    def test_ipv6_address_is_valid(self):
        device = make_device(ip_address="fd00::8")
        device.full_clean()


class DeviceAdminTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.staff = get_user_model().objects.create_user(
            username="test-operator", is_staff=True,
        )
        cls.staff.user_permissions.set(Permission.objects.filter(
            content_type__app_label="devices", content_type__model="device",
        ))

    def test_admin_registration_and_configuration(self):
        self.assertTrue(admin.site.is_registered(Device))
        model_admin = admin.site.get_model_admin(Device)
        self.assertIsInstance(model_admin, DeviceAdmin)
        self.assertEqual(model_admin.search_fields, ("device_id", "device_name", "ip_address"))
        self.assertEqual(model_admin.list_filter, ("device_type", "status"))
        self.assertEqual(model_admin.ordering, ("device_id",))

    def test_staff_admin_add_change_delete_and_controls(self):
        self.client.force_login(self.staff)
        self.assertContains(self.client.get(reverse("admin:index")), "Devices")
        add_url = reverse("admin:devices_device_add")
        self.assertContains(self.client.get(add_url), "Save and add another")
        data = {
            "device_id": "TEST001", "device_name": "Test Router",
            "device_type": "Router", "ip_address": "10.8.9.1",
            "status": "Online", "location": "Chennai", "_save": "Save",
        }
        response = self.client.post(add_url, data)
        self.assertRedirects(response, reverse("admin:devices_device_changelist"))
        device = Device.objects.get(device_id="TEST001")
        change_url = reverse("admin:devices_device_change", args=[device.pk])
        self.assertContains(self.client.get(change_url), "Delete")
        self.client.post(change_url, {**data, "device_name": "Updated Router"})
        device.refresh_from_db()
        self.assertEqual(device.device_name, "Updated Router")
        delete_url = reverse("admin:devices_device_delete", args=[device.pk])
        self.assertContains(self.client.get(delete_url), "Are you sure")
        self.client.post(delete_url, {"post": "yes"})
        self.assertFalse(Device.objects.exists())

    def test_admin_search_and_status_type_filters(self):
        make_device()
        make_device(
            device_id="SWT001", device_name="Bengaluru Access Switch",
            device_type="Switch", status="Offline", ip_address="10.8.2.2",
        )
        self.client.force_login(self.staff)
        url = reverse("admin:devices_device_changelist")
        for params, expected in (
            ({"q": "10.8.1"}, ["RTR001"]),
            ({"q": "rtr001"}, ["RTR001"]),
            ({"q": "Access"}, ["SWT001"]),
            ({"device_type__exact": "Switch", "status__exact": "Offline"}, ["SWT001"]),
        ):
            with self.subTest(params=params):
                response = self.client.get(url, params)
                self.assertEqual(
                    list(response.context["cl"].queryset.values_list("device_id", flat=True)),
                    expected,
                )


class DashboardTests(TestCase):
    def test_empty_dashboard_and_inventory(self):
        response = self.client.get(reverse("devices:dashboard"))
        self.assertEqual(response.context["totals"], {
            "total": 0, "online": 0, "offline": 0, "locations": 0,
        })
        self.assertContains(response, "No devices yet")
        self.assertContains(
            self.client.get(reverse("devices:device_list")), "No devices found",
        )

    def test_dashboard_totals_are_orm_backed(self):
        make_device()
        make_device(device_id="SW001", status="Offline")
        make_device(device_id="SRV001", location="Mumbai")
        response = self.client.get(reverse("devices:dashboard"))
        self.assertEqual(response.context["totals"], {
            "total": 3, "online": 2, "offline": 1, "locations": 2,
        })

    def test_add_device_reverses_to_protected_admin_form(self):
        add_url = reverse("admin:devices_device_add")
        self.assertContains(self.client.get(reverse("devices:dashboard")), add_url)
        self.assertContains(self.client.get(reverse("devices:device_list")), add_url)
        self.assertRedirects(
            self.client.get(add_url),
            f'{reverse("admin:login")}?next={add_url}',
        )


class InventoryTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        make_device()
        make_device(
            device_id="SW001", device_name="Mumbai Access Switch",
            device_type="Switch", status="Offline", location="Mumbai",
            ip_address="10.8.2.1",
        )
        make_device(
            device_id="SRV001", device_name="Chennai App Server",
            device_type="Server", location="Chennai", ip_address="10.8.3.1",
        )

    def test_inventory_lists_all_fields(self):
        response = self.client.get(reverse("devices:device_list"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context["devices"]), 3)
        for value in ("RTR001", "Chennai Core Router", "Router", "10.8.1.1", "Online", "Chennai", "Created"):
            self.assertContains(response, value)

    def test_search_each_supported_field_case_insensitively(self):
        for search, expected in (
            ("core", ["RTR001"]), ("rtr001", ["RTR001"]),
            ("10.8.2", ["SW001"]), ("mUMBAi", ["SW001"]),
        ):
            with self.subTest(search=search):
                response = self.client.get(reverse("devices:device_list"), {"q": search})
                self.assertEqual(
                    list(response.context["devices"].values_list("device_id", flat=True)),
                    expected,
                )

    def test_type_status_and_combined_filters(self):
        for params, expected in (
            ({"status": "Online"}, ["RTR001", "SRV001"]),
            ({"device_type": "Switch"}, ["SW001"]),
            ({"q": "Mumbai", "device_type": "Switch", "status": "Offline"}, ["SW001"]),
            ({"device_type": "Router", "status": "Offline"}, []),
            ({"device_type": "unrecognized"}, []),
        ):
            with self.subTest(params=params):
                response = self.client.get(reverse("devices:device_list"), params)
                self.assertEqual(
                    list(response.context["devices"].values_list("device_id", flat=True)),
                    expected,
                )

    def test_filters_preserve_escaped_search_and_clear_link(self):
        query = '<script>alert("x")</script>'
        response = self.client.get(reverse("devices:device_list"), {
            "q": query, "device_type": "Router", "status": "Offline",
        })
        self.assertNotContains(response, query)
        self.assertContains(response, "&lt;script&gt;")
        self.assertContains(response, 'value="Router" selected')
        self.assertContains(response, 'value="Offline" selected')
        self.assertContains(response, f'href="{reverse("devices:device_list")}">Clear filters')
        self.assertContains(response, "No devices found")
        self.assertEqual(Device.objects.count(), 3)


class SeedDevicesTests(TestCase):
    def seed(self):
        output = StringIO()
        call_command("seed_devices", stdout=output)
        return output.getvalue()

    def test_fresh_seed_has_exact_counts_and_valid_data(self):
        self.assertIn("Created: 15 | Existing: 0 | Current total: 15", self.seed())
        self.assertEqual(Device.objects.count(), 15)
        self.assertEqual(Device.objects.filter(status="Online").count(), 11)
        self.assertEqual(Device.objects.filter(status="Offline").count(), 4)
        self.assertSetEqual(set(Device.objects.values_list("location", flat=True)), {
            "Chennai", "Bengaluru", "Hyderabad", "Coimbatore", "Mumbai",
        })
        for device_type in Device.DeviceType.values:
            self.assertEqual(Device.objects.filter(device_type=device_type).count(), 5)
        for device in Device.objects.all():
            device.full_clean()
            self.assertTrue(ip_address(device.ip_address).is_private)
        totals = self.client.get(reverse("devices:dashboard")).context["totals"]
        self.assertEqual(totals, {"total": 15, "online": 11, "offline": 4, "locations": 5})

    def test_second_seed_changes_no_records(self):
        self.seed()
        before = list(Device.objects.values())
        self.assertIn("Created: 0 | Existing: 15 | Current total: 15", self.seed())
        self.assertEqual(list(Device.objects.values()), before)

    def test_conflicting_and_unrelated_learner_records_are_preserved(self):
        original = make_device(
            device_name="Learner Custom Router", status="Offline", location="Pune",
        )
        unrelated = make_device(device_id="LEARNER001", device_name="Manual Device")
        before = list(Device.objects.values())
        self.assertIn("Created: 14 | Existing: 1 | Current total: 16", self.seed())
        self.assertEqual(
            list(Device.objects.filter(pk__in=[original.pk, unrelated.pk]).values()),
            before,
        )

    def test_seeded_inventory_filters(self):
        self.seed()
        for params, count in (
            ({"q": "Chennai"}, 3),
            ({"status": "Offline"}, 4),
            ({"device_type": "Server"}, 5),
            ({"device_type": "Server", "status": "Offline"}, 2),
        ):
            with self.subTest(params=params):
                response = self.client.get(reverse("devices:device_list"), params)
                self.assertEqual(len(response.context["devices"]), count)
