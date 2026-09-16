import React, { useEffect, useState, useCallback } from 'react'
import {
  Table, Select, Input, Button, Tag, Tooltip, Space,
  Drawer, Form, message, Popover, Badge, Progress,
} from 'antd'
import type { ColumnsType } from 'antd/es/table'
import {
  LinkOutlined, SearchOutlined, FilterOutlined,
  EditOutlined, CheckOutlined, ThunderboltOutlined,
  PhoneOutlined, WhatsAppOutlined, InstagramOutlined,
  FacebookOutlined, GlobalOutlined, ClockCircleOutlined,
  EnvironmentOutlined, CompassOutlined, MailOutlined,
  DownloadOutlined, FilePdfOutlined, FileTextOutlined,
} from '@ant-design/icons'
import {
  getLeads, updateLead, markReplied, enrichLead, enrichBatch, enrichBatchStatus,
  type Lead,
} from '../api'

async function fetchNiches(): Promise<{ key: string; label: string }[]> {
  const r = await fetch('/api/niches')
  if (!r.ok) return []
  const d = await r.json()
  return Object.entries(d).map(([key, val]: any) => ({ key, label: val.label }))
}

const { Option } = Select

function InfoRow({ icon, children }: { icon: React.ReactNode; children: React.ReactNode }) {
  return (
    <div style={{ display: 'flex', gap: 10, alignItems: 'flex-start' }}>
      <span style={{ fontSize: 15, flexShrink: 0, paddingTop: 1, lineHeight: 1 }}>{icon}</span>
      <span style={{ flex: 1, minWidth: 0 }}>{children}</span>
    </div>
  )
}

const STATUS_COLOR: Record<string, string> = {
  new: 'blue',
  contacted: 'orange',
  replied: 'cyan',
  interested: 'purple',
  closed: 'green',
  no_contact: 'default',
  has_website: 'default',
  rejected: 'red',
}
const STATUS_LABEL: Record<string, string> = {
  new: 'New',
  contacted: 'Contacted',
  replied: 'Replied',
  interested: 'Interested',
  closed: 'Closed',
  no_contact: 'No contact',
  has_website: 'Has website',
  rejected: 'Rejected',
}
const STATUSES = ['new', 'contacted', 'replied', 'interested', 'closed', 'no_contact', 'has_website', 'rejected']

const COUNTRIES = ['ru', 'by', 'tr', 'ae', 'sa', 'eg', 'kz', 'uz', 'ie']
const COUNTRY_NAMES: Record<string, string> = {
  ru: 'Russia', by: 'Belarus', tr: 'Turkey', ae: 'UAE', sa: 'Saudi Arabia', eg: 'Egypt', kz: 'Kazakhstan',
  uz: 'Uzbekistan', ie: 'Ireland',
}

export default function Leads() {
  const [leads, setLeads] = useState<Lead[]>([])
  const [total, setTotal] = useState(0)
  const [loading, setLoading] = useState(false)
  const [search, setSearch] = useState('')
  const [statusFilter, setStatusFilter] = useState<string | undefined>()
  const [countryFilter, setCountryFilter] = useState<string | undefined>()
  const [categoryFilter, setCategoryFilter] = useState<string | undefined>()
  const [phoneFilter, setPhoneFilter] = useState(false)
  const [noWebsiteFilter, setNoWebsiteFilter] = useState(false)
  const [filtersOpen, setFiltersOpen] = useState(false)
  const [editLead, setEditLead] = useState<Lead | null>(null)
  const [editForm] = Form.useForm()
  const [page, setPage] = useState(1)
  const [niches, setNiches] = useState<{ key: string; label: string }[]>([])
  const [enriching, setEnriching] = useState(false)
  const [enrichingId, setEnrichingId] = useState<number | null>(null)
  const [batchJob, setBatchJob] = useState<{ job_id: string; done: number; total: number; log?: string[] } | null>(null)
  const batchPollRef = React.useRef<ReturnType<typeof setInterval> | null>(null)
  const PAGE_SIZE = 50

  const load = useCallback(async () => {
    setLoading(true)
    const params: Record<string, any> = {
      limit: PAGE_SIZE,
      offset: (page - 1) * PAGE_SIZE,
    }
    if (statusFilter) params.status = statusFilter
    if (countryFilter) params.country_code = countryFilter
    if (categoryFilter) params.category = categoryFilter
    if (phoneFilter) params.has_phone = true
    if (noWebsiteFilter) params.no_website = true
    if (search) params.search = search

    const data = await getLeads(params)
    setLeads(data.items)
    setTotal(data.total)
    setLoading(false)
  }, [page, statusFilter, countryFilter, categoryFilter, phoneFilter, noWebsiteFilter, search])

  useEffect(() => { load() }, [load])
  useEffect(() => { fetchNiches().then(setNiches) }, [])


  const openEdit = (lead: Lead) => {
    setEditLead(lead)
    editForm.setFieldsValue(lead)
  }

  const saveEdit = async (vals: any) => {
    if (!editLead) return
    await updateLead(editLead.id, vals)
    message.success('Saved')
    setEditLead(null)
    load()
  }

  const handleMarkReplied = async (id: number) => {
    await markReplied(id)
    message.success('Marked as replied')
    load()
  }

  const handleEnrich = async (lead: Lead) => {
    setEnrichingId(lead.id)
    setEnriching(true)
    try {
      const res = await enrichLead(lead.id)
      const found = Object.keys(res.found || {}).filter(k => k !== 'error' && res.found[k])
      if (found.length > 0) {
        message.success(`Found: ${found.join(', ')}`)
      } else {
        message.info('No new data found')
      }
      load()
      // refresh drawer with updated lead
      const updated = await import('../api').then(m => m.getLeads({ limit: 1, offset: 0 }))
      const fresh = (await import('../api')).getLeads({ limit: 500 })
      fresh.then(d => {
        const l = d.items.find(x => x.id === lead.id)
        if (l) { setEditLead(l); editForm.setFieldsValue(l) }
      })
    } catch {
      message.error('Enrich failed')
    }
    setEnriching(false)
    setEnrichingId(null)
  }

  const handleEnrichAll = async () => {
    setEnriching(true)
    const { job_id } = await enrichBatch()
    setBatchJob({ job_id, done: 0, total: 0, log: [] })
    batchPollRef.current = setInterval(async () => {
      const s = await enrichBatchStatus(job_id)
      setBatchJob({ job_id, done: s.done, total: s.total, log: (s as any).log ?? [] })
      if (s.status === 'done') {
        clearInterval(batchPollRef.current!)
        setEnriching(false)
        message.success(`Enrichment done - ${s.done} leads processed`)
        load()
      }
    }, 2000)
  }


  const buildExportUrl = (format: 'csv' | 'pdf') => {
    const p = new URLSearchParams()
    p.set('format', format)
    if (statusFilter) p.set('status', statusFilter)
    if (countryFilter) p.set('country_code', countryFilter)
    if (categoryFilter) p.set('category', categoryFilter)
    if (phoneFilter) p.set('has_phone', 'true')
    if (noWebsiteFilter) p.set('no_website', 'true')
    if (search) p.set('search', search)
    return `/api/leads/export/${format}?${p.toString()}`
  }

  const columns: ColumnsType<Lead> = [
    {
      title: 'Business',
      key: 'name',
      width: 220,
      render: (_, r) => (
        <div>
          <div style={{ fontWeight: 600, fontSize: 13, color: '#141414', lineHeight: 1.3 }}>{r.name}</div>
          <div style={{ fontSize: 11, color: '#888', marginTop: 2 }}>{r.category}</div>
        </div>
      ),
    },
    {
      title: 'Location',
      key: 'location',
      width: 130,
      render: (_, r) => (
        <div>
          <div style={{ fontSize: 13, color: '#555' }}>{r.city}</div>
          <div style={{ fontSize: 11, color: '#aaa' }}>{r.country_code?.toUpperCase()}</div>
        </div>
      ),
    },
    {
      title: 'Phone',
      dataIndex: 'phone',
      width: 150,
      render: v => v
        ? (
          <a
            href={`https://t.me/+${v.replace(/\D/g, '')}`}
            target="_blank"
            rel="noreferrer"
            style={{ fontFamily: 'monospace', fontSize: 12, color: '#141414' }}
          >
            {v}
          </a>
        )
        : <span style={{ color: '#ddd' }}>—</span>,
    },
    {
      title: 'Contacts',
      key: 'contacts',
      width: 110,
      render: (_, r) => (
        <Space size={5}>
          <Tooltip title="Phone"><PhoneOutlined style={{ fontSize: 13, color: r.phone ? '#52c41a' : '#e8e8e8' }} /></Tooltip>
          <Tooltip title="Instagram"><InstagramOutlined style={{ fontSize: 13, color: r.instagram ? '#E1306C' : '#e8e8e8' }} /></Tooltip>
          <Tooltip title="Website"><GlobalOutlined style={{ fontSize: 13, color: r.website ? '#1677ff' : '#e8e8e8' }} /></Tooltip>
          <Tooltip title="Email"><MailOutlined style={{ fontSize: 13, color: r.email ? '#faad14' : '#e8e8e8' }} /></Tooltip>
          <Tooltip title="WhatsApp"><WhatsAppOutlined style={{ fontSize: 13, color: r.whatsapp ? '#25D366' : '#e8e8e8' }} /></Tooltip>
        </Space>
      ),
    },
    {
      title: 'Status',
      dataIndex: 'status',
      width: 130,
      render: v => <Tag color={STATUS_COLOR[v] ?? 'default'} style={{ borderRadius: 999 }}>{v}</Tag>,
    },
    {
      title: 'Source',
      dataIndex: 'source',
      width: 80,
      render: v => <span style={{ fontSize: 11, color: '#aaa', textTransform: 'uppercase' }}>{v}</span>,
    },
    {
      title: '',
      key: 'actions',
      width: 100,
      render: (_, r) => (
        <Space size={4}>
          <Tooltip title="Edit">
            <Button size="small" icon={<EditOutlined />} onClick={() => openEdit(r)} />
          </Tooltip>
          {r.status === 'contacted' && (
            <Tooltip title="Mark replied">
              <Button size="small" icon={<CheckOutlined />} onClick={() => handleMarkReplied(r.id)} />
            </Tooltip>
          )}
          {r.maps_url && (
            <Tooltip title="Open on map">
              <Button size="small" icon={<LinkOutlined />} href={r.maps_url} target="_blank" />
            </Tooltip>
          )}
        </Space>
      ),
    },
  ]

  return (
    <div>
      <div className="page-header">
        <div>
          <h2>Leads</h2>
          <p>{total} total leads in database</p>
        </div>
        <Space>
          <Tooltip title={`Export ${total} leads as CSV`}>
            <Button icon={<FileTextOutlined />} href={buildExportUrl('csv')} target="_blank">
              CSV · {total}
            </Button>
          </Tooltip>
          <Tooltip title={`Export ${total} leads as PDF`}>
            <Button icon={<FilePdfOutlined />} href={buildExportUrl('pdf')} target="_blank">
              PDF · {total}
            </Button>
          </Tooltip>
        </Space>
      </div>

      {/* Search + filter button */}
      <div style={{ display: 'flex', gap: 10, marginBottom: 16 }}>
        <Input
          placeholder="Search by name, city, phone..."
          prefix={<SearchOutlined style={{ color: '#bbb' }} />}
          value={search}
          onChange={e => setSearch(e.target.value)}
          allowClear
          style={{ flex: 1 }}
        />
        <Popover
          open={filtersOpen}
          onOpenChange={setFiltersOpen}
          trigger="click"
          placement="bottomRight"
          content={
            <div style={{ width: 260, display: 'flex', flexDirection: 'column', gap: 10 }}>
              <Select
                placeholder="Niche"
                allowClear
                style={{ width: '100%' }}
                value={categoryFilter}
                onChange={v => { setCategoryFilter(v); setPage(1) }}
              >
                {niches.map(n => <Option key={n.key} value={n.key}>{n.label}</Option>)}
              </Select>
              <Select
                placeholder="Status"
                allowClear
                style={{ width: '100%' }}
                value={statusFilter}
                onChange={v => { setStatusFilter(v); setPage(1) }}
              >
                {STATUSES.map(s => <Option key={s} value={s}>{STATUS_LABEL[s] ?? s}</Option>)}
              </Select>
              <Select
                placeholder="Country"
                allowClear
                style={{ width: '100%' }}
                value={countryFilter}
                onChange={v => { setCountryFilter(v); setPage(1) }}
              >
                {COUNTRIES.map(c => <Option key={c} value={c}>{COUNTRY_NAMES[c]}</Option>)}
              </Select>
              <Button
                icon={<FilterOutlined />}
                type={phoneFilter ? 'primary' : 'default'}
                onClick={() => setPhoneFilter(p => !p)}
                style={{ width: '100%' }}
              >
                Has phone only
              </Button>
              <Button
                icon={<FilterOutlined />}
                type={noWebsiteFilter ? 'primary' : 'default'}
                onClick={() => setNoWebsiteFilter(p => !p)}
                style={{ width: '100%' }}
              >
                No website
              </Button>
              {(statusFilter || countryFilter || categoryFilter || phoneFilter || noWebsiteFilter) && (
                <Button
                  size="small"
                  type="link"
                  style={{ padding: 0, color: '#888' }}
                  onClick={() => { setStatusFilter(undefined); setCountryFilter(undefined); setCategoryFilter(undefined); setPhoneFilter(false); setNoWebsiteFilter(false) }}
                >
                  Clear filters
                </Button>
              )}
            </div>
          }
        >
          <Badge dot={!!(statusFilter || countryFilter || categoryFilter || phoneFilter || noWebsiteFilter)} color="#C5F135">
            <Button icon={<FilterOutlined />} />
          </Badge>
        </Popover>
      </div>

      {/* Table */}
      <div className="stat-card" style={{ padding: 0, overflow: 'hidden' }}>
        <Table
          dataSource={leads}
          columns={columns}
          rowKey="id"
          loading={loading}
          size="small"
          scroll={{ x: 800 }}
          onRow={record => ({ onClick: () => openEdit(record), style: { cursor: 'pointer' } })}
          pagination={{
            total,
            pageSize: PAGE_SIZE,
            current: page,
            onChange: setPage,
            showSizeChanger: false,
            showTotal: t => `${t} leads`,
          }}
          style={{ borderRadius: 0 }}
        />
      </div>

      {/* Edit drawer */}
      <Drawer
        title={
          <div>
            <div style={{ fontWeight: 700, fontSize: 15 }}>{editLead?.name}</div>
            <div style={{ fontSize: 11, color: '#aaa', fontWeight: 400, marginTop: 2 }}>
              {editLead?.category} · {editLead?.city}{editLead?.country_code ? `, ${editLead.country_code.toUpperCase()}` : ''}
            </div>
          </div>
        }
        open={!!editLead}
        onClose={() => setEditLead(null)}
        width="100vw"
        extra={
          <Space>
            {editLead && (() => {
              const q = encodeURIComponent(`${editLead.name} ${editLead.city}`)
              const isRuMarket = ['ru', 'by', 'kz'].includes(editLead.country_code)
              return (
                <>
                  <Button size="small" href={`https://www.google.com/search?q=${q}`} target="_blank">Google</Button>
                  {isRuMarket && <Button size="small" href={`https://2gis.ru/search/${q}`} target="_blank">2GIS</Button>}
                  {isRuMarket && <Button size="small" href={`https://yandex.ru/maps/?text=${q}`} target="_blank">Yandex</Button>}
                  {!isRuMarket && <Button size="small" href={`https://www.instagram.com/explore/search/keyword/?q=${q}`} target="_blank">Instagram</Button>}
                </>
              )
            })()}
            <Button
              icon={<ThunderboltOutlined />}
              loading={enriching && enrichingId === editLead?.id}
              onClick={() => editLead && handleEnrich(editLead)}
            >
              Enrich
            </Button>
            <Button type="primary" onClick={() => editForm.submit()} style={{ fontWeight: 600 }}>
              Save
            </Button>
          </Space>
        }
      >
        {/* Read-only info block */}
        {editLead && (
          <div style={{
            background: '#FAFAFA', borderRadius: 8, padding: '12px 14px',
            marginBottom: 20, display: 'flex', flexDirection: 'column', gap: 8,
          }}>
            {editLead.phone && (
              <InfoRow icon={<PhoneOutlined style={{ color: '#555' }} />}>
                <a href={`https://t.me/+${editLead.phone.replace(/\D/g, '')}`}
                  target="_blank" rel="noreferrer"
                  style={{ fontFamily: 'monospace', fontSize: 13, color: '#141414' }}
                >
                  {editLead.phone}
                </a>
              </InfoRow>
            )}
            {editLead.whatsapp && (
              <InfoRow icon={<WhatsAppOutlined style={{ color: '#25D366' }} />}>
                <a href={`https://wa.me/${editLead.whatsapp.replace(/\D/g, '')}`}
                  target="_blank" rel="noreferrer"
                  style={{ fontSize: 13, color: '#25D366' }}
                >
                  {editLead.whatsapp}
                </a>
              </InfoRow>
            )}
            {editLead.instagram && (
              <InfoRow icon={<InstagramOutlined style={{ color: '#E1306C' }} />}>
                <a href={editLead.instagram} target="_blank" rel="noreferrer"
                  style={{ fontSize: 13, color: '#E1306C', wordBreak: 'break-all' }}
                >
                  {editLead.instagram.replace('https://instagram.com/', '@').replace('https://www.instagram.com/', '@')}
                </a>
              </InfoRow>
            )}
            {editLead.facebook && (
              <InfoRow icon={<FacebookOutlined style={{ color: '#1877F2' }} />}>
                <a href={editLead.facebook.startsWith('http') ? editLead.facebook : `https://facebook.com/${editLead.facebook}`}
                  target="_blank" rel="noreferrer"
                  style={{ fontSize: 13, color: '#1877F2', wordBreak: 'break-all' }}
                >
                  {editLead.facebook.replace(/https?:\/\/(www\.)?facebook\.com\//, '')}
                </a>
              </InfoRow>
            )}
            {editLead.website && (
              <InfoRow icon={<GlobalOutlined style={{ color: '#1677ff' }} />}>
                <a href={editLead.website.startsWith('http') ? editLead.website : `https://${editLead.website}`}
                  target="_blank" rel="noreferrer"
                  style={{ fontSize: 13, color: '#1677ff', wordBreak: 'break-all' }}
                >
                  {editLead.website}
                </a>
              </InfoRow>
            )}
            {editLead.opening_hours && (
              <InfoRow icon={<ClockCircleOutlined style={{ color: '#888' }} />}>
                <span style={{ fontSize: 12, color: '#555' }}>{editLead.opening_hours}</span>
              </InfoRow>
            )}
            {editLead.address && (
              <InfoRow icon={<EnvironmentOutlined style={{ color: '#888' }} />}>
                <span style={{ fontSize: 13, color: '#555' }}>{editLead.address}</span>
              </InfoRow>
            )}
            {editLead.maps_url && (
              <InfoRow icon={<CompassOutlined style={{ color: '#1677ff' }} />}>
                <a href={editLead.maps_url} target="_blank" rel="noreferrer"
                  style={{ fontSize: 13, color: '#1677ff' }}
                >
                  Open in OpenStreetMap ↗
                </a>
              </InfoRow>
            )}
            {!editLead.phone && !editLead.whatsapp && !editLead.instagram && !editLead.website && !editLead.address && !editLead.maps_url && (
              <span style={{ fontSize: 12, color: '#bbb' }}>No contact info from OSM</span>
            )}
            {(() => {
              const fields: (keyof Lead)[] = ['phone', 'instagram', 'website', 'email', 'whatsapp', 'facebook', 'telegram']
              const filled = fields.filter(f => editLead[f]).length
              const pct = Math.round(filled / fields.length * 100)
              return (
                <div style={{ borderTop: '1px solid #eee', paddingTop: 8, marginTop: 2 }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 3 }}>
                    <span style={{ fontSize: 11, color: '#bbb' }}>Data completeness</span>
                    <span style={{ fontSize: 11, color: '#bbb' }}>{filled}/{fields.length}</span>
                  </div>
                  <Progress percent={pct} size="small" showInfo={false} strokeColor="#C5F135" trailColor="#eee" />
                </div>
              )
            })()}
          </div>
        )}

        <Form form={editForm} layout="vertical" onFinish={saveEdit}>
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '0 12px' }}>
            <Form.Item label="Status" name="status" style={{ marginBottom: 12 }}>
              <Select size="small">
                {STATUSES.map(s => <Option key={s} value={s}>{STATUS_LABEL[s] ?? s}</Option>)}
              </Select>
            </Form.Item>
            <Form.Item label="Deal" name="deal_status" style={{ marginBottom: 12 }}>
              <Select size="small">
                <Option value="none">None</Option>
                <Option value="negotiation">Negotiation</Option>
                <Option value="won">Won</Option>
                <Option value="lost">Lost</Option>
              </Select>
            </Form.Item>
          </div>
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '0 12px' }}>
            <Form.Item label="Telegram" name="telegram" style={{ marginBottom: 12 }}>
              <Input size="small" placeholder="@username" />
            </Form.Item>
            <Form.Item label="Email" name="email" style={{ marginBottom: 12 }}>
              <Input size="small" />
            </Form.Item>
          </div>
          <Form.Item label="Notes" name="notes" style={{ marginBottom: 12 }}>
            <Input.TextArea rows={3} />
          </Form.Item>

          {editLead?.message_text && (
            <Form.Item label="Last sent message" style={{ marginBottom: 0 }}>
              <Input.TextArea value={editLead.message_text} rows={4} disabled />
              <div style={{ fontSize: 11, color: '#aaa', marginTop: 4 }}>
                Sent: {editLead.message_sent_at?.slice(0, 16)}
              </div>
            </Form.Item>
          )}
        </Form>

      </Drawer>
    </div>
  )
}
