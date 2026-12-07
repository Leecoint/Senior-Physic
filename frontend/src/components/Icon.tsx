export function Icon({name}: {name:string}) {
  return <img className="icon" src={'/assets/icons/' + name + '.svg'} alt="" draggable={false} />
}
