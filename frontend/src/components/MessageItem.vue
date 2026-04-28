<template>
  <div class="message-item" :class="`message-${message.role}`">
    <div class="message-avatar">
      <span v-if="message.role === 'user'">👤</span>
      <span v-else-if="message.role === 'assistant'">🤖</span>
      <span v-else>⚠️</span>
    </div>
    <div class="message-bubble">
      <div class="message-content" v-html="formattedContent"></div>
      <div class="message-time">{{ formattedTime }}</div>
    </div>
  </div>
</template>

<script>
export default {
  name: 'MessageItem',
  props: {
    message: {
      type: Object,
      required: true
    }
  },
  computed: {
    formattedContent() {
      // 简单的换行处理
      return this.message.content.replace(/\n/g, '<br>')
    },
    formattedTime() {
      const date = new Date(this.message.timestamp)
      return date.toLocaleTimeString('zh-CN', { 
        hour: '2-digit', 
        minute: '2-digit' 
      })
    }
  }
}
</script>

<style scoped>
.message-item {
  display: flex;
  gap: 12px;
  margin-bottom: 20px;
  animation: fadeInUp 0.3s ease-out;
}

.message-user {
  flex-direction: row-reverse;
}

.message-avatar {
  flex-shrink: 0;
  width: 36px;
  height: 36px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 18px;
  background-color: var(--surface);
  box-shadow: var(--shadow);
}

.message-user .message-avatar {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.message-bubble {
  max-width: 70%;
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.message-content {
  padding: 12px 16px;
  border-radius: 12px;
  word-wrap: break-word;
  line-height: 1.6;
}

.message-user .message-content {
  background-color: var(--user-message-bg);
  color: white;
  border-radius: 12px 12px 4px 12px;
}

.message-assistant .message-content {
  background-color: var(--assistant-message-bg);
  color: var(--text-primary);
  border: 1px solid var(--border-color);
  border-radius: 12px 12px 12px 4px;
}

.message-error .message-content {
  background-color: var(--error-bg);
  color: var(--error-text);
  border: 1px solid var(--error-border);
}

.message-time {
  font-size: 12px;
  color: var(--text-secondary);
  padding: 0 4px;
}

.message-user .message-time {
  text-align: right;
}

@media (max-width: 768px) {
  .message-bubble {
    max-width: 85%;
  }
}
</style>
