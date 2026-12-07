export type Language = 'en' | 'zh-CN'
export const copy = {
  en: {
    home: 'Home', study: 'Study', resources: 'Resources', todo: 'To-Do', apps: 'Apps',
    mechanics: 'Mechanics · Ch.3', plan: 'Study Plan', fresh: '6 new', brand: 'SP ONE',
    settings: 'Quick settings', close: 'Close', wifi: 'Wi-Fi', bluetooth: 'Bluetooth',
    network: 'Network', device: 'Accessory', none: 'Disconnected', volume: 'Volume',
    brightness: 'Brightness', language: 'Language', fullscreen: 'Enter fullscreen', exit: 'Exit fullscreen',
    keyboard: 'Keyboard', tryInput: 'Try the keyboard', retry: 'Retry', error: 'Could not sync settings',
    fullError: 'Fullscreen unavailable', space: 'Space', enter: 'Enter', hide: 'Hide',
    backspace: 'Backspace', previous: 'Previous candidates', next: 'Next candidates',
    input: 'Input preview', saving: 'Saving…', shift: 'Shift', letters: 'ABC', symbols: '123 / #',
  },
  'zh-CN': {
    home: '首页', study: '学习', resources: '资源', todo: '待办', apps: '应用',
    mechanics: '力学 · 第三章', plan: '学习计划', fresh: '6 项新增', brand: 'SP ONE',
    settings: '快捷设置', close: '关闭', wifi: '无线网络', bluetooth: '蓝牙',
    network: '网络', device: '外设', none: '未连接', volume: '音量',
    brightness: '亮度', language: '语言', fullscreen: '进入全屏', exit: '退出全屏',
    keyboard: '键盘', tryInput: '试用键盘', retry: '重试', error: '设置同步失败',
    fullError: '无法切换全屏', space: '空格', enter: '确认', hide: '收起',
    backspace: '退格', previous: '上一页候选词', next: '下一页候选词',
    input: '输入预览', saving: '保存中…', shift: '大小写', letters: 'ABC', symbols: '123 / #',
  },
}
export type Labels = typeof copy.en
export function formatDate(date: Date, language: Language) {
  const part = (options: Intl.DateTimeFormatOptions) => date.toLocaleDateString(language === 'en' ? 'en-GB' : language, options)
  const weekday = part({ weekday: 'long' })
  return language === 'zh-CN'
    ? `${date.getMonth()+1}月${date.getDate()}日 ${weekday}`
    : `${weekday} ${date.getDate()} ${part({month:'long'})}`
}
