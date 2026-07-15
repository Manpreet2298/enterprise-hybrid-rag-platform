export default function DepartmentSelector({departments,value,onChange}){
  return <select value={value} onChange={e=>onChange(e.target.value)}>
    {departments.map(d=><option key={d.department} value={d.department}>{d.department}</option>)}
  </select>
}
