/**
 * WebSocket客户端服务
 * 
 * 处理与后端的WebSocket连接、消息发送和接收
 */

const API_BASE = 'http://localhost:8000'
const WS_BASE = 'ws://localhost:8000'

class WebSocketService {
  constructor() {
    this.ws = null
    this.sessionId = null
    this.messageHandlers = []
    this.statusHandlers = []
    this.reconnectAttempts = 0
    this.maxReconnectAttempts = 5
  }

  /**
   * 初始化：创建会话并连接WebSocket
   */
  async init() {
    try {
      // 1. 创建会话
      const response = await fetch(`${API_BASE}/sessions`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({})
      })

      if (!response.ok) {
        throw new Error('Failed to create session')
      }

      const session = await response.json()
      this.sessionId = session.session_id

      // 2. 连接WebSocket
      this.connect()

      return this.sessionId
    } catch (error) {
      console.error('Init error:', error)
      this.notifyStatus('error', '初始化失败: ' + error.message)
      throw error
    }
  }

  /**
   * 连接WebSocket
   */
  connect() {
    if (!this.sessionId) {
      console.error('No session ID')
      return
    }

    this.ws = new WebSocket(`${WS_BASE}/ws/${this.sessionId}`)

    this.ws.onopen = () => {
      console.log('WebSocket connected')
      this.reconnectAttempts = 0
      this.notifyStatus('connected', '已连接')
    }

    this.ws.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data)
        this.handleMessage(data)
      } catch (error) {
        console.error('Message parse error:', error)
      }
    }

    this.ws.onerror = (error) => {
      console.error('WebSocket error:', error)
      this.notifyStatus('error', '连接错误')
    }

    this.ws.onclose = () => {
      console.log('WebSocket closed')
      this.notifyStatus('disconnected', '连接已断开')
      this.attemptReconnect()
    }
  }

  /**
   * 尝试重连
   */
  attemptReconnect() {
    if (this.reconnectAttempts < this.maxReconnectAttempts) {
      this.reconnectAttempts++
      const delay = Math.min(1000 * Math.pow(2, this.reconnectAttempts), 10000)
      
      console.log(`Reconnecting in ${delay}ms (attempt ${this.reconnectAttempts})`)
      this.notifyStatus('reconnecting', `重连中 (${this.reconnectAttempts}/${this.maxReconnectAttempts})`)
      
      setTimeout(() => {
        this.connect()
      }, delay)
    } else {
      this.notifyStatus('error', '连接失败，请刷新页面')
    }
  }

  /**
   * 发送消息
   */
  sendMessage(content) {
    if (!this.ws || this.ws.readyState !== WebSocket.OPEN) {
      console.error('WebSocket not ready')
      return false
    }

    this.ws.send(JSON.stringify({
      type: 'user_message',
      payload: { content }
    }))

    return true
  }

  /**
   * 处理服务器消息
   */
  handleMessage(data) {
    this.messageHandlers.forEach(handler => {
      try {
        handler(data)
      } catch (error) {
        console.error('Handler error:', error)
      }
    })
  }

  /**
   * 通知状态变化
   */
  notifyStatus(status, message) {
    this.statusHandlers.forEach(handler => {
      try {
        handler(status, message)
      } catch (error) {
        console.error('Status handler error:', error)
      }
    })
  }

  /**
   * 注册消息处理器
   */
  onMessage(handler) {
    this.messageHandlers.push(handler)
  }

  /**
   * 注册状态处理器
   */
  onStatus(handler) {
    this.statusHandlers.push(handler)
  }

  /**
   * 断开连接
   */
  disconnect() {
    if (this.ws) {
      this.ws.close()
      this.ws = null
    }
  }
}

// 导出单例
export default new WebSocketService()
