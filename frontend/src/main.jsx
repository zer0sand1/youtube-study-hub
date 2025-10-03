import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import './index.css'
import App from './App.jsx'
import {GoogleOAuthProvider} from "@react-oauth/google"
import { AuthProvider } from './context/AuthContext.jsx'





createRoot(document.getElementById('root')).render(
  <StrictMode>
    <GoogleOAuthProvider clientId='134599300385-9panimar86gucll66ghhvvunndv82qs2.apps.googleusercontent.com'>
    <AuthProvider>
          <App />

    </AuthProvider>
    </GoogleOAuthProvider>
    
  </StrictMode>,
)
