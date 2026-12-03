import { Search, X } from 'lucide-react'
import { DeviceStatus, DeviceType } from './api'

type SearchAndFilterProps = {
  search: string
  onSearchChange: (search: string) => void
  status: DeviceStatus | null
  onStatusChange: (status: DeviceStatus | null) => void
  deviceType: DeviceType | null
  onDeviceTypeChange: (deviceType: DeviceType | null) => void
  onClearFilters: () => void
  disabled?: boolean
}

export function SearchAndFilter({
  search,
  onSearchChange,
  status,
  onStatusChange,
  deviceType,
  onDeviceTypeChange,
  onClearFilters,
  disabled,
}: SearchAndFilterProps) {
  const hasActiveFilters = search || status || deviceType

  return (
    <div className="search-filter-container">
      <div className="search-box">
        <Search size={16} className="search-icon" aria-hidden="true" />
        <input
          type="text"
          placeholder="Search by device name or IP address..."
          value={search}
          onChange={(e) => onSearchChange(e.target.value)}
          disabled={disabled}
          className="search-input"
          aria-label="Search devices"
        />
      </div>

      <div className="filter-group">
        <select
          value={status || ''}
          onChange={(e) => onStatusChange((e.target.value as DeviceStatus) || null)}
          disabled={disabled}
          className="filter-select"
          aria-label="Filter by status"
        >
          <option value="">All Status</option>
          <option value="online">Online</option>
          <option value="offline">Offline</option>
        </select>

        <select
          value={deviceType || ''}
          onChange={(e) => onDeviceTypeChange((e.target.value as DeviceType) || null)}
          disabled={disabled}
          className="filter-select"
          aria-label="Filter by device type"
        >
          <option value="">All Types</option>
          <option value="router">Router</option>
          <option value="switch">Switch</option>
          <option value="server">Server</option>
        </select>

        {hasActiveFilters && (
          <button
            type="button"
            onClick={onClearFilters}
            disabled={disabled}
            className="btn-clear-filters"
            aria-label="Clear all filters"
          >
            <X size={14} />
            Clear Filters
          </button>
        )}
      </div>
    </div>
  )
}
