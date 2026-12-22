// The page that hosts the experience provides how a transition is played and
// how a destination is entered; interaction buttons read it from context.
import { createContext, useContext } from 'react'

export const NavigationHostContext = createContext(null)

export function useNavigationHost() {
  return useContext(NavigationHostContext)
}
