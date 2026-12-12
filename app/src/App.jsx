import { BrowserRouter, Link, Route, Routes } from 'react-router-dom'
import PageHeading from './components/PageHeading'
import SiteLayout from './layouts/SiteLayout'
import { siteRoutes } from './routes/siteRoutes'

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route element={<SiteLayout />}>
          {siteRoutes.map(({ path, Component }) => (
            <Route key={path} path={path} element={<Component />} />
          ))}
          <Route path="*" element={(
            <>
              <PageHeading>Page not found</PageHeading>
              <Link to="/" className="mt-4 inline-block text-sky-300 underline">Return home</Link>
            </>
          )} />
        </Route>
      </Routes>
    </BrowserRouter>
  )
}
