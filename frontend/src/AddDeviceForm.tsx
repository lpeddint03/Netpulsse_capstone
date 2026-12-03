import { useState } from 'react'
import { Plus, X } from 'lucide-react'
import { createDevice, DeviceCreate, DeviceType } from './api'

type AddDeviceFormProps = {
  onSuccess: () => void
  onCancel: () => void
}

export function AddDeviceForm({ onSuccess, onCancel }: AddDeviceFormProps) {
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [name, setName] = useState('')
  const [deviceType, setDeviceType] = useState<DeviceType>('router')
  const [ipAddress, setIpAddress] = useState('')

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setError('')

    if (!name.trim()) {
      setError('Device name is required')
      return
    }
    if (!ipAddress.trim()) {
      setError('IP address is required')
      return
    }

    setLoading(true)
    try {
      const device: DeviceCreate = {
        name: name.trim(),
        device_type: deviceType,
        ip_address: ipAddress.trim(),
        status: 'online',
      }
      await createDevice(device)
      setName('')
      setIpAddress('')
      setDeviceType('router')
      onSuccess()
    } catch (err) {
      const message = err instanceof Error ? err.message : 'Failed to create device'
      setError(message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="add-device-modal-overlay" onClick={onCancel}>
      <div className="add-device-modal" onClick={(e) => e.stopPropagation()}>
        <div className="add-device-modal-header">
          <h2>Add Device</h2>
          <button
            type="button"
            onClick={onCancel}
            className="add-device-close"
            aria-label="Close form"
          >
            <X size={20} />
          </button>
        </div>

        <form onSubmit={handleSubmit} className="add-device-form">
          {error && (
            <div className="form-error" role="alert">
              {error}
            </div>
          )}

          <div className="form-group">
            <label htmlFor="device-name">Device Name *</label>
            <input
              id="device-name"
              type="text"
              value={name}
              onChange={(e) => setName(e.target.value)}
              placeholder="e.g., Core-Router-01"
              disabled={loading}
              maxLength={100}
              required
            />
          </div>

          <div className="form-group">
            <label htmlFor="device-type">Device Type *</label>
            <select
              id="device-type"
              value={deviceType}
              onChange={(e) => setDeviceType(e.target.value as DeviceType)}
              disabled={loading}
              required
            >
              <option value="router">Router</option>
              <option value="switch">Switch</option>
              <option value="server">Server</option>
            </select>
          </div>

          <div className="form-group">
            <label htmlFor="device-ip">IP Address *</label>
            <input
              id="device-ip"
              type="text"
              value={ipAddress}
              onChange={(e) => setIpAddress(e.target.value)}
              placeholder="e.g., 192.168.1.1"
              disabled={loading}
              required
            />
          </div>

          <div className="form-actions">
            <button
              type="button"
              onClick={onCancel}
              disabled={loading}
              className="btn-cancel"
            >
              Cancel
            </button>
            <button
              type="submit"
              disabled={loading || !name.trim() || !ipAddress.trim()}
              className="btn-submit"
            >
              {loading ? 'Creating...' : 'Add Device'}
            </button>
          </div>
        </form>
      </div>
    </div>
  )
}

type AddDeviceButtonProps = {
  onClick: () => void
  disabled?: boolean
}

export function AddDeviceButton({ onClick, disabled }: AddDeviceButtonProps) {
  return (
    <button
      type="button"
      onClick={onClick}
      disabled={disabled}
      className="add-device-button"
      title="Add a new device"
      aria-label="Add a new device"
    >
      <Plus size={16} />
      <span>Add Device</span>
    </button>
  )
}
