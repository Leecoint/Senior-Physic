export const studyCopy = {
  en: { create: '+ New chat', untitled: 'New chat', history: 'History', remove: 'Delete', ask: 'Ask anything...', send: 'Send',
    talk: 'Hold to talk', release: 'Release to transcribe · slide out to cancel', outside: 'Release to cancel',
    cancelled: 'Cancelled', working: 'Transcribing…', read: 'Read aloud', stop: 'Reading · tap to stop',
    error: 'Could not complete the request. Try again.', retry: 'Retry', empty: 'Start a new chat' },
  'zh-CN': {create: '+ 新建对话', untitled: '新对话', history: '历史记录', remove: '删除', ask: '随便问点什么…', send: '发送',
    talk: '按住说话', release: '松开识别，移出取消', outside: '松开取消',
    cancelled: '已取消', working: '识别中…', read: '朗读', stop: '朗读中 · 点击停止',
    error: '操作未完成，请重试。', retry: '重试', empty: '新建对话开始学习' },
}
export type StudyLabels = typeof studyCopy.en
