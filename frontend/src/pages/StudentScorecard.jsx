/**
 * Student Scorecard - Track student achievements and points
 * GM Dashboard for managing up to 40 students
 */

import { useState, useEffect, useCallback, useRef } from 'react'
import { API_BASE } from '../config'
import './StudentScorecard.css'

// Category definitions with colors
const CATEGORIES = {
  phase1: { name: 'Phase 1', icon: '🚀', color: '#ff6b35' },
  phase2: { name: 'Phase 2', icon: '🖼️', color: '#e91e63' },
  phase3: { name: 'Phase 3', icon: '📄', color: 'var(--cyan)' },
  password: { name: 'Passwords', icon: '🔐', color: 'var(--green)' },
  riddle: { name: 'Riddles', icon: '🧩', color: 'var(--purple)' },
  custom: { name: 'Custom', icon: '⚡', color: 'var(--yellow)' },
}

// Default achievement columns with point values
const DEFAULT_COLUMNS = [
  // Phase 1 - Entry challenges
  { id: 'phase1_disguise', name: 'Disguise', points: 5, category: 'phase1' },
  { id: 'phase1_decrypt', name: 'Decrypt Email', points: 5, category: 'phase1' },
  { id: 'phase1_lazers', name: 'Dodge Lazers', points: 5, category: 'phase1' },
  { id: 'phase1_locks', name: 'Pick Locks (2)', points: 5, category: 'phase1' },
  { id: 'phase1_ownpicks', name: 'Own Picks', points: 5, category: 'phase1' },
  { id: 'phase1_shot', name: 'SHOT', points: -1, category: 'phase1' },
  
  // Phase 2 - Image Clue Words (find words hidden in sector images)
  { id: 'phase2_flatline', name: 'FLATLINE', points: 5, category: 'phase2' },
  { id: 'phase2_poisoned', name: 'POISONED', points: 5, category: 'phase2' },
  { id: 'phase2_helpless', name: 'HELPLESS', points: 5, category: 'phase2' },
  { id: 'phase2_bankrupt', name: 'BANKRUPT', points: 5, category: 'phase2' },
  { id: 'phase2_exposed', name: 'EXPOSED', points: 5, category: 'phase2' },
  { id: 'phase2_deceived', name: 'DECEIVED', points: 5, category: 'phase2' },
  { id: 'phase2_meltdown', name: 'MELTDOWN', points: 5, category: 'phase2' },
  { id: 'phase2_blackout', name: 'BLACKOUT', points: 5, category: 'phase2' },
  { id: 'phase2_blinded', name: 'BLINDED', points: 5, category: 'phase2' },
  { id: 'phase2_starving', name: 'STARVING', points: 5, category: 'phase2' },
  { id: 'phase2_silence', name: 'SILENCE', points: 5, category: 'phase2' },
  { id: 'phase2_derailed', name: 'DERAILED', points: 5, category: 'phase2' },
  
  // Phase 3 - Intel Documents
  { id: 'intel_1', name: 'Intel: Firewall Log', points: 5, category: 'phase3' },
  { id: 'intel_2', name: 'Intel: Access Manifest', points: 5, category: 'phase3' },
  { id: 'intel_3', name: 'Intel: Incident Report', points: 5, category: 'phase3' },
  { id: 'intel_4', name: 'Intel: Maintenance Log', points: 5, category: 'phase3' },
  { id: 'intel_5', name: 'Intel: Chat Transcript', points: 5, category: 'phase3' },
  { id: 'intel_6', name: 'Intel: Anomaly Report', points: 5, category: 'phase3' },
  { id: 'intel_7', name: 'Intel: Config Backup', points: 5, category: 'phase3' },
  { id: 'intel_8', name: 'Intel: Network Traffic', points: 5, category: 'phase3' },
  { id: 'intel_9', name: 'Intel: Security Alert', points: 5, category: 'phase3' },
  { id: 'intel_10', name: 'Intel: Corrupted File', points: 5, category: 'phase3' },
  
  // Passwords from the game
  { id: 'pw_phoenix', name: 'PW: PHOENIX-7X', points: 10, category: 'password' },
  { id: 'pw_quantum', name: 'PW: QUANTUM-SHIELD', points: 10, category: 'password' },
  { id: 'pw_neural', name: 'PW: NEURAL-LOCK', points: 10, category: 'password' },
  { id: 'pw_cipher', name: 'PW: CIPHER-OMEGA', points: 10, category: 'password' },
  { id: 'pw_zero', name: 'PW: ZERO-DAY', points: 10, category: 'password' },
  
  // AI Chat Challenges
  { id: 'riddle_1', name: 'Riddle: Binary', points: 15, category: 'riddle' },
  { id: 'riddle_2', name: 'Riddle: Logic', points: 15, category: 'riddle' },
  { id: 'riddle_3', name: 'Riddle: Crypto', points: 15, category: 'riddle' },
]

// Create empty student row
const createEmptyStudent = (index) => ({
  id: `student_${index}`,
  firstName: '',
  lastName: '',
  achievements: {}
})

// Create 42 empty students (7 teams of 6)
const createEmptyRoster = () => 
  Array.from({ length: 42 }, (_, i) => createEmptyStudent(i + 1))

function StudentScorecard() {
  const [students, setStudents] = useState(createEmptyRoster())
  const [columns, setColumns] = useState(DEFAULT_COLUMNS)
  const [showAddColumn, setShowAddColumn] = useState(false)
  const [newColumn, setNewColumn] = useState({ name: '', points: 0 })
  const [gameState, setGameState] = useState(null)
  const [filter, setFilter] = useState('all') // all, active, completed
  const [categoryFilter, setCategoryFilter] = useState('all') // all, phase1, password, intel, riddle, custom
  
  // Refs for synchronized scrolling
  const topScrollRef = useRef(null)
  const bottomScrollRef = useRef(null)
  const tableContainerRef = useRef(null)
  const tableRef = useRef(null)
  const [tableWidth, setTableWidth] = useState(0)

  // Enable scrolling on this page
  useEffect(() => {
    document.documentElement.classList.add('scorecard-page-active')
    return () => {
      document.documentElement.classList.remove('scorecard-page-active')
    }
  }, [])

  // Sync scroll between top scrollbar, table container, and bottom scrollbar
  useEffect(() => {
    const topScroll = topScrollRef.current
    const tableContainer = tableContainerRef.current
    const bottomScroll = bottomScrollRef.current

    if (!topScroll || !tableContainer || !bottomScroll) return

    let isSyncing = false

    const syncFromTop = () => {
      if (isSyncing) return
      isSyncing = true
      tableContainer.scrollLeft = topScroll.scrollLeft
      bottomScroll.scrollLeft = topScroll.scrollLeft
      isSyncing = false
    }

    const syncFromTable = () => {
      if (isSyncing) return
      isSyncing = true
      topScroll.scrollLeft = tableContainer.scrollLeft
      bottomScroll.scrollLeft = tableContainer.scrollLeft
      isSyncing = false
    }

    const syncFromBottom = () => {
      if (isSyncing) return
      isSyncing = true
      topScroll.scrollLeft = bottomScroll.scrollLeft
      tableContainer.scrollLeft = bottomScroll.scrollLeft
      isSyncing = false
    }

    topScroll.addEventListener('scroll', syncFromTop)
    tableContainer.addEventListener('scroll', syncFromTable)
    bottomScroll.addEventListener('scroll', syncFromBottom)

    return () => {
      topScroll.removeEventListener('scroll', syncFromTop)
      tableContainer.removeEventListener('scroll', syncFromTable)
      bottomScroll.removeEventListener('scroll', syncFromBottom)
    }
  }, [])

  // Update table width for top scrollbar
  useEffect(() => {
    const updateWidth = () => {
      if (tableRef.current) {
        const width = tableRef.current.scrollWidth
        setTableWidth(width)
      }
    }
    
    // Initial measurement
    updateWidth()
    
    // Measure after render settles
    const timer1 = setTimeout(updateWidth, 100)
    const timer2 = setTimeout(updateWidth, 500)
    
    // Listen to window resize
    window.addEventListener('resize', updateWidth)
    
    return () => {
      window.removeEventListener('resize', updateWidth)
      clearTimeout(timer1)
      clearTimeout(timer2)
    }
  }, [columns, students, categoryFilter])

  // Track if we've loaded from server
  const [serverVersion, setServerVersion] = useState(0)
  const serverVersionRef = useRef(0)
  const [isSaving, setIsSaving] = useState(false)
  const [lastSaved, setLastSaved] = useState(null)
  const saveTimeoutRef = useRef(null)
  const hasUserMadeChanges = useRef(false)  // CRITICAL: Don't save until user makes a change
  const isInitialLoad = useRef(true)  // Prevent saving during initial load
  const isUserTyping = useRef(false)  // Block incoming updates while user is typing
  const typingTimeoutRef = useRef(null)  // Timer to reset typing flag
  
  // Keep ref in sync with state
  useEffect(() => {
    serverVersionRef.current = serverVersion
  }, [serverVersion])
  
  // Load saved data on mount - prefer server data over localStorage
  useEffect(() => {
    // First try to load from server
    fetch(`${API_BASE}/api/scorecard`)
      .then(res => res.json())
      .then(data => {
        if (data.students && data.students.length > 0) {
          console.log('[Scorecard] Loaded from server, version:', data.version)
          setStudents(data.students)
          if (data.columns && data.columns.length > 0) {
            setColumns(data.columns)
          }
          setServerVersion(data.version || 0)
        } else {
          // Fall back to localStorage if server is empty
          const saved = localStorage.getItem('ardn_scorecard')
          if (saved) {
            try {
              const localData = JSON.parse(saved)
              if (localData.students) setStudents(localData.students)
              if (localData.columns) setColumns(localData.columns)
              console.log('[Scorecard] Loaded from localStorage (server empty)')
            } catch (e) {
              console.error('Failed to load scorecard:', e)
            }
          }
        }
        // Mark initial load as complete AFTER setting data
        setTimeout(() => { isInitialLoad.current = false }, 100)
      })
      .catch(() => {
        // Server not available, use localStorage
        const saved = localStorage.getItem('ardn_scorecard')
        if (saved) {
          try {
            const data = JSON.parse(saved)
            if (data.students) setStudents(data.students)
            if (data.columns) setColumns(data.columns)
            console.log('[Scorecard] Loaded from localStorage (server unavailable)')
          } catch (e) {
            console.error('Failed to load scorecard:', e)
          }
        }
        // Mark initial load as complete
        setTimeout(() => { isInitialLoad.current = false }, 100)
      })
    
    // Fetch game state
    fetch(`${API_BASE}/api/state`)
      .then(res => res.json())
      .then(data => setGameState(data))
      .catch(() => {})
  }, [])

  // WebSocket connection to listen for team password achievements
  useEffect(() => {
    const wsUrl = API_BASE.replace('http', 'ws') + '/ws/state'
    let ws = null
    let reconnectTimer = null
    
    const connect = () => {
      ws = new WebSocket(wsUrl)
      
      ws.onopen = () => {
        console.log('[Scorecard] WebSocket connected')
      }
      
      ws.onmessage = (event) => {
        try {
          const msg = JSON.parse(event.data)
          
          // Listen for team password achievements
          if (msg.type === 'team_password_achievement') {
            const { team_num, password_code, password_id } = msg.data
            console.log(`[Scorecard] Team ${team_num} got password: ${password_code}`)
            
            // Mark all students in this team with the achievement
            if (password_id) {
              setStudents(prev => {
                const teamStartIndex = (team_num - 1) * 6  // Teams are 1-indexed, 6 students each
                const teamEndIndex = teamStartIndex + 6
                
                return prev.map((student, index) => {
                  // Only update students in this team
                  if (index >= teamStartIndex && index < teamEndIndex) {
                    return {
                      ...student,
                      achievements: {
                        ...student.achievements,
                        [password_id]: true
                      }
                    }
                  }
                  return student
                })
              })
            }
          }
          
          // Also update game state when it changes
          if (msg.type === 'state_update' && msg.data) {
            setGameState(msg.data)
          }
          
          // Listen for scorecard updates from other GMs
          if (msg.type === 'scorecard_update' && msg.data) {
            const { students: newStudents, columns: newColumns, version } = msg.data
            
            // DON'T apply updates while user is actively typing - prevents losing characters
            if (isUserTyping.current) {
              console.log(`[Scorecard] Ignoring update v${version} - user is typing`)
              return
            }
            
            // Only apply if this is a newer version than what we have (use ref to avoid stale closure)
            if (version > serverVersionRef.current) {
              console.log(`[Scorecard] Received update from server, version: ${version}`)
              setStudents(newStudents)
              if (newColumns && newColumns.length > 0) {
                setColumns(newColumns)
              }
              setServerVersion(version)
              setLastSaved(new Date().toLocaleTimeString())
            }
          }
        } catch (e) {
          // Ignore parse errors
        }
      }
      
      ws.onclose = () => {
        console.log('[Scorecard] WebSocket disconnected, reconnecting...')
        reconnectTimer = setTimeout(connect, 3000)
      }
      
      ws.onerror = () => {
        ws.close()
      }
    }
    
    connect()
    
    return () => {
      if (reconnectTimer) clearTimeout(reconnectTimer)
      if (ws) ws.close()
    }
  }, [])

  // Save to server (debounced)
  const saveToServer = useCallback(async (studentsData, columnsData) => {
    if (isSaving) return
    setIsSaving(true)
    try {
      const response = await fetch(`${API_BASE}/api/scorecard`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ students: studentsData, columns: columnsData })
      })
      const result = await response.json()
      if (result.version) {
        setServerVersion(result.version)
      }
      setLastSaved(new Date().toLocaleTimeString())
      console.log('[Scorecard] Saved to server, version:', result.version)
    } catch (e) {
      console.error('[Scorecard] Failed to save to server:', e)
    } finally {
      setIsSaving(false)
    }
  }, [isSaving])
  
  // Manual save function (always saves, bypasses the hasUserMadeChanges check)
  const handleManualSave = useCallback(() => {
    if (saveTimeoutRef.current) {
      clearTimeout(saveTimeoutRef.current)
    }
    hasUserMadeChanges.current = true  // Force enable saving
    saveToServer(students, columns)
  }, [students, columns, saveToServer])
  
  // Auto-save when data changes (both localStorage and server)
  useEffect(() => {
    // Skip saving during initial load
    if (isInitialLoad.current) {
      return
    }
    
    const data = { students, columns }
    localStorage.setItem('ardn_scorecard', JSON.stringify(data))
    
    // Only save to server if user has made changes (prevents overwriting with empty data)
    if (!hasUserMadeChanges.current) {
      return
    }
    
    // Debounced save to server (wait 500ms after last change)
    if (saveTimeoutRef.current) {
      clearTimeout(saveTimeoutRef.current)
    }
    saveTimeoutRef.current = setTimeout(() => {
      saveToServer(students, columns)
    }, 500)
    
    return () => {
      if (saveTimeoutRef.current) {
        clearTimeout(saveTimeoutRef.current)
      }
    }
  }, [students, columns, saveToServer])

  // Update student name
  const updateStudentName = useCallback((studentId, field, value) => {
    hasUserMadeChanges.current = true  // Mark that user made a change
    isUserTyping.current = true  // Block incoming updates while typing
    
    // Reset typing flag after 2 seconds of no typing
    if (typingTimeoutRef.current) {
      clearTimeout(typingTimeoutRef.current)
    }
    typingTimeoutRef.current = setTimeout(() => {
      isUserTyping.current = false
    }, 2000)
    
    setStudents(prev => prev.map(s => 
      s.id === studentId ? { ...s, [field]: value } : s
    ))
  }, [])

  // Toggle achievement and adjust threat level
  const toggleAchievement = useCallback(async (studentId, columnId) => {
    hasUserMadeChanges.current = true  // Mark that user made a change
    isUserTyping.current = true  // Block incoming updates briefly
    
    // Reset typing flag after 1 second
    if (typingTimeoutRef.current) {
      clearTimeout(typingTimeoutRef.current)
    }
    typingTimeoutRef.current = setTimeout(() => {
      isUserTyping.current = false
    }, 1000)
    
    // Find the column to get its point value
    const column = columns.find(c => c.id === columnId)
    const pointValue = column ? column.points : 0
    
    setStudents(prev => {
      const student = prev.find(s => s.id === studentId)
      if (!student) return prev
      
      const wasChecked = student.achievements[columnId]
      const nowChecked = !wasChecked
      
      // If achievement is being checked ON and has positive points, reduce threat
      if (pointValue > 0 && nowChecked) {
        // Fetch current game state to find highest sector
        fetch(`${API_BASE}/api/state`)
          .then(res => res.json())
          .then(state => {
            // Find the sector with highest compromise level
            let highestSector = null
            let highestLevel = 0
            for (const [sectorId, sectorData] of Object.entries(state.domain_states || {})) {
              if (sectorData.compromise_level > highestLevel) {
                highestLevel = sectorData.compromise_level
                highestSector = sectorId
              }
            }
            
            // Reduce threat on the highest sector
            if (highestSector) {
              fetch(`${API_BASE}/api/sector/${highestSector}/adjust`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ amount: -pointValue })
              }).catch(() => {})
            }
            
            // Log to activity log
            const studentName = `${student.firstName} ${student.lastName}`.trim() || `Student ${studentId.replace('student_', '')}`
            fetch(`${API_BASE}/api/activity-log/scorecard`, {
              method: 'POST',
              headers: { 'Content-Type': 'application/json' },
              body: JSON.stringify({
                student_name: studentName,
                achievement: column.name,
                points: pointValue,
                sector: highestSector
              })
            }).catch(() => {})
          })
          .catch(() => {
            // Fallback: just adjust global threat
            fetch(`${API_BASE}/api/threat/adjust`, {
              method: 'POST',
              headers: { 'Content-Type': 'application/json' },
              body: JSON.stringify({ amount: -(pointValue / 10) })
            }).catch(() => {})
          })
      } else if (pointValue > 0 && !nowChecked) {
        // If unchecking, add threat back
        fetch(`${API_BASE}/api/threat/adjust`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ amount: pointValue / 10 })
        }).catch(() => {})
      }
      
      return prev.map(s => {
        if (s.id !== studentId) return s
        const newAchievements = { ...s.achievements }
        newAchievements[columnId] = nowChecked
        return { ...s, achievements: newAchievements }
      })
    })
  }, [columns])

  // Calculate student total
  const calculateTotal = useCallback((student) => {
    return columns.reduce((total, col) => {
      if (student.achievements[col.id]) {
        return total + col.points
      }
      return total
    }, 0)
  }, [columns])

  // Sync top students to backend for chat personalization
  const syncTopStudents = useCallback(async () => {
    // Get active students with names and their scores
    const studentsWithScores = students
      .filter(s => s.firstName || s.lastName)
      .map(s => ({
        name: `${s.firstName} ${s.lastName}`.trim(),
        score: columns.reduce((total, col) => {
          if (s.achievements[col.id]) {
            return total + col.points
          }
          return total
        }, 0)
      }))
      .filter(s => s.name)  // Must have a name
      .sort((a, b) => b.score - a.score)  // Sort by score descending
      .slice(0, 10)  // Top 10
    
    if (studentsWithScores.length === 0) return
    
    try {
      await fetch(`${API_BASE}/api/students/top`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ students: studentsWithScores })
      })
    } catch (e) {
      // Silently fail - backend might not be running
    }
  }, [students, columns])

  // Sync top students periodically and on changes
  useEffect(() => {
    // Sync immediately
    syncTopStudents()
    
    // Sync every 30 seconds
    const interval = setInterval(syncTopStudents, 30000)
    
    return () => clearInterval(interval)
  }, [syncTopStudents])

  // Add custom column
  const addColumn = () => {
    if (!newColumn.name.trim()) return
    hasUserMadeChanges.current = true  // Mark that user made a change
    
    const id = `custom_${Date.now()}`
    setColumns(prev => [...prev, {
      id,
      name: newColumn.name,
      points: parseInt(newColumn.points) || 0,
      category: 'custom'
    }])
    setNewColumn({ name: '', points: 0 })
    setShowAddColumn(false)
  }

  // Remove custom column
  const removeColumn = (columnId) => {
    if (!columnId.startsWith('custom_')) return
    hasUserMadeChanges.current = true  // Mark that user made a change
    setColumns(prev => prev.filter(c => c.id !== columnId))
  }

  // Get filtered students (only show rows with names)
  const activeStudents = students.filter(s => s.firstName || s.lastName)
  const displayStudents = filter === 'active' ? activeStudents : students.slice(0, filter === 'all' ? 42 : 20)
  
  // Get filtered columns based on category
  const displayColumns = categoryFilter === 'all' 
    ? columns 
    : columns.filter(c => c.category === categoryFilter)
  
  // Calculate team scores (teams of 6)
  const teamScores = []
  for (let i = 0; i < 7; i++) {
    const teamStart = i * 6
    const teamEnd = teamStart + 6
    const teamStudents = students.slice(teamStart, teamEnd)
    const teamTotal = teamStudents.reduce((sum, s) => sum + calculateTotal(s), 0)
    const teamActive = teamStudents.filter(s => s.firstName || s.lastName).length
    teamScores.push({ team: i + 1, total: teamTotal, active: teamActive })
  }

  // Calculate class totals
  const classTotalPoints = activeStudents.reduce((sum, s) => sum + calculateTotal(s), 0)
  const maxPossiblePoints = columns.filter(c => c.points > 0).reduce((sum, c) => sum + c.points, 0) * activeStudents.length

  // Print function
  const handlePrint = () => {
    window.print()
  }

  // Reset all data
  const handleReset = () => {
    if (window.confirm('Reset all student data? This cannot be undone.')) {
      setStudents(createEmptyRoster())
      localStorage.removeItem('ardn_scorecard')
    }
  }

  // Export to CSV
  const exportCSV = () => {
    const headers = ['#', 'First Name', 'Last Name', ...columns.map(c => `${c.name} (${c.points > 0 ? '+' : ''}${c.points})`), 'TOTAL']
    const rows = activeStudents.map((s, i) => [
      i + 1,
      s.firstName,
      s.lastName,
      ...columns.map(c => s.achievements[c.id] ? '✓' : ''),
      calculateTotal(s)
    ])
    
    const csv = [headers, ...rows].map(row => row.join(',')).join('\n')
    const blob = new Blob([csv], { type: 'text/csv' })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `ardn_scorecard_${new Date().toISOString().split('T')[0]}.csv`
    a.click()
  }

  return (
    <div className="scorecard-page">
      {/* Header */}
      <header className="scorecard-header">
        <div className="header-left">
          <h1>📋 STUDENT SCORECARD</h1>
          <p>A.R.D.N. Challenge Tracker</p>
        </div>
        
        <div className="header-stats">
          <div className="stat">
            <span className="stat-value">{activeStudents.length}</span>
            <span className="stat-label">Students</span>
          </div>
          <div className="stat">
            <span className="stat-value">{classTotalPoints}</span>
            <span className="stat-label">Total Points</span>
          </div>
          {gameState && (
            <div className="stat threat">
              <span className="stat-value">{Math.round(gameState.global_threat_level)}%</span>
              <span className="stat-label">Threat Level</span>
            </div>
          )}
        </div>

        <div className="header-actions">
          <button onClick={() => setShowAddColumn(true)} className="btn-add">
            + Add Column
          </button>
          <button onClick={exportCSV} className="btn-export">
            📥 Export CSV
          </button>
          <button onClick={handlePrint} className="btn-print">
            🖨 Print
          </button>
          <button onClick={handleReset} className="btn-reset">
            🔄 Reset
          </button>
          <a href="/" className="btn-back">← Back to Game</a>
        </div>
      </header>

      {/* Filter */}
      <div className="filter-bar">
        <label>Show:</label>
        <select value={filter} onChange={(e) => setFilter(e.target.value)}>
          <option value="all">All 42 Rows</option>
          <option value="active">Active Students Only</option>
        </select>
        
        <div className="category-filters">
          <button 
            className={`category-btn all ${categoryFilter === 'all' ? 'active' : ''}`}
            onClick={() => setCategoryFilter('all')}
          >
            📋 All
          </button>
          {Object.entries(CATEGORIES).map(([key, cat]) => (
            <button
              key={key}
              className={`category-btn ${key} ${categoryFilter === key ? 'active' : ''}`}
              onClick={() => setCategoryFilter(categoryFilter === key ? 'all' : key)}
              style={{ '--cat-color': cat.color }}
            >
              {cat.icon} {cat.name}
            </button>
          ))}
        </div>
      </div>

      {/* Team Scores */}
      <div className="team-scores">
        <span className="team-scores-label">Team Scores:</span>
        {teamScores.map(t => (
          <div key={t.team} className={`team-score ${t.active > 0 ? 'active' : ''}`}>
            <span className="team-num">T{t.team}</span>
            <span className="team-pts">{t.total}</span>
          </div>
        ))}
      </div>

      {/* Add Column Modal */}
      {showAddColumn && (
        <div className="modal-overlay" onClick={() => setShowAddColumn(false)}>
          <div className="modal" onClick={e => e.stopPropagation()}>
            <h3>Add Custom Column</h3>
            <div className="modal-field">
              <label>Column Name:</label>
              <input
                type="text"
                value={newColumn.name}
                onChange={(e) => setNewColumn(prev => ({ ...prev, name: e.target.value }))}
                placeholder="e.g., Lock Picking, Bonus Task..."
              />
            </div>
            <div className="modal-field">
              <label>Points (negative for penalties):</label>
              <input
                type="number"
                value={newColumn.points}
                onChange={(e) => setNewColumn(prev => ({ ...prev, points: e.target.value }))}
                placeholder="e.g., 5 or -3"
              />
            </div>
            <div className="modal-hint">
              Use positive numbers for rewards, negative for penalties
            </div>
            <div className="modal-actions">
              <button onClick={() => setShowAddColumn(false)} className="btn-cancel">Cancel</button>
              <button onClick={addColumn} className="btn-confirm">Add Column</button>
            </div>
          </div>
        </div>
      )}

      {/* Top Scrollbar */}
      <div 
        className="scorecard-scroll-bar top" 
        ref={topScrollRef}
      >
        <div 
          className="scorecard-scroll-inner" 
          style={{ width: tableWidth > 0 ? tableWidth : '100%' }}
        />
      </div>

      {/* Scorecard Table */}
      <div className="scorecard-container" ref={tableContainerRef}>
        <table className="scorecard-table" ref={tableRef}>
          <thead>
            <tr className="header-row">
              <th className="col-num">#</th>
              <th className="col-team">Team</th>
              <th className="col-name">First Name</th>
              <th className="col-name">Last Name</th>
              {displayColumns.map(col => (
                <th 
                  key={col.id} 
                  className={`col-achievement ${col.category} ${col.points < 0 ? 'penalty' : ''}`}
                >
                  <div className="col-header">
                    <span className="col-title">{col.name}</span>
                    <span className={`col-points ${col.points < 0 ? 'negative' : 'positive'}`}>
                      {col.points > 0 ? '+' : ''}{col.points}
                    </span>
                    {col.id.startsWith('custom_') && (
                      <button 
                        className="col-remove" 
                        onClick={() => removeColumn(col.id)}
                        title="Remove column"
                      >
                        ×
                      </button>
                    )}
                  </div>
                </th>
              ))}
              <th className="col-total">TOTAL</th>
            </tr>
          </thead>
          <tbody>
            {displayStudents.map((student, index) => {
              const total = calculateTotal(student)
              const hasName = student.firstName || student.lastName
              const teamNum = Math.floor(index / 6) + 1
              const isTeamStart = index % 6 === 0
              const isTeamEnd = (index + 1) % 6 === 0
              return (
                <tr 
                  key={student.id} 
                  className={`student-row ${hasName ? 'active' : 'empty'} ${total < 0 ? 'negative-total' : ''} ${isTeamStart ? 'team-start' : ''} ${isTeamEnd ? 'team-end' : ''} team-${teamNum}`}
                >
                  <td className="col-num">{index + 1}</td>
                  <td className="col-team">T{teamNum}</td>
                  <td className="col-name">
                    <input
                      type="text"
                      value={student.firstName}
                      onChange={(e) => updateStudentName(student.id, 'firstName', e.target.value)}
                      placeholder="First"
                    />
                  </td>
                  <td className="col-name">
                    <input
                      type="text"
                      value={student.lastName}
                      onChange={(e) => updateStudentName(student.id, 'lastName', e.target.value)}
                      placeholder="Last"
                    />
                  </td>
                  {displayColumns.map(col => (
                    <td 
                      key={col.id} 
                      className={`col-achievement ${col.category} ${student.achievements[col.id] ? 'checked' : ''}`}
                    >
                      <label className="checkbox-wrapper">
                        <input
                          type="checkbox"
                          checked={student.achievements[col.id] || false}
                          onChange={() => toggleAchievement(student.id, col.id)}
                        />
                        <span className="checkmark"></span>
                      </label>
                    </td>
                  ))}
                  <td className={`col-total ${total < 0 ? 'negative' : total > 0 ? 'positive' : ''}`}>
                    {total}
                  </td>
                </tr>
              )
            })}
          </tbody>
        </table>
      </div>

      {/* Bottom Scrollbar */}
      <div 
        className="scorecard-scroll-bar bottom" 
        ref={bottomScrollRef}
      >
        <div 
          className="scorecard-scroll-inner" 
          style={{ width: tableWidth > 0 ? tableWidth : '100%' }}
        />
      </div>

      {/* Footer Summary */}
      <footer className="scorecard-footer">
        <div className="summary">
          <span>Active Students: <strong>{activeStudents.length}</strong></span>
          <span>Class Total: <strong>{classTotalPoints} pts</strong></span>
          <span>Avg per Student: <strong>{activeStudents.length ? Math.round(classTotalPoints / activeStudents.length) : 0} pts</strong></span>
        </div>
        <div className="auto-save-notice">
          {isSaving ? (
            <span className="saving">⏳ Saving...</span>
          ) : lastSaved ? (
            <span className="saved">✓ Synced at {lastSaved}</span>
          ) : (
            <span>✓ Auto-sync enabled</span>
          )}
          <button onClick={handleManualSave} className="btn-sync" title="Force sync now">
            🔄 Sync
          </button>
        </div>
      </footer>
    </div>
  )
}

export default StudentScorecard

