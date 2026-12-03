from typing import Optional, Union, Protocol

from app.models import (
    AlertResponse,
    DeviceCreate,
    DeviceResponse,
    DeviceStatus,
    DeviceType,
    StatusUpdate,
)


class DeviceRepository(Protocol):
    def add_device(self, data: Union[DeviceCreate, DeviceResponse]) -> DeviceResponse: ...

    def list_devices(
        self,
        status: Optional[DeviceStatus] = None,
        device_type: Optional[DeviceType] = None,
        search: Optional[str] = None,
        limit: Optional[int] = None,
        offset: Optional[int] = None,
    ) -> list[DeviceResponse]: ...

    def get_device(self, device_id: int) -> Optional[DeviceResponse]: ...

    def update_status(
        self, device_id: int, data: StatusUpdate
    ) -> Optional[DeviceResponse]: ...

    def save_alert(self, alert: AlertResponse) -> AlertResponse: ...

    def list_alerts(self) -> list[AlertResponse]: ...

    def delete_device(self, device_id: int) -> Optional[DeviceResponse]: ...