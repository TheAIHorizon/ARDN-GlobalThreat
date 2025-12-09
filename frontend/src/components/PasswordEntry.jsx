import { useState, useRef, useEffect } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import './PasswordEntry.css'

function PasswordEntry({ onSubmit, result }) {
  const [code, setCode] = useState('')
  const [selectedTeam, setSelectedTeam] = useState(null)
  const [isExpanded, setIsExpanded] = useState(false)
  const [showSuccess, setShowSuccess] = useState(false)
  const [resultMessage, setResultMessage] = useState(null)
  const inputRef = useRef(null)
  
  useEffect(() => {
    if (result?.success) {
      setShowSuccess(true)
      setCode('')
      setResultMessage({ type: 'success', text: result.message })
      setTimeout(() => {
        setShowSuccess(false)
        setResultMessage(null)
      }, 3000)
    } else if (result && !result.success) {
      setResultMessage({ type: 'error', text: result.message })
      setTimeout(() => setResultMessage(null), 4000)
    }
  }, [result])
  
  useEffect(() => {
    if (isExpanded && inputRef.current) {
      inputRef.current.focus()
    }
  }, [isExpanded])
  
  const handleSubmit = (e) => {
    e.preventDefault()
    if (!code.trim()) return
    if (!selectedTeam) {
      setResultMessage({ type: 'warning', text: 'SELECT YOUR TEAM FIRST' })
      setTimeout(() => setResultMessage(null), 2000)
      return
    }
    onSubmit(code.trim(), selectedTeam)
    setCode('')
  }
  
  const handleKeyDown = (e) => {
    if (e.key === 'Escape') {
      setIsExpanded(false)
    }
  }
  
  const handleClose = () => {
    setIsExpanded(false)
    setSelectedTeam(null)
    setCode('')
    setResultMessage(null)
  }
  
  return (
    <div className="password-entry">
      <AnimatePresence mode="wait">
        {!isExpanded ? (
          <motion.button
            key="collapsed"
            className="expand-button"
            onClick={() => setIsExpanded(true)}
            initial={{ opacity: 0, scale: 0.9 }}
            animate={{ opacity: 1, scale: 1 }}
            exit={{ opacity: 0, scale: 0.9 }}
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
          >
            <span className="button-icon">🔐</span>
            <span className="button-text">ENTER SECURITY CODE</span>
            <motion.span 
              className="button-pulse"
              animate={{ 
                opacity: [0.5, 1, 0.5],
                scale: [1, 1.1, 1]
              }}
              transition={{ duration: 2, repeat: Infinity }}
            />
          </motion.button>
        ) : (
          <motion.form
            key="expanded"
            className={`password-form ${showSuccess ? 'success' : ''}`}
            onSubmit={handleSubmit}
            initial={{ opacity: 0, width: 200 }}
            animate={{ opacity: 1, width: 500 }}
            exit={{ opacity: 0, width: 200 }}
          >
            <div className="form-header">
              <span className="form-icon">◈</span>
              <span>COUNTERMEASURE PROTOCOL</span>
              <span className="form-icon">◈</span>
            </div>
            
            {/* Team Selection */}
            <div className="team-selection">
              <span className="team-label">SELECT TEAM:</span>
              <div className="team-buttons">
                {[1, 2, 3, 4, 5, 6, 7].map(num => (
                  <button
                    key={num}
                    type="button"
                    className={`team-btn ${selectedTeam === num ? 'selected' : ''}`}
                    onClick={() => setSelectedTeam(num)}
                  >
                    {num}
                  </button>
                ))}
              </div>
            </div>
            
            <div className="input-row">
              <div className="code-input-wrapper">
                <input
                  ref={inputRef}
                  type="text"
                  value={code}
                  onChange={(e) => setCode(e.target.value.toUpperCase())}
                  onKeyDown={handleKeyDown}
                  placeholder="ENTER CODE..."
                  maxLength={30}
                  autoComplete="off"
                  spellCheck="false"
                />
                <div className="input-decoration">
                  {[...Array(5)].map((_, i) => (
                    <motion.span
                      key={i}
                      animate={{ opacity: [0.2, 0.8, 0.2] }}
                      transition={{ 
                        duration: 1, 
                        repeat: Infinity, 
                        delay: i * 0.2 
                      }}
                    />
                  ))}
                </div>
              </div>
              
              <button 
                type="submit" 
                className="submit-btn" 
                disabled={!code.trim() || !selectedTeam}
              >
                <span>DEPLOY</span>
              </button>
              
              <button 
                type="button" 
                className="close-btn"
                onClick={handleClose}
              >
                ✕
              </button>
            </div>
            
            {/* Result Message */}
            <AnimatePresence>
              {resultMessage && (
                <motion.div 
                  className={`result-message ${resultMessage.type}`}
                  initial={{ opacity: 0, y: -10 }}
                  animate={{ opacity: 1, y: 0 }}
                  exit={{ opacity: 0, y: -10 }}
                >
                  {resultMessage.text}
                </motion.div>
              )}
            </AnimatePresence>
            
            <div className="form-footer">
              <span>
                {selectedTeam 
                  ? `Team ${selectedTeam} - Enter code and deploy` 
                  : 'Select your team, then enter the security code'}
              </span>
            </div>
          </motion.form>
        )}
      </AnimatePresence>
    </div>
  )
}

export default PasswordEntry













