import { useEffect, useState } from 'react'
import { List, Tag, Tooltip, Button, Empty, Select } from 'antd'
import { LinkOutlined } from '@ant-design/icons'
import ReactCountryFlag from 'react-country-flag'
import { getLeads, type Lead } from '../api'

const { Option } = Select

const CHANNEL_MAP: Record<string, string> = {
  kz: 'telegram', ru: 'telegram', by: 'telegram',
  tr: 'whatsapp', sa: 'whatsapp', ae: 'whatsapp', ma: 'whatsapp',
}

function firstPhone(raw: string): string {
  if (!raw) return ''
  const match = raw.match(/\+?[\d][\d\s\(\)\-]{6,14}\d/)
  return match ? match[0].trim() : raw.split(/[;,]/)[0].trim()
}

function getChatUrl(phone: string, countryCode: string): { url: string; label: string; color: string } {
  const digits = phone.replace(/\D/g, '')
  if (CHANNEL_MAP[countryCode] === 'whatsapp' || !digits.startsWith('7')) {
    return { url: `https://wa.me/${digits}`, label: 'WhatsApp', color: '#25D366' }
  }
  return { url: `https://t.me/+${digits}`, label: 'Telegram', color: '#229ED9' }
}

export default function Messages() {
  const [leads, setLeads] = useState<Lead[]>([])
  const [loading, setLoading] = useState(true)
  const [statusFilter, setStatusFilter] = useState<string>('contacted')

  const load = () => {
    setLoading(true)
    const statuses = statusFilter === 'all'
      ? ['contacted', 'replied', 'interested']
      : [statusFilter]

    Promise.all(statuses.map(s => getLeads({ status: s, limit: 200 }).then(d => d.items)))
      .then(results => {
        const all = results.flat()
        const seen = new Set<number>()
        const unique = all.filter(l => { if (seen.has(l.id)) return false; seen.add(l.id); return true })
        setLeads(unique.sort((a, b) => (b.message_sent_at ?? '').localeCompare(a.message_sent_at ?? '')))
        setLoading(false)
      })
  }

  useEffect(() => { load() }, [statusFilter])

  return (
    <div>
      <div className="page-header">
        <h2>Messages</h2>
        <p>{leads.length} contacts</p>
      </div>

      <div style={{ marginBottom: 14 }}>
        <Select value={statusFilter} onChange={setStatusFilter} style={{ width: 180 }}>
          <Option value="all">All contacted</Option>
          <Option value="contacted">Contacted</Option>
          <Option value="replied">Replied</Option>
          <Option value="interested">Interested</Option>
        </Select>
      </div>

      {leads.length === 0 && !loading
        ? <Empty description="No messages yet" />
        : (
          <List
            loading={loading}
            dataSource={leads}
            renderItem={lead => {
              const phone = firstPhone(lead.phone)
              const ch = phone ? getChatUrl(phone, lead.country_code) : null
              const mapsUrl = lead.maps_url || `https://www.google.com/maps/search/${encodeURIComponent(lead.name + ' ' + lead.city)}`

              return (
                <List.Item
                  style={{
                    border: '1px solid #EBEBEB',
                    borderRadius: 10,
                    padding: '11px 16px',
                    marginBottom: 6,
                    background: lead.replied ? '#F6FFED' : '#fff',
                    display: 'flex',
                    alignItems: 'center',
                    gap: 12,
                  }}
                >
                  {/* Left */}
                  <div style={{ flex: 1, minWidth: 0 }}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 3 }}>
                      {lead.country_code && (
                        <ReactCountryFlag countryCode={lead.country_code.toUpperCase()} svg
                          style={{ width: 14, height: 11, borderRadius: 2, flexShrink: 0 }} />
                      )}
                      <span style={{ fontWeight: 700, fontSize: 14 }}>{lead.name}</span>
                      <Tag
                        color={lead.status === 'replied' ? 'green' : lead.status === 'interested' ? 'purple' : 'orange'}
                        style={{ borderRadius: 999, fontSize: 11, margin: 0 }}
                      >
                        {lead.status}
                      </Tag>
                    </div>
                    <div style={{ display: 'flex', alignItems: 'center', gap: 10, fontSize: 12, color: '#aaa' }}>
                      {phone && (
                        <span style={{ fontFamily: 'monospace', color: ch?.color ?? '#888', fontWeight: 600 }}>
                          {phone}
                        </span>
                      )}
                      <span>{lead.city}</span>
                      {lead.message_sent_at && (
                        <span>{lead.message_sent_at.slice(0, 10)}</span>
                      )}
                    </div>
                  </div>

                  {/* Actions */}
                  <div style={{ display: 'flex', gap: 6, flexShrink: 0 }}>
                    {ch && (
                      <Tooltip title={`Open ${ch.label}`}>
                        <Button
                          size="small"
                          icon={<LinkOutlined />}
                          href={ch.url}
                          target="_blank"
                          style={{ color: ch.color, borderColor: ch.color }}
                        />
                      </Tooltip>
                    )}
                    <Tooltip title="View on map">
                      <Button size="small" icon={<LinkOutlined />} href={mapsUrl} target="_blank" />
                    </Tooltip>
                  </div>
                </List.Item>
              )
            }}
          />
        )}
    </div>
  )
}
