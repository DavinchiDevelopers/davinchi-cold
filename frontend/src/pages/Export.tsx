import { useEffect, useState } from 'react'
import { Table, Select, Button, Space, Tag } from 'antd'
import { DownloadOutlined } from '@ant-design/icons'
import type { ColumnsType } from 'antd/es/table'
import { getLeads, exportCsvUrl, type Lead } from '../api'

const { Option } = Select

const STATUS_COLOR: Record<string, string> = {
  new: 'blue', contacted: 'orange', replied: 'green',
  no_answer: 'default', not_interested: 'red',
}

export default function Export() {
  const [leads, setLeads] = useState<Lead[]>([])
  const [total, setTotal] = useState(0)
  const [statusFilter, setStatusFilter] = useState<string>('')
  const [countryFilter, setCountryFilter] = useState<string>('')
  const [loading, setLoading] = useState(false)

  const load = async () => {
    setLoading(true)
    const params: Record<string, any> = { limit: 500 }
    if (statusFilter) params.status = statusFilter
    if (countryFilter) params.country_code = countryFilter
    const data = await getLeads(params)
    setLeads(data.items)
    setTotal(data.total)
    setLoading(false)
  }

  useEffect(() => { load() }, [statusFilter, countryFilter])

  const exportParams: Record<string, string> = {}
  if (statusFilter) exportParams.status = statusFilter
  if (countryFilter) exportParams.country_code = countryFilter

  const columns: ColumnsType<Lead> = [
    { title: 'Name', dataIndex: 'name', width: 200, render: v => <span style={{ fontWeight: 600, fontSize: 13 }}>{v}</span> },
    { title: 'Phone', dataIndex: 'phone', width: 150, render: v => <span style={{ fontFamily: 'monospace', fontSize: 12 }}>{v || '—'}</span> },
    { title: 'City', dataIndex: 'city', width: 120 },
    { title: 'Country', dataIndex: 'country_code', width: 80, render: v => v?.toUpperCase() },
    { title: 'Category', dataIndex: 'category', width: 160, render: v => <span style={{ color: '#888', fontSize: 12 }}>{v}</span> },
    { title: 'Website', dataIndex: 'website', width: 180, render: v => v ? <a href={v} target="_blank" rel="noreferrer" style={{ fontSize: 12 }}>{v.replace(/^https?:\/\//, '')}</a> : '—' },
    { title: 'Rating', dataIndex: 'rating', width: 70 },
    { title: 'Status', dataIndex: 'status', width: 120, render: v => <Tag color={STATUS_COLOR[v] ?? 'default'} style={{ borderRadius: 999 }}>{v}</Tag> },
    { title: 'Source', dataIndex: 'source', width: 80, render: v => <span style={{ fontSize: 11, color: '#aaa' }}>{v}</span> },
    { title: 'Added', dataIndex: 'created_at', width: 100, render: v => <span style={{ fontSize: 12, color: '#aaa' }}>{v?.slice(0, 10)}</span> },
  ]

  return (
    <div>
      <div className="page-header">
        <h2>Export</h2>
        <p>Download your leads as CSV</p>
      </div>

      <div className="stat-card" style={{ padding: '16px 20px', marginBottom: 16 }}>
        <div style={{ display: 'flex', gap: 12, alignItems: 'center', flexWrap: 'wrap' }}>
          <Select
            placeholder="All statuses"
            allowClear
            style={{ width: 180 }}
            value={statusFilter || undefined}
            onChange={v => setStatusFilter(v ?? '')}
          >
            {['new', 'contacted', 'replied', 'no_answer', 'not_interested'].map(s => (
              <Option key={s} value={s}>{s}</Option>
            ))}
          </Select>
          <Select
            placeholder="All countries"
            allowClear
            style={{ width: 180 }}
            value={countryFilter || undefined}
            onChange={v => setCountryFilter(v ?? '')}
          >
            {['ru', 'tr', 'ae', 'sa', 'eg', 'kz'].map(c => (
              <Option key={c} value={c}>{c.toUpperCase()}</Option>
            ))}
          </Select>
          <div style={{ marginLeft: 'auto' }}>
            <Space>
              <span style={{ fontSize: 13, color: '#888' }}>{total} records</span>
              <Button
                type="primary"
                icon={<DownloadOutlined />}
                href={exportCsvUrl(exportParams)}
                style={{ fontWeight: 600 }}
              >
                Download CSV
              </Button>
            </Space>
          </div>
        </div>
      </div>

      <div className="stat-card" style={{ padding: 0, overflow: 'hidden' }}>
        <Table
          dataSource={leads}
          columns={columns}
          rowKey="id"
          loading={loading}
          size="small"
          pagination={{ pageSize: 50, showTotal: t => `${t} leads` }}
          scroll={{ x: 1200 }}
          style={{ borderRadius: 0 }}
        />
      </div>
    </div>
  )
}
