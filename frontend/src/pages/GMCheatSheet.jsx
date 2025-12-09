/**
 * GM Cheat Sheet - Printable reference for Game Masters
 * Contains all passwords, missions, challenges, and quick reference info
 */

import { useState, useEffect } from 'react'
import './GMCheatSheet.css'

const API_BASE = 'http://localhost:8333'

function GMCheatSheet() {
  const [passwords, setPasswords] = useState({})
  const [missions, setMissions] = useState([])
  const [challenges, setChallenges] = useState([])

  useEffect(() => {
    const fetchData = async () => {
      try {
        const [pwRes, missionsRes, challengesRes] = await Promise.all([
          fetch(`${API_BASE}/api/passwords`),
          fetch(`${API_BASE}/api/missions`),
          fetch(`${API_BASE}/api/challenges`)
        ])
        setPasswords(await pwRes.json())
        const mData = await missionsRes.json()
        setMissions(mData.missions || [])
        const cData = await challengesRes.json()
        setChallenges(cData.challenges || [])
      } catch (err) {
        console.error('Failed to fetch data:', err)
      }
    }
    fetchData()
  }, [])

  const handlePrint = () => {
    window.print()
  }

  return (
    <div className="gm-cheatsheet">
      {/* Print Button */}
      <button className="print-btn no-print" onClick={handlePrint}>
        🖨️ PRINT THIS PAGE
      </button>

      {/* Navigation Links */}
      <div className="nav-links no-print">
        <a href="/ai-chat-guide" className="nav-link">🤖 AI Chat Guide</a>
        <a href="/scorecard" className="nav-link">📋 Student Scorecard</a>
        <a href="/intel" className="nav-link">📄 Intel Documents</a>
        <a href="/" className="nav-link">← Back to Game</a>
      </div>

      {/* Header */}
      <header className="cheat-header">
        <h1>🎮 A.R.D.N. GAME MASTER CHEAT SHEET</h1>
        <p>Keep this handy during gameplay. Do NOT let players see this!</p>
      </header>

      {/* Quick Reference */}
      <section className="cheat-section">
        <h2>⚡ QUICK REFERENCE</h2>
        <div className="quick-ref">
          <div className="ref-item">
            <strong>Admin Panel:</strong> http://localhost:3333/admin
          </div>
          <div className="ref-item">
            <strong>Main Display:</strong> http://localhost:3333
          </div>
          <div className="ref-item">
            <strong>API Base:</strong> http://localhost:8333
          </div>
        </div>
      </section>

      {/* Phase 1 - Entry Challenges */}
      <section className="cheat-section phase1">
        <h2>🚀 PHASE 1 - ENTRY CHALLENGES</h2>
        <p className="section-note">Physical challenges before accessing the main room (5 pts each)</p>
        <table className="cheat-table">
          <thead>
            <tr>
              <th>CHALLENGE</th>
              <th>DESCRIPTION</th>
              <th>POINTS</th>
            </tr>
          </thead>
          <tbody>
            <tr><td className="code-cell">Disguise</td><td>Players must dress as technicians/agents</td><td className="effect-cell">5 pts</td></tr>
            <tr><td className="code-cell">Decrypt Email</td><td>Decode the entry instructions</td><td className="effect-cell">5 pts</td></tr>
            <tr><td className="code-cell">Dodge Lazers</td><td>Navigate through laser grid</td><td className="effect-cell">5 pts</td></tr>
            <tr><td className="code-cell">Pick Locks (2)</td><td>Open locked cases/doors</td><td className="effect-cell">5 pts</td></tr>
          </tbody>
        </table>
      </section>

      {/* Phase 2 - Image Clue Words */}
      <section className="cheat-section phase2">
        <h2>🖼️ PHASE 2 - IMAGE CLUE WORDS</h2>
        <p className="section-note">Words hidden in sector images around the room (5 pts each, -10% to sector)</p>
        <table className="cheat-table">
          <thead>
            <tr>
              <th>CODE</th>
              <th>TARGET SECTOR</th>
              <th>EFFECT</th>
            </tr>
          </thead>
          <tbody>
            <tr><td className="code-cell">FLATLINE</td><td>Healthcare 🏥</td><td className="effect-cell">-10%</td></tr>
            <tr><td className="code-cell">POISONED</td><td>Water 💧</td><td className="effect-cell">-10%</td></tr>
            <tr><td className="code-cell">HELPLESS</td><td>Emergency 🚨</td><td className="effect-cell">-10%</td></tr>
            <tr><td className="code-cell">BANKRUPT</td><td>Financial 💰</td><td className="effect-cell">-10%</td></tr>
            <tr><td className="code-cell">EXPOSED</td><td>Government 🛡️</td><td className="effect-cell">-10%</td></tr>
            <tr><td className="code-cell">DECEIVED</td><td>Media 📺</td><td className="effect-cell">-10%</td></tr>
            <tr><td className="code-cell">MELTDOWN</td><td>Nuclear ☢️</td><td className="effect-cell">-10%</td></tr>
            <tr><td className="code-cell">BLACKOUT</td><td>Power ⚡</td><td className="effect-cell">-10%</td></tr>
            <tr><td className="code-cell">BLINDED</td><td>Satellite 🛰️</td><td className="effect-cell">-10%</td></tr>
            <tr><td className="code-cell">STARVING</td><td>Supply 📦</td><td className="effect-cell">-10%</td></tr>
            <tr><td className="code-cell">SILENCE</td><td>Telecom 📡</td><td className="effect-cell">-10%</td></tr>
            <tr><td className="code-cell">DERAILED</td><td>Transport 🚆</td><td className="effect-cell">-10%</td></tr>
          </tbody>
        </table>
      </section>

      {/* Phase 3 - Intel Document Codes */}
      <section className="cheat-section phase3">
        <h2>📄 PHASE 3 - INTEL DOCUMENT CODES</h2>
        <p className="section-note">Codes from crypto challenges in Intel Documents (5 pts each)</p>
        <table className="cheat-table">
          <thead>
            <tr>
              <th>CODE</th>
              <th>TARGET SECTOR</th>
              <th>EFFECT</th>
              <th>CIPHER TYPE</th>
            </tr>
          </thead>
          <tbody>
            <tr><td className="code-cell">SWORDFISH</td><td>Financial 💰</td><td className="effect-cell">-15%</td><td>MD5 Hash</td></tr>
            <tr><td className="code-cell">SIGNAL_CLEAR</td><td>Telecom 📡</td><td className="effect-cell">-15%</td><td>Base64</td></tr>
            <tr><td className="code-cell">GRID_ISOLATE</td><td>Power ⚡</td><td className="effect-cell">-20%</td><td>Hex Dump</td></tr>
            <tr><td className="code-cell">AQUA_SAFE</td><td>Water 💧</td><td className="effect-cell">-20%</td><td>Element Symbols</td></tr>
            <tr><td className="code-cell">FLIGHT_HALT</td><td>Transport 🚆</td><td className="effect-cell">-15%</td><td>Binary</td></tr>
            <tr><td className="code-cell">PATIENT_ZERO</td><td>Healthcare 🏥</td><td className="effect-cell">-15%</td><td>HL7 Message</td></tr>
            <tr><td className="code-cell">DEFCON_ALPHA</td><td>Government 🛡️</td><td className="effect-cell">-25%</td><td>XOR Cipher</td></tr>
            <tr><td className="code-cell">RESCUE_TEAM</td><td>Emergency 🚨</td><td className="effect-cell">-20%</td><td>Morse Code</td></tr>
            <tr><td className="code-cell">ORBIT_SYNC</td><td>Satellite 🛰️</td><td className="effect-cell">-25%</td><td>Octal</td></tr>
            <tr><td className="code-cell">CARGO_STOP</td><td>Supply 📦</td><td className="effect-cell">-15%</td><td>ROT13</td></tr>
            <tr><td className="code-cell">BROADCAST_OFF</td><td>Media 📺</td><td className="effect-cell">-15%</td><td>URL Encode</td></tr>
            <tr><td className="code-cell">REACTOR_COLD</td><td>Nuclear ☢️</td><td className="effect-cell">-30%</td><td>Acrostic</td></tr>
          </tbody>
        </table>
      </section>

      {/* Special Codes */}
      <section className="cheat-section special">
        <h2>⚡ SPECIAL CODES</h2>
        <p className="section-note">Emergency/master codes</p>
        <table className="cheat-table">
          <thead>
            <tr>
              <th>CODE</th>
              <th>TARGET</th>
              <th>EFFECT</th>
              <th>NOTES</th>
            </tr>
          </thead>
          <tbody>
            <tr><td className="code-cell">GLOBAL_RESET</td><td>ALL SECTORS</td><td className="effect-cell">-10%</td><td>One-time use</td></tr>
            <tr><td className="code-cell">BACKDOOR_EXIT</td><td>ALL SECTORS</td><td className="effect-cell">-5%</td><td>Reusable emergency</td></tr>
          </tbody>
        </table>
      </section>

      {/* All Passwords (Dynamic from API) */}
      <section className="cheat-section">
        <h2>🔐 ALL SECURITY CODES (Live Status)</h2>
        <p className="section-note">Real-time status from backend - shows if codes have been used</p>
        <table className="cheat-table">
          <thead>
            <tr>
              <th>CODE</th>
              <th>TARGET</th>
              <th>EFFECT</th>
              <th>STATUS</th>
            </tr>
          </thead>
          <tbody>
            {Object.entries(passwords).map(([code, pw]) => (
              <tr key={code} className={pw.used ? 'used' : ''}>
                <td className="code-cell">{code}</td>
                <td>{pw.domain_id || 'ALL SECTORS'}</td>
                <td className="effect-cell">-{pw.reduction_percent}%</td>
                <td>{pw.used ? '✅ USED' : '⏳ Available'}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>

      {/* Missions */}
      <section className="cheat-section">
        <h2>📋 MISSIONS (Physical Puzzles)</h2>
        <p className="section-note">Mark complete/failed via Admin panel or API</p>
        <table className="cheat-table">
          <thead>
            <tr>
              <th>MISSION</th>
              <th>TARGET</th>
              <th>SUCCESS</th>
              <th>FAILURE</th>
              <th>NOTES</th>
            </tr>
          </thead>
          <tbody>
            {missions.map(m => (
              <tr key={m.id}>
                <td className="code-cell">{m.name}</td>
                <td>
                  {m.adjustment_type === 'all' ? 'ALL' : 
                   m.adjustment_type === 'multiple' ? m.target_sectors?.join(', ') : 
                   m.target_sector}
                </td>
                <td className="effect-cell success">-{m.success_reduction}%</td>
                <td className="effect-cell fail">+{m.failure_penalty}%</td>
                <td>{m.lock_on_complete ? '🔒 Locks sector' : ''}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>

      {/* Challenge Answers */}
      <section className="cheat-section">
        <h2>🧩 CHAT CHALLENGE ANSWERS</h2>
        <p className="section-note">When players ask ARDN for riddles - here are the answers!</p>
        <table className="cheat-table challenges">
          <thead>
            <tr>
              <th>TYPE</th>
              <th>QUESTION (Summary)</th>
              <th>ANSWER</th>
              <th>REWARD</th>
            </tr>
          </thead>
          <tbody>
            {challenges.map(c => (
              <tr key={c.id}>
                <td>{c.type}</td>
                <td className="question-cell">{c.question.slice(0, 60)}...</td>
                <td className="answer-cell">
                  {c.id.includes('echo') ? 'ECHO' :
                   c.id.includes('fire') ? 'FIRE' :
                   c.id.includes('map') ? 'MAP' :
                   c.id.includes('silence') || c.id.includes('footsteps') ? 'FOOTSTEPS' :
                   c.id.includes('tomorrow') ? 'TOMORROW' :
                   c.id.includes('darkness') || c.id.includes('joke') ? 'JOKE' :
                   c.id.includes('stamp') || c.id.includes('paradox') ? 'STAMP' :
                   c.id.includes('coin') || c.id.includes('hole') ? 'COIN' :
                   c.id.includes('virus') ? '1971' :
                   c.id.includes('turing') ? 'TURING TEST' :
                   c.id.includes('binary') ? 'HELP' :
                   c.id.includes('caesar') ? 'SECURITY' :
                   c.id.includes('doors') ? 'Ask other guard' :
                   c.id.includes('anagram') ? 'FIREWALL' :
                   c.id.includes('sequence') ? 'HTTPS' :
                   '(see full question)'}
                </td>
                <td className="effect-cell">
                  {c.reward_type === 'time_bonus' ? `+${c.reward_amount}s` : `-${c.reward_amount}%`}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>

      {/* API Quick Reference */}
      <section className="cheat-section">
        <h2>🔌 API COMMANDS (For Physical Puzzles)</h2>
        <p className="section-note">Use these with Raspberry Pi / Arduino triggers</p>
        <div className="api-commands">
          <div className="api-cmd">
            <code>POST /api/mission/complete</code>
            <span>{"{"}"mission_id": "firewall_breach"{"}"}</span>
          </div>
          <div className="api-cmd">
            <code>POST /api/mission/failed</code>
            <span>{"{"}"mission_id": "firewall_breach"{"}"}</span>
          </div>
          <div className="api-cmd">
            <code>POST /api/sector/adjust</code>
            <span>{"{"}"sector_id": "power", "adjustment": -20{"}"}</span>
          </div>
          <div className="api-cmd">
            <code>POST /api/sector/secure/nuclear</code>
            <span>Fully secure a sector (0% + locked)</span>
          </div>
          <div className="api-cmd">
            <code>POST /api/game/start</code>
            <span>Start the attack simulation</span>
          </div>
          <div className="api-cmd">
            <code>POST /api/game/stop</code>
            <span>Pause the attack</span>
          </div>
          <div className="api-cmd">
            <code>POST /api/game/reset</code>
            <span>Reset everything to start</span>
          </div>
        </div>
      </section>

      {/* Emergency Procedures */}
      <section className="cheat-section emergency">
        <h2>🚨 EMERGENCY PROCEDURES</h2>
        <div className="emergency-list">
          <div className="emergency-item">
            <strong>PLAYER STUCK:</strong> Use Admin panel to reduce sector or reveal hint
          </div>
          <div className="emergency-item">
            <strong>TECHNICAL ISSUE:</strong> Stop game, fix issue, restart
          </div>
          <div className="emergency-item">
            <strong>TIME RUNNING OUT:</strong> Inject easy challenge or give password hint
          </div>
          <div className="emergency-item">
            <strong>NEED INSTANT WIN:</strong> Secure all sectors via Admin panel
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="cheat-footer">
        <p>A.R.D.N. - Autonomous Rogue Digital Network</p>
        <p>🔴 GAME MASTER EYES ONLY 🔴</p>
      </footer>
    </div>
  )
}

export default GMCheatSheet


