import React, { useState, useEffect } from 'react';
import './App.css';
import { GoogleLogin, useGoogleLogin } from '@react-oauth/google';
import { useAuth } from './context/AuthContext';

function App() {

  const {token, login:authLogin, logout } = useAuth()
  
  const handleLoginSuccess = (codeResponse) =>{
  fetch('http://127.0.0.1:8000/api/auth/google', {
    method: 'Post',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({code: codeResponse.code })
  })
  .then(response => response.json())
  .then(data => {
    if (data.access_token){
      authLogin(data.access_token)
    }
  })
  .catch(error =>{
    console.error("Error sending code to backend:", error)
  })

}


  const googleLogin = useGoogleLogin({
    onSuccess: handleLoginSuccess,
    flow: 'auth-code'
  })

  return (
    <div className="App">
      <h1>Youtube Study Hub</h1>
      {token ? (
        <div>
          <p>
            Welcome! You are logged in.
          </p>
          <button onClick={logout}>Logout</button>
        </div>
      ) : (
        <button onClick={() => googleLogin()} >
          Sign in with Google
        </button>
      )}
    </div>
  )

}

export default App;