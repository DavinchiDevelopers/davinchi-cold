import { useEffect, useState } from 'react'
import {
  Table, Tag, Button, Modal, Form, Input, Switch,
  Empty, Tooltip, Drawer, Typography, Badge, Space,
} from 'antd'
import {
  PhoneOutlined, ClockCircleOutlined, UserOutlined,
  SettingOutlined, CheckCircleOutlined, CalendarOutlined,
} from '@ant-design/icons'
import type { ColumnsType } from 'antd/es/table'
import { getAllBotCalls, getBotConfig, saveBotConfig, type BotCall, type BotConfig } from '../api'

const { Text, Paragraph } = Typography

const DEFAULT_CFG: BotConfig = {
  enabled: false,
  working_hours: '09:00-18:00',
  services: '',
  extra_prompt: '',
  voximplant_number: '',
}

function formatDuration(sec: number) {
  if (!sec) return '—'
  const m = Math.floor(sec / 60)
  const s = sec % 60
  return m > 0 ? `${m}m ${s}s` : `${s}s`
}

export default function Receptionist() {
  const [calls, setCalls]         = useState<BotCall[]>([])
  const [loading, setLoading]     = useState(true)
  const [transcript, setTranscript] = useState<BotCall | null>(null)
  const [cfgModal, setCfgModal]   = useState(false)
  const [cfgLeadId, setCfgLeadId] = useState<number | null>(null)
  const [cfgForm]                 = Form.useForm()
  const [cfgSaving, setCfgSaving] = useState(false)

  const load = () => {
    setLoading(true)
    getAllBotCalls(200).then(d => { setCalls(d); setLoading(false) })
  }

  useEffect(() => { load() }, [])

  const openCfg = async (leadId: number) => {
    setCfgLeadId(leadId)
    const cfg = await getBotConfig(leadId)
    cfgForm.setFieldsValue({ ...DEFAULT_CFG, ...cfg })
    setCfgModal(true)
  }

  const saveCfg = async (vals: BotConfig) => {
    if (!cfgLeadId) return
    setCfgSaving(true)
    await saveBotConfig(cfgLeadId, vals)
    setCfgSaving(false)
    setCfgModal(false)
  }

  const columns: ColumnsType<BotCall> = [
    {
      title: 'Business',
      key: 'business',
      width: 200,
      render: (_, r) => (
        <div>
          <div style={{ fontWeight: 600, fontSize: 13 }}>{r.business_name || `Lead #${r.lead_id}`}</div>
          <div style={{ fontSize: 11, color: '#999' }}>{r.city}</div>
        </div>
      ),
    },
    {
      title: 'Caller',
      dataIndex: 'caller_phone',
      width: 140,
      render: v => v
        ? <span style={{ fontFamily: 'monospace', fontSize: 12 }}>{v}</span>
        : <span style={{ color: '#ccc' }}>unknown</span>,
    },
    {
      title: 'Duration',
      dataIndex: 'duration_sec',
      width: 90,
      render: v => <span style={{ color: '#888', fontSize: 12 }}>{formatDuration(v)}</span>,
    },
    {
      title: 'Appointment',
      key: 'appt',
      width: 200,
      render: (_, r) => r.appointment_name
        ? (
          <div style={{ fontSize: 12 }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: 5 }}>
              <CheckCircleOutlined style={{ color: '#52c41a', fontSize: 11 }} />
              <span style={{ fontWeight: 600 }}>{r.appointment_name}</span>
            </div>
            <div style={{ color: '#888' }}>{r.appointment_phone}</div>
            <div style={{ color: '#aaa' }}>{r.appointment_time}</div>
          </div>
        )
        : <span style={{ color: '#ccc', fontSize: 12 }}>—</span>,
    },
    {
      title: 'Date',
      dataIndex: 'called_at',
      width: 120,
      render: v => <span style={{ fontSize: 12, color: '#888' }}>{v?.slice(0, 16).replace('T', ' ')}</span>,
    },
    {
      title: '',
      key: 'actions',
      width: 100,
      render: (_, r) => (
        <Space>
          {r.transcript && (
            <Tooltip title="Transcript">
              <Button size="small" icon={<PhoneOutlined />} onClick={() => setTranscript(r)} />
            </Tooltip>
          )}
          <Tooltip title="Bot settings">
            <Button size="small" icon={<SettingOutlined />} onClick={() => openCfg(r.lead_id)} />
          </Tooltip>
        </Space>
      ),
    },
  ]

  const booked  = calls.filter(c => c.appointment_name)
  const total   = calls.length
  const avgDur  = total ? Math.round(calls.reduce((s, c) => s + (c.duration_sec || 0), 0) / total) : 0

  return (
    <div>
      <div className="page-header">
        <h2>AI Receptionist</h2>
        <p>Calls handled by the AI bot</p>
      </div>

      {/* Stats row */}
      <div style={{ display: 'flex', gap: 12, marginBottom: 20 }}>
        {[
          { icon: <PhoneOutlined />, label: 'Total calls', value: total, color: '#1677ff' },
          { icon: <CalendarOutlined />, label: 'Appointments', value: booked.length, color: '#52c41a' },
          { icon: <ClockCircleOutlined />, label: 'Avg duration', value: formatDuration(avgDur), color: '#faad14' },
        ].map(s => (
          <div
            key={s.label}
            style={{
              background: '#fff',
              border: '1px solid #EBEBEB',
              borderRadius: 10,
              padding: '14px 20px',
              flex: 1,
              display: 'flex',
              alignItems: 'center',
              gap: 12,
            }}
          >
            <span style={{ fontSize: 20, color: s.color }}>{s.icon}</span>
            <div>
              <div style={{ fontSize: 20, fontWeight: 700, lineHeight: 1.1 }}>{s.value}</div>
              <div style={{ fontSize: 11, color: '#999', marginTop: 2 }}>{s.label}</div>
            </div>
          </div>
        ))}
      </div>

      {/* Setup hint when no calls yet */}
      {calls.length === 0 && !loading && (
        <div
          style={{
            background: '#fff',
            border: '1px solid #EBEBEB',
            borderRadius: 12,
            padding: '32px 24px',
            textAlign: 'center',
            marginBottom: 20,
          }}
        >
          <PhoneOutlined style={{ fontSize: 36, color: '#C5F135', marginBottom: 12 }} />
          <div style={{ fontWeight: 700, fontSize: 16, marginBottom: 8 }}>
            AI Receptionist setup
          </div>
          <div style={{ color: '#888', fontSize: 13, maxWidth: 420, margin: '0 auto 20px' }}>
            Configure Voximplant to route calls to your backend, then attach the scenario to
            each client's phone number. Calls will appear here.
          </div>
          <div
            style={{
              background: '#F8F8F8',
              borderRadius: 8,
              padding: '12px 16px',
              fontFamily: 'monospace',
              fontSize: 12,
              color: '#444',
              textAlign: 'left',
              maxWidth: 480,
              margin: '0 auto',
            }}
          >
            <div style={{ color: '#999', marginBottom: 4 }}># .env keys needed:</div>
            <div>YANDEX_FOLDER_ID=b1g...</div>
            <div>YANDEX_API_KEY=AQVN...</div>
          </div>
        </div>
      )}

      <Table
        dataSource={calls}
        columns={columns}
        rowKey="id"
        loading={loading}
        size="small"
        pagination={{ pageSize: 50 }}
        style={{ background: '#fff', borderRadius: 10 }}
        locale={{ emptyText: <Empty description="No calls yet" /> }}
      />

      {/* Transcript drawer */}
      <Drawer
        title={
          <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
            <PhoneOutlined />
            <span>{transcript?.business_name}</span>
            {transcript?.appointment_name && (
              <Tag color="green" style={{ marginLeft: 8 }}>
                Booked: {transcript.appointment_name}
              </Tag>
            )}
          </div>
        }
        open={!!transcript}
        onClose={() => setTranscript(null)}
        width={480}
      >
        {transcript && (
          <div style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
            <div style={{ display: 'flex', gap: 16, fontSize: 12, color: '#888' }}>
              <span><PhoneOutlined /> {transcript.caller_phone || 'unknown'}</span>
              <span><ClockCircleOutlined /> {formatDuration(transcript.duration_sec)}</span>
              <span>{transcript.called_at?.slice(0, 16).replace('T', ' ')}</span>
            </div>

            {transcript.appointment_name && (
              <div
                style={{
                  background: '#F6FFED',
                  border: '1px solid #B7EB8F',
                  borderRadius: 8,
                  padding: '10px 14px',
                  fontSize: 13,
                }}
              >
                <div style={{ fontWeight: 600, marginBottom: 4 }}>
                  <CheckCircleOutlined style={{ color: '#52c41a', marginRight: 6 }} />
                  Appointment booked
                </div>
                <div><UserOutlined style={{ marginRight: 6 }} />{transcript.appointment_name}</div>
                <div><PhoneOutlined style={{ marginRight: 6 }} />{transcript.appointment_phone}</div>
                <div><CalendarOutlined style={{ marginRight: 6 }} />{transcript.appointment_time}</div>
              </div>
            )}

            <div style={{ fontWeight: 600, fontSize: 12, color: '#888', marginTop: 4 }}>TRANSCRIPT</div>
            {transcript.transcript
              ? transcript.transcript.split('\n').map((line, i) => {
                  const isBot = line.startsWith('Бот:')
                  return (
                    <div
                      key={i}
                      style={{
                        padding: '8px 12px',
                        borderRadius: 8,
                        background: isBot ? '#F5F5F5' : '#fff',
                        border: '1px solid #F0F0F0',
                        fontSize: 13,
                        lineHeight: 1.5,
                      }}
                    >
                      <span style={{ fontWeight: 600, color: isBot ? '#888' : '#141414', marginRight: 6 }}>
                        {isBot ? '🤖' : '👤'}
                      </span>
                      {line.replace(/^(Бот|Клиент): /, '')}
                    </div>
                  )
                })
              : <Text type="secondary">No transcript available</Text>
            }
          </div>
        )}
      </Drawer>

      {/* Bot config modal */}
      <Modal
        title="Bot settings"
        open={cfgModal}
        onCancel={() => setCfgModal(false)}
        onOk={() => cfgForm.submit()}
        okText="Save"
        confirmLoading={cfgSaving}
      >
        <Form form={cfgForm} layout="vertical" onFinish={saveCfg} style={{ marginTop: 16 }}>
          <Form.Item name="enabled" label="Enabled" valuePropName="checked">
            <Switch />
          </Form.Item>
          <Form.Item name="working_hours" label="Working hours">
            <Input placeholder="09:00-18:00" />
          </Form.Item>
          <Form.Item name="voximplant_number" label="Voximplant phone number">
            <Input placeholder="+7495..." />
          </Form.Item>
          <Form.Item name="services" label="Services (brief list for the AI)">
            <Input.TextArea rows={3} placeholder="Teeth cleaning, implants, braces..." />
          </Form.Item>
          <Form.Item name="extra_prompt" label="Extra instructions for the AI">
            <Input.TextArea rows={3} placeholder="Always mention the 10% discount for new patients..." />
          </Form.Item>
        </Form>
      </Modal>
    </div>
  )
}
