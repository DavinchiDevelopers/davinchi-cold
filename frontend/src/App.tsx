import { useState } from 'react'
import { Routes, Route, Navigate, useLocation, useNavigate } from 'react-router-dom'
import { Layout, Menu, Tooltip } from 'antd'
import {
  DashboardOutlined,
  SearchOutlined,
  UnorderedListOutlined,
  MessageOutlined,
  ExportOutlined,
  MenuFoldOutlined,
  MenuUnfoldOutlined,
  PhoneOutlined,
} from '@ant-design/icons'
import Dashboard from './pages/Dashboard'
import Search from './pages/Search'
import Leads from './pages/Leads'
import Messages from './pages/Messages'
import Export from './pages/Export'
import Receptionist from './pages/Receptionist'

const { Sider, Content } = Layout

const NAV = [
  { key: '/', icon: <DashboardOutlined />, label: 'Dashboard' },
  { key: '/search', icon: <SearchOutlined />, label: 'Find Leads' },
  { key: '/leads', icon: <UnorderedListOutlined />, label: 'Leads' },
  { key: '/messages', icon: <MessageOutlined />, label: 'Messages' },
  { key: '/receptionist', icon: <PhoneOutlined />, label: 'AI Receptionist' },
  { key: '/export', icon: <ExportOutlined />, label: 'Export' },
]

const SIDER_FULL = 220
const SIDER_COLLAPSED = 64

export default function App() {
  const location = useLocation()
  const navigate = useNavigate()
  const [collapsed, setCollapsed] = useState(false)

  const activeKey = NAV.find(n => n.key !== '/' && location.pathname.startsWith(n.key))?.key ?? '/'
  const siderWidth = collapsed ? SIDER_COLLAPSED : SIDER_FULL

  return (
    <Layout style={{ minHeight: '100vh' }}>
      <Sider
        width={SIDER_FULL}
        collapsedWidth={SIDER_COLLAPSED}
        collapsed={collapsed}
        style={{
          background: '#0D0D0D',
          position: 'fixed',
          left: 0, top: 0, bottom: 0,
          zIndex: 100,
          display: 'flex',
          flexDirection: 'column',
          transition: 'width 0.2s',
          overflow: 'hidden',
        }}
      >
        {/* Logo */}
        <div
          style={{
            display: 'flex',
            alignItems: 'center',
            gap: 10,
            padding: collapsed ? '20px 0 16px' : '20px 20px 16px',
            justifyContent: collapsed ? 'center' : 'flex-start',
            borderBottom: '1px solid rgba(255,255,255,0.07)',
            marginBottom: 8,
            transition: 'padding 0.2s',
          }}
        >
          <img
            src="/dv-mark.png"
            alt="D"
            style={{ width: 32, height: 32, objectFit: 'contain', flexShrink: 0 }}
          />
          {!collapsed && (
            <div
              style={{
                fontSize: 17,
                fontWeight: 700,
                letterSpacing: '-0.03em',
                color: '#ffffff',
                lineHeight: 1,
                whiteSpace: 'nowrap',
              }}
            >
              DaVinchi<span style={{ color: '#C5F135' }}>dev</span>
            </div>
          )}
        </div>

        {/* Project label */}
        {!collapsed && (
          <div
            style={{
              fontSize: 10,
              fontWeight: 600,
              letterSpacing: '0.08em',
              textTransform: 'uppercase',
              color: '#555',
              padding: '0 20px 12px',
            }}
          >
            Cold Outreach
          </div>
        )}

        {/* Nav */}
        <Menu
          theme="dark"
          mode="inline"
          selectedKeys={[activeKey]}
          inlineCollapsed={collapsed}
          items={NAV.map(item => ({
            ...item,
            label: collapsed ? (
              <Tooltip title={item.label} placement="right">
                <span>{item.label}</span>
              </Tooltip>
            ) : item.label,
          }))}
          onClick={({ key }) => navigate(key)}
          style={{ background: '#0D0D0D', border: 'none', flex: 1 }}
        />

        {/* Collapse toggle — pinned to bottom */}
        <div
          onClick={() => setCollapsed(c => !c)}
          style={{
            display: 'flex',
            alignItems: 'center',
            justifyContent: collapsed ? 'center' : 'flex-start',
            gap: 10,
            padding: collapsed ? '18px 0' : '18px 20px',
            borderTop: '1px solid rgba(255,255,255,0.07)',
            cursor: 'pointer',
            color: '#444',
            fontSize: 14,
            transition: 'color 0.15s',
            whiteSpace: 'nowrap',
            overflow: 'hidden',
          }}
          onMouseEnter={e => (e.currentTarget.style.color = '#fff')}
          onMouseLeave={e => (e.currentTarget.style.color = '#444')}
        >
          {collapsed
            ? <MenuUnfoldOutlined style={{ fontSize: 15 }} />
            : (
              <>
                <MenuFoldOutlined style={{ fontSize: 15, flexShrink: 0 }} />
                <span style={{ fontSize: 13 }}>Collapse</span>
              </>
            )
          }
        </div>
      </Sider>

      <Layout style={{ marginLeft: siderWidth, background: '#F5F5F5', transition: 'margin-left 0.2s' }}>
        <Content style={{ padding: '28px 24px', minHeight: '100vh' }}>
          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/search" element={<Search />} />
            <Route path="/leads" element={<Leads />} />
            <Route path="/messages" element={<Messages />} />
            <Route path="/receptionist" element={<Receptionist />} />
            <Route path="/export" element={<Export />} />
            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </Content>
      </Layout>
    </Layout>
  )
}
