export type Device = {
  device_id: number
  name: string
  device_type: 'router' | 'switch' | 'server'
  ip_address: string
  status: 'online' | 'offline'
}

export type DeviceCreate = {
  name: string
  device_type: 'router' | 'switch' | 'server'
  ip_address: string
  status?: 'online' | 'offline'
}

export type DeviceSummary = {
  total_devices: number
  online_count: number
  offline_count: number
  device_types: Array<'router' | 'switch' | 'server'>
}

export type DeviceStatus = 'online' | 'offline'
export type DeviceType = 'router' | 'switch' | 'server'

export type DeviceTypeCount = {
  device_type: DeviceType
  online_count: number
  offline_count: number
}

export type RepeatedAlertDevice = {
  device_id: number
  name: string
  device_type: DeviceType
  alert_count: number
}

export type LatestAlert = {
  device_id: number
  name: string
  message: string
  timestamp: string
}

export type Analytics = {
  total_devices: number
  online_count: number
  offline_count: number
  device_type_counts: DeviceTypeCount[]
  total_alerts: number
  alerts_per_device: Record<string, number>
  repeated_alert_devices: RepeatedAlertDevice[]
  latest_alerts: LatestAlert[]
}

class ApiError extends Error {
  constructor(
    public status: number,
    public detail: string,
  ) {
    super(detail)
    this.name = 'ApiError'
  }
}

export async function listDevices(
  status?: DeviceStatus | null,
  deviceType?: DeviceType | null,
  search?: string | null,
): Promise<Device[]> {
  const params = new URLSearchParams()
  if (search) params.append('search', search)
  if (status) params.append('status', status)
  if (deviceType) params.append('device_type', deviceType)

  const query = params.toString()
  const url = `/devices${query ? '?' + query : ''}`

  const response = await fetch(url)
  if (!response.ok) {
    const error = await response.json()
    throw new ApiError(response.status, error.detail || 'Failed to list devices')
  }

  const data: unknown = await response.json()
  if (!Array.isArray(data)) {
    throw new Error('Invalid API response: expected array of devices')
  }

  return data as Device[]
}

export async function createDevice(device: DeviceCreate): Promise<Device> {
  const response = await fetch('/devices', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(device),
  })

  if (!response.ok) {
    const error = await response.json()
    throw new ApiError(response.status, error.detail || 'Failed to create device')
  }

  const data: unknown = await response.json()
  if (typeof data !== 'object' || data === null || !('device_id' in data)) {
    throw new Error('Invalid API response: expected device object')
  }

  return data as Device
}

export async function getDeviceSummary(): Promise<DeviceSummary> {
  const response = await fetch('/devices/summary')
  if (!response.ok) {
    const error = await response.json()
    throw new ApiError(response.status, error.detail || 'Failed to get device summary')
  }

  const data: unknown = await response.json()
  if (typeof data !== 'object' || data === null || !('total_devices' in data)) {
    throw new Error('Invalid API response: expected summary object')
  }

  return data as DeviceSummary
}

export async function getAnalytics(): Promise<Analytics> {
  const response = await fetch('/analytics/devices')
  if (!response.ok) {
    const error = await response.json()
    throw new ApiError(response.status, error.detail || 'Failed to get analytics')
  }

  const data: unknown = await response.json()
  if (typeof data !== 'object' || data === null || !('total_devices' in data)) {
    throw new Error('Invalid API response: expected analytics object')
  }

  return data as Analytics
}
