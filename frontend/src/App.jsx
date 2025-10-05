import React, { useState, useEffect } from 'react';
import './App.css';
import { GoogleLogin, useGoogleLogin } from '@react-oauth/google';
import { useAuth } from './context/AuthContext';

function App() {

  const {token, login:authLogin, logout } = useAuth()
  
  // --- New State for our Form ---
  const [url, setUrl] = useState("");
  const [folderName, setFolderName] = useState('');
  const [tags, setTags] = useState([])
  const [ currentTag, setCurrentTag ] = useState('')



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

const handleAddTag = (e) => {
  // Add tag when user presses Enter
  if (e.key === 'Enter' && currentTag.trim() !== ''){
    e.preventDefault();
    if(!tags.includes(currentTag.trim())){
      setTags([...tags, currentTag.trim()])
    }
    setCurrentTag('')
  }
}

const handleRemoveTag = (tagToRemove) => {
  setTags(tags.filter(tag=> tag !== tagToRemove ))
}

const handleSubmit = (e) => {
  e.preventDefault();

  if(!token){
    alert("You must be logged in to save a video.")
    return
  }
  
  const videoData = {
    url: url,
    folder_name: folderName,
    tags: tags
  }

  fetch('http://127.0.0.1:8000/api/videos',{
    method: "POST",
    headers:{
      'Content-Type': 'application/json',
      'Authorization': `Bearer ${token}`,
    },
    body: JSON.stringify(videoData),
  })
  .then(response =>{
    if(!response.ok){
      throw new Error('Something went wrong')
    }
    return response.json()
  })
  .then(data => {
    console.log("Success:", data)
    alert("video saved successfully!")

    setUrl("");
    setFolderName('')
    setTags([]);
    setCurrentTag('')
  })
  .catch(error => {
    console.error("Error:", error);
    alert("Failed to save video.")
  })

}



 // how does token ? work

  return (
    <div className="App">
      <h1>Youtube Study Hub</h1>
      {token ? (
        <div>
          <p>
            Welcome! You are logged in.
          </p>
          <button onClick={logout}>Logout</button>
          
          <hr />

          {/* --- The New Form --- */}
          <h2>Save a New Video</h2>
          <form onSubmit={handleSubmit}>
            <div>
              <label>YouTube URL:</label>
              <input
                type="text"
                value={url}
                onChange={(e) => setUrl(e.target.value)}
                required
              />
            </div>
            <div>
              <label>Folder Name:</label>
              <input
                type="text"
                value={folderName}
                onChange={(e) => setFolderName(e.target.value)}
                required
              />
            </div>
            <div>
              <label>Tags:</label>
              <input
                type="text"
                value={currentTag}
                onChange={(e) => setCurrentTag(e.target.value)}
                onKeyDown={handleAddTag}
                placeholder="Add a tag and press Enter"
              />
              <div className="tags-container">
                {tags.map(tag => (
                  <span key={tag} className="tag-pill">
                    {tag}
                    <button type="button" onClick={() => handleRemoveTag(tag)}>x</button>
                  </span>
                ))}
              </div>
            </div>
            <button type="submit">Save Video</button>
          </form>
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