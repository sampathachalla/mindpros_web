import { createContext, useContext } from 'react'

export const HeadingLevelContext = createContext(1)

export default function PageHeading({ children }) {
  const level = useContext(HeadingLevelContext)
  const Tag = level === 2 ? 'h2' : 'h1'
  return <Tag className="text-4xl font-bold tracking-tight">{children}</Tag>
}
