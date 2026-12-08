import type {Language} from '../i18n'
export interface LearningApp {id:string;name:Record<Language,string>;icon:string;open:()=>void}
export interface AppRegistry {readonly apps:readonly LearningApp[]}
export const appRegistry:AppRegistry={apps:[]}
