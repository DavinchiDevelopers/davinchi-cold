import React, { useEffect, useState, useRef } from 'react'
import {
  Form, Select, Button, InputNumber,
  Modal, Input, Tag, message, Progress,
} from 'antd'
import {
  PlusOutlined, ScissorOutlined, GiftOutlined, TagOutlined,
  CoffeeOutlined, CalendarOutlined, MedicineBoxOutlined,
  CarOutlined, ShoppingCartOutlined, HomeOutlined,
  ToolOutlined, ReadOutlined, BankOutlined,
} from '@ant-design/icons'
import ReactCountryFlag from 'react-country-flag'
import { getCountries, getNiches, runSearch, getJob, createLead, type NicheCategory } from '../api'

const { Option } = Select

function scoreColor(s: number) {
  if (s >= 80) return '#52c41a'
  if (s >= 60) return '#faad14'
  return '#ff4d4f'
}

const NICHE_ICON: Record<string, React.ReactNode> = {
  beauty:       <ScissorOutlined />,
  flowers:      <GiftOutlined />,
  fashion:      <TagOutlined />,
  restaurants:  <CoffeeOutlined />,
  events:       <CalendarOutlined />,
  dental:       <MedicineBoxOutlined />,
  automotive:   <CarOutlined />,
  retail:       <ShoppingCartOutlined />,
  hotels:       <HomeOutlined />,
  construction: <ToolOutlined />,
  education:    <ReadOutlined />,
  realestate:   <BankOutlined />,
}

interface JobState { status: string; found: number; log: string[] }

export default function Search() {
  const [form] = Form.useForm()
  const [countries, setCountries] = useState<Record<string, any>>({})
  const [niches, setNiches] = useState<Record<string, NicheCategory>>({})
  const [selectedCountry, setSelectedCountry] = useState('tr')
  const [selectedNicheKey, setSelectedNicheKey] = useState<string>('')
  const [job, setJob] = useState<JobState | null>(null)
  const [running, setRunning] = useState(false)
  const [manualOpen, setManualOpen] = useState(false)
  const [manualForm] = Form.useForm()
  const pollRef = useRef<ReturnType<typeof setInterval> | null>(null)

  useEffect(() => {
    getCountries().then(setCountries)
    getNiches().then(setNiches)
  }, [])

  const cities: string[] = countries[selectedCountry]?.regions ?? []
  const sortedNiches = Object.entries(niches).sort(([, a], [, b]) => b.score - a.score)

  const startSearch = async (values: any) => {
    if (!selectedNicheKey) { message.warning('Select a niche first'); return }
    if (!values.cities?.length) { message.warning('Select at least one city'); return }
    setRunning(true)
    setJob({ status: 'running', found: 0, log: [] })
    try {
      const { job_id } = await runSearch({
        query: '',
        niche_key: selectedNicheKey,
        country_code: selectedCountry,
        cities: values.cities,
        source: 'osm',
        max_results: values.max_results ?? 50,
      })
      pollRef.current = setInterval(async () => {
        const j = await getJob(job_id)
        setJob(j)
        if (j.status === 'done') {
          clearInterval(pollRef.current!)
          setRunning(false)
          message.success(`Done - ${j.found} leads found`)
        }
      }, 2500)
    } catch {
      setRunning(false)
    }
  }

  const addManual = async (vals: any) => {
    await createLead({ ...vals, country_code: selectedCountry, source: 'manual' })
    message.success('Lead added')
    setManualOpen(false)
    manualForm.resetFields()
  }

  return (
    <div>
      <div className="page-header">
        <h2>Find Leads</h2>
        <p>Search businesses via OpenStreetMap - free, no API key needed</p>
      </div>

      {/* Step 1: Niche */}
      <div className="stat-card" style={{ padding: '14px 16px', marginBottom: 12 }}>
        <div style={{ fontSize: 10, fontWeight: 600, letterSpacing: '0.08em', textTransform: 'uppercase', color: '#bbb', marginBottom: 10 }}>
          1. Industry
        </div>
        <Select
          placeholder="Select industry..."
          value={selectedNicheKey || undefined}
          onChange={setSelectedNicheKey}
          style={{ width: '100%' }}
          size="large"
          optionLabelProp="label"
        >
          {sortedNiches.map(([key, niche]) => {
            const color = scoreColor(niche.score)
            return (
              <Option
                key={key}
                value={key}
                label={
                  <span style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
                    <span style={{ color: '#555', fontSize: 15, display: 'flex' }}>{NICHE_ICON[key]}</span>
                    <span style={{ fontWeight: 600 }}>{niche.label}</span>
                    <span style={{ marginLeft: 'auto', fontSize: 11, fontWeight: 700, color }}>{niche.score}%</span>
                  </span>
                }
              >
                <div style={{ display: 'flex', alignItems: 'center', gap: 10, padding: '2px 0' }}>
                  <span style={{ fontSize: 16, color: '#555', width: 20, display: 'flex', justifyContent: 'center' }}>
                    {NICHE_ICON[key]}
                  </span>
                  <span style={{ flex: 1, fontSize: 13 }}>{niche.label}</span>
                  <span style={{
                    fontSize: 11, fontWeight: 700, color,
                    background: `${color}15`, borderRadius: 4, padding: '1px 6px',
                  }}>
                    {niche.score}%
                  </span>
                </div>
              </Option>
            )
          })}
        </Select>
        {selectedNicheKey && (
          <div style={{ marginTop: 8, fontSize: 12, color: '#aaa', fontStyle: 'italic' }}>
            {niches[selectedNicheKey]?.why}
          </div>
        )}
      </div>

      {/* Step 2: Country + Cities + Run */}
      <div className="stat-card" style={{ padding: '14px 16px', marginBottom: 12 }}>
        <div style={{ fontSize: 10, fontWeight: 600, letterSpacing: '0.08em', textTransform: 'uppercase', color: '#bbb', marginBottom: 10 }}>
          2. Search
        </div>
        <Form
          form={form}
          layout="vertical"
          initialValues={{ max_results: 50 }}
          onFinish={startSearch}
        >
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '0 10px' }}>
            <Form.Item label="Country" style={{ marginBottom: 10 }}>
              <Select
                value={selectedCountry}
                onChange={v => { setSelectedCountry(v); form.setFieldValue('cities', []) }}
                optionLabelProp="label"
              >
                {Object.entries(countries).map(([k, v]: [string, any]) => (
                  <Option key={k} value={k} label={
                    <span style={{ display: 'flex', alignItems: 'center', gap: 7 }}>
                      <ReactCountryFlag countryCode={k.toUpperCase()} svg style={{ width: 16, height: 12, borderRadius: 2 }} />
                      {v.name}
                    </span>
                  }>
                    <span style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
                      <ReactCountryFlag countryCode={k.toUpperCase()} svg style={{ width: 16, height: 12, borderRadius: 2 }} />
                      {v.name}
                    </span>
                  </Option>
                ))}
              </Select>
            </Form.Item>
            <Form.Item label="Cities" name="cities" style={{ marginBottom: 10 }}
              rules={[{ required: true, message: 'Select at least one city' }]}>
              <Select mode="multiple" placeholder="Select cities" allowClear maxTagCount={1}>
                {cities.map((c: string) => <Option key={c} value={c}>{c}</Option>)}
              </Select>
            </Form.Item>
          </div>

          <div style={{ display: 'flex', gap: 8, alignItems: 'center' }}>
            <Form.Item label={null} name="max_results" style={{ marginBottom: 0 }}>
              <InputNumber min={5} max={200} style={{ width: 72 }} prefix={<span style={{ fontSize: 10, color: '#bbb' }}>max</span>} />
            </Form.Item>
            <Form.Item style={{ marginBottom: 0, flex: 1 }}>
              <Button
                type="primary"
                htmlType="submit"
                loading={running}
                style={{ fontWeight: 700, width: '100%' }}
              >
                {running ? 'Searching...' : 'Run Search'}
              </Button>
            </Form.Item>
            <Form.Item style={{ marginBottom: 0 }}>
              <Button icon={<PlusOutlined />} onClick={() => setManualOpen(true)} />
            </Form.Item>
          </div>
        </Form>
      </div>

      {/* Progress */}
      {job && (
        <div className="stat-card" style={{ padding: 20 }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 10 }}>
            <span style={{ fontWeight: 700, fontSize: 14 }}>
              {job.status === 'done' ? 'Done' : 'Searching...'}
            </span>
            <Tag color={job.status === 'done' ? 'green' : 'blue'} style={{ borderRadius: 999, margin: 0 }}>
              {job.found} leads
            </Tag>
          </div>
          {job.status !== 'done' && (
            <Progress percent={0} status="active" strokeColor="#C5F135" showInfo={false} style={{ marginBottom: 8 }} />
          )}
          {job.log.map((l, i) => (
            <div key={i} style={{ fontSize: 12, color: l.startsWith('Error') ? '#ff4d4f' : '#888', fontFamily: 'monospace', marginTop: 4 }}>
              {l.startsWith('Error') ? '✗' : '✓'} {l}
            </div>
          ))}
        </div>
      )}

      {/* Manual modal */}
      <Modal title="Add Lead Manually" open={manualOpen} onCancel={() => setManualOpen(false)} onOk={() => manualForm.submit()} okText="Add">
        <Form form={manualForm} layout="vertical" onFinish={addManual} style={{ marginTop: 16 }}>
          <Form.Item label="Business Name" name="name" rules={[{ required: true }]}>
            <Input />
          </Form.Item>
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '0 12px' }}>
            <Form.Item label="Phone" name="phone"><Input /></Form.Item>
            <Form.Item label="City" name="city"><Input /></Form.Item>
            <Form.Item label="Category" name="category"><Input /></Form.Item>
            <Form.Item label="Website" name="website"><Input /></Form.Item>
          </div>
          <Form.Item label="Notes" name="notes"><Input.TextArea rows={2} /></Form.Item>
        </Form>
      </Modal>
    </div>
  )
}
