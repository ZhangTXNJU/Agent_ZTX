<template>
  <div class="app-container">
    <!-- 顶部标题栏 -->
    <header class="app-header">
      <div class="header-content">
        <h1 class="app-title">
          <span class="logo">🤖</span>
          AI Agent 智能助手
        </h1>
        <div class="connection-status" :class="connectionStatusClass">
          <span class="status-dot"></span>
          <span>{{ connectionStatus }}</span>
        </div>
      </div>
    </header>

    <!-- 消息列表区域 -->
    <main class="chat-container">
      <div class="messages-wrapper" ref="messagesWrapper">
        <!-- 欢迎消息 -->
        <div v-if="messages.length === 0" class="welcome-screen">
          <div class="welcome-icon">👋</div>
          <h2>你好！我是AI智能助手</h2>
          <p class="welcome-desc">我可以帮你回答问题、查询天气等</p>
          <div class="suggestions">
            <button 
              v-for="(suggestion, index) in suggestions" 
              :key="index"
              class="suggestion-btn"
              @click="sendSuggestion(suggestion)"
            >
              {{ suggestion }}
            </button>
          </div>
        </div>

        <!-- 消息列表 -->
        <div v-else class="messages-list">
          <MessageItem
            v-for="message in messages"
            :key="message.id"
            :message="message"
          />
          
          <!-- 加载指示器 -->
          <div v-if="isLoading" class="loading-indicator">
            <div class="loading-dots">
              <span></span>
              <span></span>
              <span></span>
            </div>
            <span>正在思考...</span>
          </div>
        </div>
      </div>
    </main>

    <!-- 底部输入区域 -->
    <footer class="input-area">
      <div class="input-container">
        <textarea
          v-model="userInput"
          class="input-field"
          placeholder="输入你的问题...（按Enter发送，Shift+Enter换行）"
          rows="1"
          ref="inputField"
          @keydown="handleKeydown"
          @input="autoResize"
          :disabled="!isConnected || isLoading"
        ></textarea>
        <button
          class="send-button"
          @click="sendMessage"
          :disabled="!canSend"
        >
          <svg viewBox="0 0 24 24" width="20" height="20" fill="currentColor">
            <path d="M2.01 21L23 12 2.01 3 2 10l15 2-15 2z"/>
          </svg>
        </button>
      </div>
      <div class="input-hint">
        支持查询全国52个城市的天气信息
      </div>
    </footer>
  </div>
</template>

<script>
import { ref, computed, onMounted, onUnmounted, nextTick } from 'vue'
import MessageItem from './components/MessageItem.vue'
import wsService from './services/websocket'

export default {
  name: 'App',
  components: {
    MessageItem
  },
  setup() {
    const messages = ref([])
    const userInput = ref('')
    const isLoading = ref(false)
    const connectionStatus = ref('连接中...')
    const isConnected = ref(false)
    const messagesWrapper = ref(null)
    const inputField = ref(null)

    const suggestions = [
      '北京的天气怎么样？',
      '上海今天天气如何？',
      '你能做什么？'
    ]

    const connectionStatusClass = computed(() => ({
      'status-connected': isConnected.value,
      'status-disconnected': !isConnected.value && connectionStatus.value !== '连接中...',
      'status-connecting': connectionStatus.value === '连接中...'
    }))

    const canSend = computed(() => {
      return isConnected.value && !isLoading.value && userInput.value.trim().length > 0
    })

    // 初始化
    onMounted(async () => {
      try {
        await wsService.init()
        
        // 监听消息
        wsService.onMessage(handleServerMessage)
        
        // 监听状态
        wsService.onStatus((status, message) => {
          connectionStatus.value = message
          isConnected.value = (status === 'connected')
        })
        
        // 聚焦输入框
        if (inputField.value) {
          inputField.value.focus()
        }
      } catch (error) {
        console.error('Failed to initialize:', error)
        connectionStatus.value = '连接失败'
      }
    })

    // 清理
    onUnmounted(() => {
      wsService.disconnect()
    })

    // 处理服务器消息
    function handleServerMessage(data) {
      if (data.type === 'assistant_message') {
        isLoading.value = false
        addMessage('assistant', data.payload.content)
      } else if (data.type === 'error') {
        isLoading.value = false
        addMessage('error', `错误: ${data.payload.message}`)
      }
    }

    // 添加消息
    function addMessage(role, content) {
      messages.value.push({
        id: Date.now() + Math.random(),
        role,
        content,
        timestamp: new Date().toISOString()
      })
      
      nextTick(() => {
        scrollToBottom()
      })
    }

    // 发送消息
    function sendMessage() {
      if (!canSend.value) return

      const content = userInput.value.trim()
      
      // 添加用户消息
      addMessage('user', content)
      
      // 发送到服务器
      const success = wsService.sendMessage(content)
      
      if (success) {
        userInput.value = ''
        isLoading.value = true
        
        // 重置输入框高度
        if (inputField.value) {
          inputField.value.style.height = 'auto'
        }
      } else {
        addMessage('error', '发送失败，请检查网络连接')
      }
    }

    // 发送建议问题
    function sendSuggestion(suggestion) {
      userInput.value = suggestion
      sendMessage()
    }

    // 键盘事件处理
    function handleKeydown(event) {
      if (event.key === 'Enter' && !event.shiftKey) {
        event.preventDefault()
        sendMessage()
      }
    }

    // 自动调整输入框高度
    function autoResize(event) {
      const textarea = event.target
      textarea.style.height = 'auto'
      textarea.style.height = Math.min(textarea.scrollHeight, 120) + 'px'
    }

    // 滚动到底部
    function scrollToBottom() {
      if (messagesWrapper.value) {
        messagesWrapper.value.scrollTop = messagesWrapper.value.scrollHeight
      }
    }

    return {
      messages,
      userInput,
      isLoading,
      connectionStatus,
      isConnected,
      connectionStatusClass,
      canSend,
      suggestions,
      messagesWrapper,
      inputField,
      sendMessage,
      sendSuggestion,
      handleKeydown,
      autoResize
    }
  }
}
</script>

<style scoped>
.app-container {
  height: 100vh;
  display: flex;
  flex-direction: column;
  background-color: var(--background);
}

/* 顶部标题栏 */
.app-header {
  background-color: var(--surface);
  border-bottom: 1px solid var(--border-color);
  box-shadow: var(--shadow);
  z-index: 10;
}

.header-content {
  max-width: 900px;
  margin: 0 auto;
  padding: 16px 24px;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.app-title {
  font-size: 20px;
  font-weight: 600;
  color: var(--text-primary);
  display: flex;
  align-items: center;
  gap: 8px;
}

.logo {
  font-size: 28px;
}

.connection-status {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 13px;
  color: var(--text-secondary);
}

.status-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background-color: #9ca3af;
}

.status-connected .status-dot {
  background-color: #10b981;
  animation: pulse 2s infinite;
}

.status-connecting .status-dot {
  background-color: #f59e0b;
}

.status-disconnected .status-dot {
  background-color: #ef4444;
}

/* 聊天容器 */
.chat-container {
  flex: 1;
  overflow: hidden;
  display: flex;
  flex-direction: column;
}

.messages-wrapper {
  flex: 1;
  overflow-y: auto;
  padding: 20px;
  max-width: 900px;
  width: 100%;
  margin: 0 auto;
}

/* 欢迎屏幕 */
.welcome-screen {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  min-height: 400px;
  text-align: center;
  padding: 40px 20px;
}

.welcome-icon {
  font-size: 64px;
  margin-bottom: 24px;
  animation: fadeInUp 0.6s ease-out;
}

.welcome-screen h2 {
  font-size: 28px;
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: 12px;
  animation: fadeInUp 0.6s ease-out 0.1s both;
}

.welcome-desc {
  font-size: 16px;
  color: var(--text-secondary);
  margin-bottom: 32px;
  animation: fadeInUp 0.6s ease-out 0.2s both;
}

.suggestions {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  justify-content: center;
  animation: fadeInUp 0.6s ease-out 0.3s both;
}

.suggestion-btn {
  padding: 10px 20px;
  background-color: var(--surface);
  border: 1px solid var(--border-color);
  border-radius: 20px;
  font-size: 14px;
  color: var(--text-primary);
  cursor: pointer;
  transition: all 0.2s;
}

.suggestion-btn:hover {
  background-color: var(--primary-color);
  color: white;
  border-color: var(--primary-color);
  transform: translateY(-2px);
  box-shadow: var(--shadow-lg);
}

/* 消息列表 */
.messages-list {
  padding-bottom: 20px;
}

/* 加载指示器 */
.loading-indicator {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px 0;
  color: var(--text-secondary);
  font-size: 14px;
}

.loading-dots {
  display: flex;
  gap: 4px;
}

.loading-dots span {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background-color: var(--primary-color);
  animation: pulse 1.4s infinite both;
}

.loading-dots span:nth-child(2) {
  animation-delay: 0.2s;
}

.loading-dots span:nth-child(3) {
  animation-delay: 0.4s;
}

/* 输入区域 */
.input-area {
  background-color: var(--surface);
  border-top: 1px solid var(--border-color);
  padding: 16px 24px;
}

.input-container {
  max-width: 900px;
  margin: 0 auto;
  display: flex;
  gap: 12px;
  align-items: flex-end;
}

.input-field {
  flex: 1;
  min-height: 44px;
  max-height: 120px;
  padding: 12px 16px;
  border: 2px solid var(--border-color);
  border-radius: 22px;
  font-size: 15px;
  font-family: inherit;
  resize: none;
  outline: none;
  transition: border-color 0.2s;
  line-height: 1.4;
}

.input-field:focus {
  border-color: var(--primary-color);
}

.input-field:disabled {
  background-color: #f9fafb;
  cursor: not-allowed;
}

.send-button {
  flex-shrink: 0;
  width: 44px;
  height: 44px;
  border-radius: 50%;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border: none;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.2s;
}

.send-button:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: var(--shadow-lg);
}

.send-button:active:not(:disabled) {
  transform: translateY(0);
}

.send-button:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.input-hint {
  max-width: 900px;
  margin: 8px auto 0;
  font-size: 12px;
  color: var(--text-secondary);
  text-align: center;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .header-content {
    padding: 12px 16px;
  }
  
  .app-title {
    font-size: 18px;
  }
  
  .messages-wrapper {
    padding: 16px;
  }
  
  .input-area {
    padding: 12px 16px;
  }
}
</style>
