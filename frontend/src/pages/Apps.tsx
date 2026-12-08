import { Icon } from '../components/Icon'
import { PageHeader } from '../components/PageHeader'
import { copy,Language } from '../i18n'
import { todoCopy } from '../i18n/todo'
import { AppRegistry,appRegistry } from '../services/apps'
export function Apps({language,registry=appRegistry}:{language:Language,registry?:AppRegistry}){
  return <main className="subpage screen apps-screen"><PageHeader home={copy[language].home} title={copy[language].apps}/>
    {registry.apps.length===0?<div className="apps-empty"><Icon name="layout-grid"/><p>{todoCopy[language].noApps}</p></div>:
      <div className="app-list">{registry.apps.map(app=><button key={app.id} onClick={app.open}><Icon name={app.icon}/>{app.name[language]}</button>)}</div>}
  </main>
}
