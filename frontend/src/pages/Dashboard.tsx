import { useEffect, useState } from 'react'
import { Tag, Empty } from 'antd'
import {
  UserOutlined, PhoneOutlined, MessageOutlined, TrophyOutlined,
} from '@ant-design/icons'
import ReactCountryFlag from 'react-country-flag'
import { getStats, getLeads, type Stats, type Lead } from '../api'

const STATUS_COLOR: Record<string, string> = {
  new: '#1677ff', contacted: '#fa8c16', replied: '#52c41a',
  no_answer: '#aaa', not_interested: '#ff4d4f',
}
const STATUS_BG: Record<string, string> = {
  new: '#E6F0FF', contacted: '#FFF3E0', replied: '#F0FAE8',
  no_answer: '#F5F5F5', not_interested: '#FFF1F0',
}
const COUNTRY_NAMES: Record<string, string> = {
  ru: 'Russia', tr: 'Turkey', ae: 'UAE', sa: 'Saudi Arabia',
  eg: 'Egypt', kz: 'Kazakhstan', qa: 'Qatar', kw: 'Kuwait',
  om: 'Oman', bh: 'Bahrain', jo: 'Jordan', ma: 'Morocco',
  lb: 'Lebanon', uz: 'Uzbekistan', az: 'Azerbaijan', ge: 'Georgia',
  id: 'Indonesia', pk: 'Pakistan',
}

export default function Dashboard() {
  const [stats, setStats] = useState<Stats | null>(null)
  const [leads, setLeads] = useState<Lead[]>([])

  useEffect(() => {
    getStats().then(setStats)
    getLeads({ limit: 8 }).then(d => setLeads(d.items))
  }, [])

  const total = stats?.total ?? 0
  const contacted = stats?.contacted ?? 0
  const replied = stats?.replied ?? 0
  const deals = stats?.deals ?? 0
  const hasPhone = stats?.has_phone ?? 0

  const pct = (n: number, d: number) => d > 0 ? Math.round((n / d) * 100) : 0

  return (
    <div>
      <div className="page-header">
        <h2>Dashboard</h2>
        <p>Cold outreach overview</p>
      </div>

      {/* Top stats — 2 rows of 2 */}
      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 12, marginBottom: 16 }}>
        <StatCard
          icon={<UserOutlined />}
          label="Total Leads"
          value={total}
          sub={`${hasPhone} with phone`}
          accent
        />
        <StatCard
          icon={<MessageOutlined />}
          label="Contacted"
          value={contacted}
          sub={`${pct(contacted, total)}% of total`}
        />
        <StatCard
          icon={<PhoneOutlined />}
          label="Replied"
          value={replied}
          sub={`${pct(replied, contacted)}% reply rate`}
        />
        <StatCard
          icon={<TrophyOutlined />}
          label="Deals"
          value={deals}
          sub={`${pct(deals, replied)}% close rate`}
        />
      </div>

      {/* Pipeline funnel */}
      <div className="stat-card" style={{ padding: 20, marginBottom: 16 }}>
        <div style={{ fontSize: 11, fontWeight: 600, letterSpacing: '0.07em', textTransform: 'uppercase', color: '#aaa', marginBottom: 16 }}>
          Pipeline
        </div>
        <div style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
          {[
            { label: 'New', value: stats?.new_count ?? 0, color: STATUS_COLOR.new, bg: STATUS_BG.new },
            { label: 'Contacted', value: contacted, color: STATUS_COLOR.contacted, bg: STATUS_BG.contacted },
            { label: 'Replied', value: replied, color: STATUS_COLOR.replied, bg: STATUS_BG.replied },
            { label: 'Deals', value: deals, color: '#C5F135', bg: '#F4FCE3' },
          ].map(row => (
            <div key={row.label} style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
              <div style={{ width: 72, fontSize: 12, color: '#888', flexShrink: 0 }}>{row.label}</div>
              <div style={{ flex: 1, height: 20, background: '#F0F0F0', borderRadius: 4, overflow: 'hidden' }}>
                <div style={{
                  width: total > 0 ? `${Math.max(2, (row.value / total) * 100)}%` : '0%',
                  height: '100%',
                  background: row.color,
                  borderRadius: 4,
                  transition: 'width 0.4s',
                }} />
              </div>
              <div style={{
                width: 32, textAlign: 'right', fontSize: 13,
                fontWeight: 700, color: row.color, flexShrink: 0,
              }}>
                {row.value}
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* By country */}
      {stats?.by_country && stats.by_country.length > 0 && (
        <div className="stat-card" style={{ padding: 20, marginBottom: 16 }}>
          <div style={{ fontSize: 11, fontWeight: 600, letterSpacing: '0.07em', textTransform: 'uppercase', color: '#aaa', marginBottom: 16 }}>
            By Country
          </div>
          <div style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
            {stats.by_country.map(c => (
              <div key={c.country_code} style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
                <div style={{ width: 120, fontSize: 12, color: '#555', flexShrink: 0, display: 'flex', alignItems: 'center', gap: 6 }}>
                  <ReactCountryFlag countryCode={c.country_code.toUpperCase()} svg style={{ width: 16, height: 12, borderRadius: 2, flexShrink: 0 }} />
                  <span style={{ overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                    {COUNTRY_NAMES[c.country_code] ?? c.country_code.toUpperCase()}
                  </span>
                </div>
                <div style={{ flex: 1, height: 8, background: '#F0F0F0', borderRadius: 4, overflow: 'hidden' }}>
                  <div style={{
                    width: total > 0 ? `${Math.max(2, (c.cnt / total) * 100)}%` : '0%',
                    height: '100%',
                    background: '#C5F135',
                    borderRadius: 4,
                  }} />
                </div>
                <div style={{ width: 28, textAlign: 'right', fontSize: 12, fontWeight: 600, color: '#141414', flexShrink: 0 }}>
                  {c.cnt}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Recent leads */}
      <div className="stat-card" style={{ padding: 20 }}>
        <div style={{ fontSize: 11, fontWeight: 600, letterSpacing: '0.07em', textTransform: 'uppercase', color: '#aaa', marginBottom: 16 }}>
          Recent Leads
        </div>
        {leads.length === 0
          ? <Empty description="No leads yet - run a search first" style={{ padding: '24px 0' }} />
          : (
            <div style={{ display: 'flex', flexDirection: 'column', gap: 1 }}>
              {leads.map(lead => (
                <div key={lead.id} style={{
                  display: 'flex', alignItems: 'center', gap: 12,
                  padding: '9px 0',
                  borderBottom: '1px solid #F5F5F5',
                }}>
                  <div style={{ flex: 1, minWidth: 0 }}>
                    <div style={{ fontSize: 13, fontWeight: 600, color: '#141414', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                      {lead.name}
                    </div>
                    <div style={{ fontSize: 11, color: '#aaa', marginTop: 1 }}>
                      {lead.city} · {lead.category}
                    </div>
                  </div>
                  <span style={{
                    fontSize: 11, fontWeight: 600, flexShrink: 0,
                    padding: '2px 8px', borderRadius: 999,
                    color: STATUS_COLOR[lead.status] ?? '#aaa',
                    background: STATUS_BG[lead.status] ?? '#F5F5F5',
                  }}>
                    {lead.status}
                  </span>
                </div>
              ))}
            </div>
          )}
      </div>
    </div>
  )
}

function StatCard({ icon, label, value, sub, accent }: {
  icon: React.ReactNode
  label: string
  value: number | string
  sub?: string
  accent?: boolean
}) {
  return (
    <div className="stat-card" style={{ padding: '16px 18px' }}>
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 10 }}>
        <span style={{ fontSize: 11, fontWeight: 600, letterSpacing: '0.06em', textTransform: 'uppercase', color: '#aaa' }}>
          {label}
        </span>
        <span style={{ fontSize: 16, color: '#ccc' }}>{icon}</span>
      </div>
      <div style={{ fontSize: 30, fontWeight: 800, letterSpacing: '-0.04em', lineHeight: 1, color: accent ? '#C5F135' : '#141414' }}>
        {value}
      </div>
      {sub && (
        <div style={{ fontSize: 11, color: '#bbb', marginTop: 6 }}>{sub}</div>
      )}
    </div>
  )
}
