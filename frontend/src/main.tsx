import React from 'react'
import ReactDOM from 'react-dom/client'
import { BrowserRouter } from 'react-router-dom'
import { ConfigProvider } from 'antd'
import App from './App'
import './index.css'

const theme = {
  token: {
    colorPrimary: '#C5F135',
    colorPrimaryHover: '#D4F858',
    colorPrimaryActive: '#b8e02d',
    colorText: '#141414',
    colorTextSecondary: '#555555',
    colorBgContainer: '#ffffff',
    colorBgLayout: '#F5F5F5',
    colorBorder: '#E2E2E2',
    borderRadius: 8,
    borderRadiusLG: 12,
    fontFamily: "'Inter', -apple-system, BlinkMacSystemFont, sans-serif",
    fontSize: 14,
    controlHeight: 40,
    controlHeightSM: 32,
    controlHeightLG: 48,
  },
  components: {
    Button: {
      primaryColor: '#0D0D0D',
      colorPrimaryText: '#0D0D0D',
    },
    Menu: {
      darkItemBg: '#0D0D0D',
      darkSubMenuItemBg: '#0D0D0D',
      darkItemSelectedBg: '#C5F135',
      darkItemSelectedColor: '#0D0D0D',
      darkItemColor: '#A0A0A0',
      darkItemHoverColor: '#ffffff',
      darkItemHoverBg: 'rgba(255,255,255,0.06)',
      itemHeight: 44,
    },
    Layout: {
      siderBg: '#0D0D0D',
      triggerBg: '#1a1a1a',
    },
    Table: {
      headerBg: '#F5F5F5',
      headerColor: '#555555',
      rowHoverBg: '#fafafa',
    },
    Statistic: {
      titleFontSize: 13,
    },
  },
}

ReactDOM.createRoot(document.getElementById('root')!).render(
  <React.StrictMode>
    <BrowserRouter>
      <ConfigProvider theme={theme}>
        <App />
      </ConfigProvider>
    </BrowserRouter>
  </React.StrictMode>
)
