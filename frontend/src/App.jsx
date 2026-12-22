import {useState} from 'react';

const BASE = import.meta.env.VITE_API_BASE || 'http://localhost:8000/api/v1';

async function request(path, {method = 'GET', body, token} = {}) {
  const response = await fetch(`${BASE}${path}`, {
    method,
    headers: {
      ...(body ? {'Content-Type': 'application/json'} : {}),
      ...(token ? {Authorization: `Bearer ${token}`} : {}),
    },
    ...(body ? {body: JSON.stringify(body)} : {}),
  });
  if (response.status === 204) return null;
  const payload = await response.json();
  if (!response.ok) throw new Error(payload.error?.message || `HTTP ${response.status}`);
  return payload.data;
}

export default function App() {
  const [user, setUser] = useState(null);
  const [token, setToken] = useState(''); // memory only: a lab simplification, not persistence
  const [mode, setMode] = useState('login');
  const [account, setAccount] = useState({fullName: '', email: '', password: ''});
  const [message, setMessage] = useState('');

  async function submitAccount(event) {
    event.preventDefault();
    setMessage('');
    try {
      const result = await request(`/auth/${mode}`, {method: 'POST', body: mode === 'login'
        ? {email: account.email, password: account.password}
        : account});
      setToken(result.accessToken);
      setUser(result.user);
      setAccount({fullName: '', email: '', password: ''});
    } catch (err) {setMessage(err.message);}
  }

  return <main className="container">
    <header className="hero"><span className="eyebrow">IUC · BTECH 3 CSE</span><h1>Gas Depot Locator</h1><p>Find a nearby depot with the cooking gas you need</p></header>
    <section className="panel">
      {!user ? <><h2>{mode === 'login' ? 'Sign in' : 'Create an account'}</h2>
        <form onSubmit={submitAccount} className="grid">
          {mode === 'register' && <label>Full name<input required minLength={2} value={account.fullName} onChange={e => setAccount({...account, fullName: e.target.value})}/></label>}
          <label>Email<input type="email" required value={account.email} onChange={e => setAccount({...account, email: e.target.value})}/></label>
          <label>Password<input type="password" required minLength={10} value={account.password} onChange={e => setAccount({...account, password: e.target.value})}/></label>
          <button>{mode === 'login' ? 'Sign in' : 'Register'}</button>
        </form><button className="link" onClick={() => setMode(mode === 'login' ? 'register' : 'login')}>{mode === 'login' ? 'New user? Register' : 'Already registered? Sign in'}</button></>
        : <div className="toolbar"><span>Signed in as <strong>{user.full_name}</strong> ({user.role})</span><button onClick={() => {setToken(''); setUser(null);}}>Sign out</button></div>}
      {message && <p role="alert" className="error">{message}</p>}
    </section>
    <footer>IUC · API Design and Integration · Group 03</footer>
  </main>;
}
