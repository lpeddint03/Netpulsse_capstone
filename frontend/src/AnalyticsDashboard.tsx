import React, { useState, useEffect } from 'react'
import { Analytics } from './api'
import { getAnalytics } from './api'

type AnalyticsDashboardProps = {
  refreshTrigger?: number
}

export const AnalyticsDashboard: React.FC<AnalyticsDashboardProps> = ({ refreshTrigger }) => {
  const [analytics, setAnalytics] = useState<Analytics | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const fetchAnalytics = async () => {
    setLoading(true)
    setError(null)
    try {
      const data = await getAnalytics()
      setAnalytics(data)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load analytics')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchAnalytics()
  }, [refreshTrigger])

  if (loading && !analytics) {
    return <div className="analytics-loading">Loading analytics...</div>
  }

  if (error && !analytics) {
    return <div className="analytics-error">Error: {error}</div>
  }

  if (!analytics) {
    return <div className="analytics-empty">No analytics data</div>
  }

  return (
    <div className="analytics-container">
      <div className="analytics-section">
        <h2>Device Analytics</h2>
        <div className="analytics-charts">
          {analytics.device_type_counts.map((typeCount) => (
            <div key={typeCount.device_type} className="device-type-chart">
              <div className="chart-title">{typeCount.device_type.toUpperCase()}</div>
              <div className="stacked-bar">
                <div
                  className="bar-segment online"
                  style={{
                    width: `${
                      ((typeCount.online_count + typeCount.offline_count) > 0
                        ? (typeCount.online_count /
                            (typeCount.online_count + typeCount.offline_count)) *
                          100
                        : 0)
                    }%`,
                  }}
                  title={`Online: ${typeCount.online_count}`}
                >
                  {typeCount.online_count > 0 && (
                    <span className="bar-label">{typeCount.online_count}</span>
                  )}
                </div>
                <div
                  className="bar-segment offline"
                  style={{
                    width: `${
                      ((typeCount.online_count + typeCount.offline_count) > 0
                        ? (typeCount.offline_count /
                            (typeCount.online_count + typeCount.offline_count)) *
                          100
                        : 0)
                    }%`,
                  }}
                  title={`Offline: ${typeCount.offline_count}`}
                >
                  {typeCount.offline_count > 0 && (
                    <span className="bar-label">{typeCount.offline_count}</span>
                  )}
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>

      <div className="analytics-section">
        <h2>Alert Analytics</h2>
        <div className="alert-stats">
          <div className="stat-card">
            <div className="stat-value">{analytics.total_alerts}</div>
            <div className="stat-label">Total Alerts</div>
          </div>
          <div className="stat-card">
            <div className="stat-value">{analytics.repeated_alert_devices.length}</div>
            <div className="stat-label">Devices with Repeated Alerts</div>
          </div>
        </div>

        {analytics.repeated_alert_devices.length > 0 && (
          <div className="repeated-alerts-section">
            <h3>Devices with Multiple Alerts (GROUP BY/HAVING)</h3>
            <div className="repeated-alerts-table">
              <div className="table-header">
                <div className="table-cell">Device Name</div>
                <div className="table-cell">Type</div>
                <div className="table-cell">Alert Count</div>
              </div>
              {analytics.repeated_alert_devices.map((device) => (
                <div key={device.device_id} className="table-row">
                  <div className="table-cell">{device.name}</div>
                  <div className="table-cell">{device.device_type}</div>
                  <div className="table-cell">
                    <span className="alert-badge">{device.alert_count}</span>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}

        {analytics.latest_alerts.length > 0 && (
          <div className="latest-alerts-section">
            <h3>Latest Alerts (Subquery with MAX timestamp)</h3>
            <div className="latest-alerts-cards">
              {analytics.latest_alerts.map((alert) => (
                <div key={`${alert.device_id}-${alert.timestamp}`} className="alert-card">
                  <div className="alert-device">{alert.name}</div>
                  <div className="alert-message">{alert.message}</div>
                  <div className="alert-time">
                    {new Date(alert.timestamp).toLocaleString()}
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}

        {analytics.total_alerts === 0 && (
          <div className="analytics-empty">
            No alerts yet. Run seed_alerts.py to generate demo data.
          </div>
        )}
      </div>
    </div>
  )
}
