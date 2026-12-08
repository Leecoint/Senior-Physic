export const resourceCopy = {
  en:{cloud:'Cloud collections',device:'On this device',join:'+ Join a Group',code:'Invitation code',
    submit:'Join',unavailable:'Cloud accounts and class groups will be available in a later release.',joined:'Joined',
    download:'Download',remove:'Remove offline copy',downloaded:'Downloaded',pdf:'PDF',image:'Image',video:'Video',audio:'Audio',
    documents:(n:number)=>n+' document'+(n===1?'':'s'),back:'Collections',close:'Close',retry:'Retry',
    error:'Could not open this resource.',syncError:'Could not update the library.',previous:'Previous page',next:'Next page',
    smaller:'Zoom out',larger:'Zoom in',fit:'Fit to screen',play:'Play',pause:'Pause',seek:'Position',volume:'Volume',
    full:'Fullscreen',exit:'Exit fullscreen',loading:'Loading…'},
  'zh-CN':{cloud:'云端合集',device:'本机资源',join:'+ 加入小组',code:'邀请码',submit:'加入',
    unavailable:'云端账号与班级小组功能将在后续阶段开放。',joined:'已加入',
    download:'下载到本地',remove:'移除离线缓存',downloaded:'已下载',pdf:'PDF',image:'图片',video:'视频',audio:'音频',
    documents:(n:number)=>n+' 份资料',back:'返回合集',close:'关闭',retry:'重试',error:'无法打开此资源。',syncError:'无法更新资源库。',
    previous:'上一页',next:'下一页',smaller:'缩小',larger:'放大',fit:'适应屏幕',play:'播放',pause:'暂停',seek:'播放进度',
    volume:'音量',full:'全屏',exit:'退出全屏',loading:'加载中…'},
}
export type ResourceLabels = typeof resourceCopy.en
