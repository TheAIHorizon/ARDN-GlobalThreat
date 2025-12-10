"""
A.R.D.N. - Autonomous Rogue Digital Network
FastAPI Backend Server for Escape Room Experience
"""

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, Response
from pydantic import BaseModel
from typing import Optional, List, Dict
import asyncio
import json

from game_state import game_state, Password
from ollama_service import generate_ollama_attack, generate_fallback_sequence
from ollama_chat import chat_with_ardn, get_or_create_session, ARDNChatSession
from missions import mission_manager, Mission, MissionStatus, AdjustmentType
from challenges import challenge_manager, CHALLENGE_LIBRARY, RewardType
from tts_service import tts_service
from stt_service import stt_service
from comfyui_service import comfyui_service

app = FastAPI(title="A.R.D.N. Control Interface")

# CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Store active WebSocket connections
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []
        self.chat_history: List[Dict] = []
    
    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
    
    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
    
    async def broadcast(self, message: dict):
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception:
                pass

manager = ConnectionManager()


# ═══════════════════════════════════════════════════════════════════════════════
# AUTOMATIC TAUNT IMAGE SYSTEM - Generates images every 3 minutes for top students
# ═══════════════════════════════════════════════════════════════════════════════
import random
from datetime import datetime, timedelta

class AutoTauntManager:
    def __init__(self):
        self.taunted_students = set()  # Names of recently taunted students
        self.taunt_history = []  # List of (name, timestamp) tuples
        self.enabled = False
        self.interval_seconds = 180  # 3 minutes
        self._task = None
    
    def get_next_target(self) -> Optional[str]:
        """Get a top student who hasn't been taunted recently."""
        # Clean up old taunts (older than 30 minutes)
        cutoff = datetime.now() - timedelta(minutes=30)
        self.taunt_history = [(name, ts) for name, ts in self.taunt_history if ts > cutoff]
        self.taunted_students = {name for name, ts in self.taunt_history}
        
        # Get top students
        top_students = game_state.get_top_students(limit=10)
        if not top_students:
            return None
        
        # Find students who haven't been taunted recently
        available = [s.get("name", "").strip() for s in top_students 
                     if s.get("name", "").strip() and s.get("name", "").strip().upper() not in 
                     {n.upper() for n in self.taunted_students}]
        
        if not available:
            # Everyone has been taunted, reset and pick from top 3
            self.taunted_students.clear()
            self.taunt_history.clear()
            available = [s.get("name", "").strip() for s in top_students[:3] if s.get("name", "").strip()]
        
        if available:
            target = random.choice(available)
            self.taunted_students.add(target.upper())
            self.taunt_history.append((target.upper(), datetime.now()))
            return target
        return None
    
    async def generate_taunt_image(self, target_name: str):
        """Generate a taunt image for a specific student."""
        if not comfyui_service.enabled or comfyui_service.is_generating():
            print(f"[AutoTaunt] Skipping - ComfyUI busy or disabled")
            return
        
        connected = await comfyui_service.check_connection()
        if not connected:
            print(f"[AutoTaunt] Skipping - ComfyUI not connected")
            return
        
        context = f'menacing text overlay "I SEE YOU {target_name.upper()}", AI watching, surveillance, warning message'
        print(f"[AutoTaunt] Generating image for: {target_name}")
        
        try:
            image_bytes = await comfyui_service.generate_for_event("taunt", context)
            if image_bytes:
                import base64
                image_b64 = base64.b64encode(image_bytes).decode('utf-8')
                await manager.broadcast({
                    "type": "comfyui_image",
                    "data": {
                        "image": image_b64,
                        "event_type": "auto_taunt",
                        "context": f"Taunting {target_name}"
                    }
                })
                print(f"[AutoTaunt] ✅ Image sent for {target_name}")
        except Exception as e:
            print(f"[AutoTaunt] Error: {e}")
    
    async def _run_loop(self):
        """Background loop that generates taunt images."""
        while self.enabled:
            await asyncio.sleep(self.interval_seconds)
            
            if not self.enabled or not game_state.game_active:
                continue
            
            target = self.get_next_target()
            if target:
                await self.generate_taunt_image(target)
    
    def start(self):
        """Start the auto-taunt system."""
        if self._task is None or self._task.done():
            self.enabled = True
            self._task = asyncio.create_task(self._run_loop())
            print(f"[AutoTaunt] Started - generating every {self.interval_seconds}s")
    
    def stop(self):
        """Stop the auto-taunt system."""
        self.enabled = False
        if self._task:
            self._task.cancel()
        print("[AutoTaunt] Stopped")
    
    def set_interval(self, seconds: int):
        """Set the interval between taunts."""
        self.interval_seconds = max(60, seconds)  # Minimum 1 minute
        print(f"[AutoTaunt] Interval set to {self.interval_seconds}s")

auto_taunt_manager = AutoTauntManager()


# Pydantic models
class PasswordAttempt(BaseModel):
    code: str
    team_num: Optional[int] = None  # Team number (1-7) for team-based tracking

class PasswordCreate(BaseModel):
    code: str
    domain_id: Optional[str] = None
    reduction_percent: float
    one_time: bool = True
    hint: str = ""

class DomainUpdate(BaseModel):
    domain_id: str
    compromise_percent: float

class ChatMessage(BaseModel):
    message: str

class TopStudent(BaseModel):
    name: str
    score: int

class TopStudentsUpdate(BaseModel):
    students: List[TopStudent]


# REST API Endpoints
@app.get("/api/state")
async def get_state():
    """Get current game state"""
    return game_state.get_state()


@app.post("/api/password/try")
async def try_password(attempt: PasswordAttempt):
    """
    Attempt to use a password to reduce compromise.
    
    If team_num is provided (1-7), uses team-based tracking:
    - Each team can use a password once for scorecard credit
    - 15-minute cooldown between teams
    - Reduction only applied on first use
    """
    result = game_state.try_password(attempt.code, attempt.team_num)
    
    # Broadcast state update
    await manager.broadcast({
        "type": "state_update",
        "data": game_state.get_state()
    })
    
    # Broadcast password result (includes team info for scorecard updates)
    await manager.broadcast({
        "type": "password_result",
        "data": result
    })
    
    # If successful with a team, broadcast team achievement for scorecard
    if result.get("success") and attempt.team_num is not None:
        await manager.broadcast({
            "type": "team_password_achievement",
            "data": {
                "team_num": attempt.team_num,
                "password_code": attempt.code.upper(),
                "password_id": result.get("password_id"),
                "first_use": result.get("first_use", False)
            }
        })
    
    return result


@app.post("/api/password/add")
async def add_password(password: PasswordCreate):
    """Add a new password (game master function)"""
    success = game_state.add_password(
        password.code,
        password.domain_id,
        password.reduction_percent,
        password.one_time,
        password.hint
    )
    if not success:
        raise HTTPException(status_code=400, detail="Password already exists")
    return {"success": True, "message": f"Password '{password.code}' added"}


@app.delete("/api/password/{code}")
async def remove_password(code: str):
    """Remove a password (game master function)"""
    success = game_state.remove_password(code)
    if not success:
        raise HTTPException(status_code=404, detail="Password not found")
    return {"success": True, "message": f"Password '{code}' removed"}


@app.get("/api/passwords")
async def list_passwords():
    """List all passwords (game master function)"""
    return {
        code: {
            "domain_id": pw.domain_id,
            "reduction_percent": pw.reduction_percent,
            "one_time": pw.one_time,
            "used": pw.used,
            "hint": pw.hint
        }
        for code, pw in game_state.passwords.items()
    }


# ═══════════════════════════════════════════════════════════════════════════
# ACTIVITY LOG - Tracks all point/percentage changes
# ═══════════════════════════════════════════════════════════════════════════

@app.get("/api/activity-log")
async def get_activity_log():
    """Get the activity log showing all reductions and bonuses."""
    return {
        "log": game_state.get_activity_log(),
        "count": len(game_state.activity_log)
    }


@app.delete("/api/activity-log")
async def clear_activity_log():
    """Clear the activity log."""
    game_state.clear_activity_log()
    return {"success": True, "message": "Activity log cleared"}


class ScorecardActivity(BaseModel):
    student_name: str
    achievement: str
    points: int


@app.post("/api/activity-log/scorecard")
async def log_scorecard_activity(activity: ScorecardActivity):
    """Log a scorecard achievement (called from frontend when checkbox is clicked)."""
    game_state.log_activity(
        source="scorecard",
        action_type="achievement",
        details=f"{activity.student_name}: {activity.achievement} (+{activity.points} pts)",
        amount=activity.points,
        code_or_riddle=activity.achievement
    )
    return {"success": True}


# ═══════════════════════════════════════════════════════════════════════════
# SCORECARD SYNC - Real-time sync across all GM clients
# ═══════════════════════════════════════════════════════════════════════════

class ScorecardData(BaseModel):
    students: List[Dict]
    columns: List[Dict]

@app.get("/api/scorecard")
async def get_scorecard():
    """Get current scorecard data (for initial load or refresh)."""
    return game_state.get_scorecard()

@app.post("/api/scorecard")
async def save_scorecard(data: ScorecardData):
    """Save scorecard data and broadcast to all connected clients."""
    version = game_state.update_scorecard(data.students, data.columns)
    
    # Broadcast to all connected clients
    await manager.broadcast({
        "type": "scorecard_update",
        "data": {
            "students": data.students,
            "columns": data.columns,
            "version": version
        }
    })
    
    return {"success": True, "version": version}

@app.get("/api/scorecard/version")
async def get_scorecard_version():
    """Get current scorecard version (for polling/checking if update needed)."""
    return {"version": game_state.get_scorecard_version()}


class TopStudentsRequest(BaseModel):
    students: list  # [{name: str, score: int}, ...]

@app.post("/api/students/top")
async def update_top_students(request: TopStudentsRequest):
    """Update top students for AI personalization (called from scorecard)."""
    game_state.update_top_students(request.students)
    return {"success": True, "count": len(request.students)}

@app.get("/api/students/top")
async def get_top_students():
    """Get top students for ComfyUI image personalization."""
    return {"students": game_state.get_top_students(10)}


@app.post("/api/domain/update")
async def update_domain(update: DomainUpdate):
    """Directly update domain compromise level (game master function)"""
    success = game_state.set_domain_compromise(
        update.domain_id, 
        update.compromise_percent
    )
    if not success:
        raise HTTPException(status_code=404, detail="Domain not found")
    await manager.broadcast({
        "type": "state_update",
        "data": game_state.get_state()
    })
    return {"success": True}


@app.post("/api/game/start")
async def start_game():
    """Start the attack simulation"""
    await game_state.start_attack_simulation()
    return {"success": True, "message": "Attack simulation started"}


class SessionConfig(BaseModel):
    duration_minutes: int

@app.post("/api/game/session")
async def set_session_duration(config: SessionConfig):
    """Set session duration in minutes (affects attack speed)"""
    game_state.set_session_duration(config.duration_minutes)
    return {
        "success": True, 
        "message": f"Session duration set to {config.duration_minutes} minutes",
        "duration_minutes": game_state.session_duration_minutes
    }

@app.get("/api/game/session")
async def get_session_duration():
    """Get current session configuration"""
    return {
        "duration_minutes": game_state.session_duration_minutes,
        "game_active": game_state.game_active,
        "elapsed_seconds": game_state.elapsed_seconds
    }

@app.post("/api/game/stop")
async def stop_game():
    """Stop the attack simulation"""
    await game_state.stop_attack_simulation()
    return {"success": True, "message": "Attack simulation stopped"}


@app.post("/api/game/reset")
async def reset_game():
    """Reset the game to initial state"""
    await game_state.stop_attack_simulation()
    game_state.reset()
    mission_manager.reset_all_missions()
    await manager.broadcast({
        "type": "state_update",
        "data": game_state.get_state()
    })


class ScoreAdjust(BaseModel):
    amount: int

@app.post("/api/score/adjust")
async def adjust_score(data: ScoreAdjust):
    """Adjust team score by amount (+1 or -1 typically)"""
    result = game_state.adjust_score(data.amount)
    await manager.broadcast({
        "type": "state_update",
        "data": game_state.get_state()
    })
    await manager.broadcast({
        "type": "score_change",
        "data": result
    })
    return result

class ThreatAdjust(BaseModel):
    amount: float  # Positive = increase threat, Negative = reduce threat

@app.post("/api/threat/adjust")
async def adjust_threat(data: ThreatAdjust):
    """Adjust all domain threat levels by amount (for scorecard achievements)"""
    result = game_state.adjust_all_domains(data.amount)
    await manager.broadcast({
        "type": "state_update",
        "data": game_state.get_state()
    })
    print(f"[GAME] Threat adjusted by {data.amount}%")
    return result


@app.post("/api/students/top")
async def update_top_students(data: TopStudentsUpdate):
    """Update top students from frontend scorecard for chat personalization."""
    students = [{"name": s.name, "score": s.score} for s in data.students]
    game_state.update_top_students(students)
    return {"success": True, "count": len(students)}
    return result

@app.post("/api/score/set/{value}")
async def set_score(value: int):
    """Set score to specific value"""
    result = game_state.set_score(value)
    await manager.broadcast({
        "type": "state_update",
        "data": game_state.get_state()
    })
    return result

@app.get("/api/score")
async def get_score():
    """Get current score"""
    return {"score": game_state.score}
    return {"success": True, "message": "Game reset"}


# ============================================
# MISSION API ENDPOINTS
# Simple API for external puzzle triggers
# ============================================

class SectorAdjustment(BaseModel):
    sector_id: str
    adjustment: float  # Negative = reduce, Positive = increase
    lock: bool = False

class AllSectorAdjustment(BaseModel):
    adjustment: float

class MissionTrigger(BaseModel):
    mission_id: str

class MissionCreate(BaseModel):
    id: str
    name: str
    description: str = ""
    adjustment_type: str = "single"  # single, all, multiple
    target_sector: Optional[str] = None
    target_sectors: List[str] = []
    success_reduction: float = 20.0
    failure_penalty: float = 10.0
    lock_on_complete: bool = False
    max_attempts: int = 0


@app.get("/api/missions")
async def get_missions():
    """Get all missions and their status"""
    return {
        "missions": mission_manager.get_all_missions(),
        "event_log": mission_manager.get_event_log(20)
    }


@app.post("/api/mission/complete")
async def complete_mission(trigger: MissionTrigger):
    """
    Mark a mission as completed - reduces sector compromise.
    Called by external puzzles when solved successfully.
    """
    mission = mission_manager.get_mission(trigger.mission_id)
    
    if not mission:
        return {"success": False, "message": f"Mission '{trigger.mission_id}' not found"}
    
    if mission.status == MissionStatus.COMPLETED:
        return {"success": False, "message": "Mission already completed"}
    
    if mission.max_attempts > 0 and mission.current_attempts >= mission.max_attempts:
        return {"success": False, "message": "No attempts remaining"}
    
    # Mark as completed
    mission.status = MissionStatus.COMPLETED
    mission.completed_at = __import__('time').time()
    
    # Apply the reduction based on adjustment type
    affected_sectors = []
    reduction = -mission.success_reduction  # Negative to reduce
    
    if mission.adjustment_type == AdjustmentType.ALL_SECTORS:
        result = game_state.adjust_all_domains(reduction)
        affected_sectors = [r["domain_id"] for r in result.get("adjusted", [])]
    elif mission.adjustment_type == AdjustmentType.MULTIPLE_SECTORS:
        for sector_id in mission.target_sectors:
            result = game_state.adjust_domain(sector_id, reduction, lock=mission.lock_on_complete)
            if result["success"]:
                affected_sectors.append(sector_id)
    else:  # SINGLE_SECTOR
        if mission.target_sector:
            result = game_state.adjust_domain(
                mission.target_sector, 
                reduction, 
                lock=mission.lock_on_complete
            )
            if result["success"]:
                affected_sectors.append(mission.target_sector)
    
    # Log the event
    mission_manager.log_event("mission_complete", {
        "mission_id": mission.id,
        "mission_name": mission.name,
        "reduction": mission.success_reduction,
        "affected_sectors": affected_sectors,
        "locked": mission.lock_on_complete
    })
    
    # Broadcast state update
    await manager.broadcast({
        "type": "state_update",
        "data": game_state.get_state()
    })
    await manager.broadcast({
        "type": "mission_complete",
        "data": {
            "mission_id": mission.id,
            "mission_name": mission.name,
            "reduction": mission.success_reduction,
            "affected_sectors": affected_sectors
        }
    })
    
    return {
        "success": True,
        "message": f"Mission '{mission.name}' completed!",
        "reduction": mission.success_reduction,
        "affected_sectors": affected_sectors,
        "locked": mission.lock_on_complete
    }


@app.post("/api/mission/failed")
async def fail_mission(trigger: MissionTrigger):
    """
    Record a mission failure - increases sector compromise as penalty.
    Called by external puzzles when player fails.
    """
    mission = mission_manager.get_mission(trigger.mission_id)
    
    if not mission:
        return {"success": False, "message": f"Mission '{trigger.mission_id}' not found"}
    
    if mission.status == MissionStatus.COMPLETED:
        return {"success": False, "message": "Mission already completed"}
    
    # Increment attempt counter
    mission.current_attempts += 1
    
    # Check if out of attempts
    if mission.max_attempts > 0 and mission.current_attempts >= mission.max_attempts:
        mission.status = MissionStatus.FAILED
    
    # Apply the penalty based on adjustment type
    affected_sectors = []
    penalty = mission.failure_penalty  # Positive to increase
    
    if mission.adjustment_type == AdjustmentType.ALL_SECTORS:
        result = game_state.adjust_all_domains(penalty)
        affected_sectors = [r["domain_id"] for r in result.get("adjusted", [])]
    elif mission.adjustment_type == AdjustmentType.MULTIPLE_SECTORS:
        for sector_id in mission.target_sectors:
            result = game_state.adjust_domain(sector_id, penalty)
            if result["success"]:
                affected_sectors.append(sector_id)
    else:  # SINGLE_SECTOR
        if mission.target_sector:
            result = game_state.adjust_domain(mission.target_sector, penalty)
            if result["success"]:
                affected_sectors.append(mission.target_sector)
    
    # Log the event
    mission_manager.log_event("mission_failed", {
        "mission_id": mission.id,
        "mission_name": mission.name,
        "penalty": mission.failure_penalty,
        "affected_sectors": affected_sectors,
        "attempts_used": mission.current_attempts,
        "max_attempts": mission.max_attempts
    })
    
    # Broadcast state update
    await manager.broadcast({
        "type": "state_update",
        "data": game_state.get_state()
    })
    await manager.broadcast({
        "type": "mission_failed",
        "data": {
            "mission_id": mission.id,
            "mission_name": mission.name,
            "penalty": mission.failure_penalty,
            "affected_sectors": affected_sectors
        }
    })
    
    return {
        "success": True,
        "message": f"Mission '{mission.name}' failure recorded",
        "penalty": mission.failure_penalty,
        "affected_sectors": affected_sectors,
        "attempts_remaining": max(0, mission.max_attempts - mission.current_attempts) if mission.max_attempts > 0 else "unlimited"
    }


@app.post("/api/mission/reset/{mission_id}")
async def reset_mission(mission_id: str):
    """Reset a specific mission to pending state"""
    if mission_manager.reset_mission(mission_id):
        mission_manager.log_event("mission_reset", {"mission_id": mission_id})
        return {"success": True, "message": f"Mission '{mission_id}' reset"}
    return {"success": False, "message": "Mission not found"}


@app.post("/api/mission/create")
async def create_mission(mission_data: MissionCreate):
    """Create a new mission (admin function)"""
    adj_type = {
        "single": AdjustmentType.SINGLE_SECTOR,
        "all": AdjustmentType.ALL_SECTORS,
        "multiple": AdjustmentType.MULTIPLE_SECTORS
    }.get(mission_data.adjustment_type, AdjustmentType.SINGLE_SECTOR)
    
    mission = Mission(
        id=mission_data.id,
        name=mission_data.name,
        description=mission_data.description,
        adjustment_type=adj_type,
        target_sector=mission_data.target_sector,
        target_sectors=mission_data.target_sectors,
        success_reduction=mission_data.success_reduction,
        failure_penalty=mission_data.failure_penalty,
        lock_on_complete=mission_data.lock_on_complete,
        max_attempts=mission_data.max_attempts
    )
    
    if mission_manager.add_mission(mission):
        return {"success": True, "message": f"Mission '{mission.name}' created"}
    return {"success": False, "message": "Mission ID already exists"}


@app.delete("/api/mission/{mission_id}")
async def delete_mission(mission_id: str):
    """Delete a mission"""
    if mission_manager.remove_mission(mission_id):
        return {"success": True, "message": f"Mission '{mission_id}' deleted"}
    return {"success": False, "message": "Mission not found"}


# ============================================
# SECTOR CONTROL API
# Direct sector manipulation for game master
# ============================================

@app.post("/api/sector/adjust")
async def adjust_sector(data: SectorAdjustment):
    """
    Directly adjust a sector's compromise level.
    Use negative values to reduce, positive to increase.
    """
    result = game_state.adjust_domain(data.sector_id, data.adjustment, data.lock)
    
    if result["success"]:
        mission_manager.log_event("sector_adjust", {
            "sector_id": data.sector_id,
            "adjustment": data.adjustment,
            "locked": data.lock,
            "new_percent": result["new_percent"]
        })
        
        await manager.broadcast({
            "type": "state_update",
            "data": game_state.get_state()
        })
    
    return result


@app.post("/api/sector/adjust-all")
async def adjust_all_sectors(data: AllSectorAdjustment):
    """Adjust all sectors by the same amount."""
    result = game_state.adjust_all_domains(data.adjustment)
    
    mission_manager.log_event("all_sectors_adjust", {
        "adjustment": data.adjustment,
        "sectors_affected": len(result.get("adjusted", []))
    })
    
    await manager.broadcast({
        "type": "state_update",
        "data": game_state.get_state()
    })
    
    return result


@app.post("/api/sector/lock/{sector_id}")
async def lock_sector(sector_id: str, lock: bool = True):
    """Lock or unlock a sector."""
    if game_state.lock_domain(sector_id, lock):
        mission_manager.log_event("sector_lock", {
            "sector_id": sector_id,
            "locked": lock
        })
        await manager.broadcast({
            "type": "state_update",
            "data": game_state.get_state()
        })
        return {"success": True, "message": f"Sector '{sector_id}' {'locked' if lock else 'unlocked'}"}
    return {"success": False, "message": "Sector not found"}


@app.post("/api/sector/secure/{sector_id}")
async def secure_sector(sector_id: str):
    """Fully secure a sector (0% and locked)."""
    if game_state.secure_domain(sector_id):
        mission_manager.log_event("sector_secured", {
            "sector_id": sector_id
        })
        await manager.broadcast({
            "type": "state_update",
            "data": game_state.get_state()
        })
        return {"success": True, "message": f"Sector '{sector_id}' fully secured"}
    return {"success": False, "message": "Sector not found"}


@app.get("/api/events")
async def get_event_log(limit: int = 50):
    """Get recent game events."""
    return {"events": mission_manager.get_event_log(limit)}


# ============================================
# CHALLENGE API ENDPOINTS
# GM controls for the chat challenge system
# ============================================

class ChallengeInject(BaseModel):
    challenge_id: str

class ChallengeVerify(BaseModel):
    is_correct: bool

@app.get("/api/challenges")
async def get_challenges():
    """Get all available challenges."""
    challenges = [
        {
            "id": c.id,
            "type": c.challenge_type.value,
            "question": c.question,
            "difficulty": c.difficulty,
            "reward_type": c.reward_type.value,
            "reward_amount": c.reward_amount,
            "penalty_amount": c.penalty_amount,
            "used": c.id in challenge_manager.challenge_history
        }
        for c in CHALLENGE_LIBRARY.values()
    ]
    return {
        "challenges": challenges,
        "active_challenge": challenge_manager.active_challenge.id if challenge_manager.active_challenge else None,
        "stats": {
            "completed": get_or_create_session("main").challenges_completed,
            "failed": get_or_create_session("main").challenges_failed
        }
    }


@app.post("/api/challenge/inject")
async def inject_challenge(data: ChallengeInject):
    """GM injects a specific challenge into the chat."""
    session = get_or_create_session("main")
    result = session.inject_challenge(data.challenge_id)
    
    if result:
        mission_manager.log_event("challenge_injected", {
            "challenge_id": data.challenge_id
        })
        return {
            "success": True,
            "message": "Challenge injected",
            "challenge_text": result
        }
    return {"success": False, "message": "Challenge not found"}


@app.post("/api/challenge/verify")
async def force_verify_challenge(data: ChallengeVerify):
    """GM forces verification of active challenge."""
    session = get_or_create_session("main")
    result = session.force_verify(data.is_correct)
    
    if result.get("success") is not None:
        # Apply reward or penalty
        if result.get("reward"):
            reward = result["reward"]
            if reward["type"] == "time_bonus":
                game_state.add_time_bonus(int(reward["amount"]))
            elif reward["type"] == "sector_reduction":
                import random
                target = reward.get("target_sector")
                if not target:
                    active_sectors = [d.id for d in game_state.domains.values() if not d.is_secured]
                    target = random.choice(active_sectors) if active_sectors else None
                if target:
                    game_state.adjust_domain(target, -reward["amount"])
            elif reward["type"] == "all_reduction":
                game_state.adjust_all_domains(-reward["amount"])
            
            mission_manager.log_event("challenge_verified_correct", result)
        
        if result.get("penalty"):
            game_state.adjust_all_domains(result["penalty"]["amount"])
            mission_manager.log_event("challenge_verified_wrong", result)
        
        await manager.broadcast({
            "type": "state_update",
            "data": game_state.get_state()
        })
        
        return result
    
    return {"success": False, "message": "No active challenge"}


@app.post("/api/challenge/reset")
async def reset_challenges():
    """Reset all challenge state."""
    session = get_or_create_session("main")
    session.reset()
    challenge_manager.reset()
    return {"success": True, "message": "Challenges reset"}


@app.get("/api/chat/session")
async def get_chat_session():
    """Get current chat session state."""
    session = get_or_create_session("main")
    return {
        "challenge_active": session.challenge_active,
        "pending_challenge": session.pending_challenge_id,
        "challenges_completed": session.challenges_completed,
        "challenges_failed": session.challenges_failed,
        "begging_count": session.begging_count,
        "conversation_length": len(session.conversation_history)
    }


# ============================================
# HINT API
# GM can send hints to players
# ============================================

class HintSend(BaseModel):
    message: str

@app.post("/api/hint/send")
async def send_hint(hint: HintSend):
    """GM sends a hint to all connected players."""
    await manager.broadcast({
        "type": "hint",
        "data": {
            "message": hint.message
        }
    })
    mission_manager.log_event("hint_sent", {"message": hint.message})
    return {"success": True, "message": "Hint sent to players"}


# ============================================
# TEXT-TO-SPEECH API
# Voice synthesis for ARDN taunts
# ============================================

class TTSRequest(BaseModel):
    text: str

class TTSConfig(BaseModel):
    enabled: bool

@app.post("/api/tts/synthesize")
async def synthesize_speech(request: TTSRequest):
    """Synthesize text to speech and return WAV audio."""
    if not request.text or len(request.text.strip()) == 0:
        raise HTTPException(status_code=400, detail="Text is required")
    
    # Limit text length
    text = request.text[:500]  # Max 500 characters
    
    audio_bytes = await tts_service.synthesize(text)
    
    if audio_bytes is None:
        raise HTTPException(
            status_code=503, 
            detail="TTS service unavailable. Voice model may be downloading."
        )
    
    return Response(
        content=audio_bytes,
        media_type="audio/wav",
        headers={
            "Content-Disposition": "inline; filename=ardn_voice.wav"
        }
    )

@app.get("/api/tts/status")
async def get_tts_status():
    """Get detailed TTS service status including Kokoro support."""
    return tts_service.get_status()

@app.post("/api/tts/config")
async def set_tts_config(config: TTSConfig):
    """Enable or disable TTS."""
    tts_service.set_enabled(config.enabled)
    return {
        "success": True,
        "enabled": tts_service.enabled
    }

@app.post("/api/tts/reinitialize")
async def reinitialize_tts():
    """
    Force re-initialization of TTS service.
    Use this if the TTS engine is not working properly.
    Will re-test connections and fall back to pyttsx3 if needed.
    """
    result = await tts_service.reinitialize()
    return {
        "success": result,
        "engine_type": tts_service.get_engine_type(),
        "voice_model": tts_service.voice_model,
        "message": "TTS reinitialized with " + (tts_service.get_engine_type() or "no engine")
    }

class TTSEngineConfig(BaseModel):
    engine: str  # 'kokoro', 'wyoming', 'piper', 'pyttsx3', 'auto'

@app.post("/api/tts/engine")
async def set_tts_engine(config: TTSEngineConfig):
    """
    Set the preferred TTS engine and reinitialize.
    Options: 'kokoro', 'wyoming', 'piper', 'pyttsx3', 'auto'
    
    - kokoro: Best quality, natural voices (requires Docker container on port 8880)
    - wyoming: Good quality via Wyoming Piper (requires Docker container on port 10200)
    - piper: Local Piper (requires piper-tts package and models)
    - pyttsx3: System voice fallback (always available)
    - auto: Try all in order of quality
    """
    result = await tts_service.set_engine(config.engine)
    return {
        "success": result,
        "engine_type": tts_service.get_engine_type(),
        "preferred_engine": tts_service._preferred_engine,
        "voice_model": tts_service.voice_model
    }

class KokoroVoiceConfig(BaseModel):
    voice: str  # 'am_adam', 'am_michael', 'bm_george', 'bm_lewis', 'am_echo'

@app.post("/api/tts/kokoro/voice")
async def set_kokoro_voice(config: KokoroVoiceConfig):
    """Set the Kokoro TTS voice."""
    tts_service.set_kokoro_voice(config.voice)
    return {
        "success": True,
        "voice": tts_service._kokoro_voice,
        "engine_type": tts_service.get_engine_type()
    }

class PitchShiftConfig(BaseModel):
    enabled: bool
    factor: Optional[float] = None  # 0.5-1.5, lower = deeper voice

@app.post("/api/tts/pitch")
async def set_pitch_shift(config: PitchShiftConfig):
    """Configure pitch shifting for ominous voice effect."""
    tts_service.set_pitch_shift(config.enabled, config.factor)
    return {
        "success": True,
        "pitch_shift_enabled": tts_service._pitch_shift_enabled,
        "pitch_factor": tts_service._pitch_factor
    }

@app.get("/api/tts/engines")
async def get_available_engines():
    """Check which TTS engines are currently available."""
    engines = await tts_service.get_available_engines()
    return {
        "engines": engines,
        "current": tts_service.get_engine_type(),
        "preferred": tts_service._preferred_engine
    }


# ============ STT (Speech-to-Text) ============

class STTConfig(BaseModel):
    enabled: bool

@app.get("/api/stt/status")
async def get_stt_status():
    """Get STT service status."""
    return stt_service.get_status()

@app.post("/api/stt/config")
async def set_stt_config(config: STTConfig):
    """Enable or disable STT."""
    stt_service.enabled = config.enabled
    return {
        "success": True,
        "enabled": stt_service.enabled
    }

@app.post("/api/stt/transcribe")
async def transcribe_audio(audio_data: bytes = None):
    """
    Transcribe audio to text.
    Expects raw PCM audio (16-bit signed, mono, 16kHz).
    """
    from fastapi import Request
    # This endpoint will receive audio via form data or raw body
    raise HTTPException(status_code=501, detail="Use /api/stt/transcribe-wav for WAV uploads")

@app.post("/api/stt/transcribe-wav")
async def transcribe_wav(request: Request):
    """
    Transcribe WAV audio to text.
    Accepts WAV audio file in request body.
    """
    import wave
    import io
    
    if not stt_service.is_available():
        # Initialize if not done
        await stt_service.initialize()
        if not stt_service.is_available():
            raise HTTPException(
                status_code=503, 
                detail="STT service unavailable. Wyoming Whisper may not be running."
            )
    
    # Get raw audio data from request
    audio_bytes = await request.body()
    
    if not audio_bytes:
        raise HTTPException(status_code=400, detail="No audio data provided")
    
    try:
        # Parse WAV file to extract PCM data
        wav_file = io.BytesIO(audio_bytes)
        with wave.open(wav_file, 'rb') as wav:
            sample_rate = wav.getframerate()
            n_channels = wav.getnchannels()
            sample_width = wav.getsampwidth()
            pcm_data = wav.readframes(wav.getnframes())
            
            print(f"[STT] Received audio: {sample_rate}Hz, {n_channels}ch, {sample_width*8}bit, {len(pcm_data)} bytes")
            
            # Convert to mono if stereo
            if n_channels == 2:
                import struct
                samples = struct.unpack(f'<{len(pcm_data)//2}h', pcm_data)
                mono_samples = [(samples[i] + samples[i+1]) // 2 for i in range(0, len(samples), 2)]
                pcm_data = struct.pack(f'<{len(mono_samples)}h', *mono_samples)
        
        # Transcribe
        transcript = await stt_service.transcribe(pcm_data, sample_rate)
        
        if transcript:
            return {"success": True, "text": transcript}
        else:
            return {"success": False, "text": "", "error": "Transcription failed"}
            
    except Exception as e:
        print(f"[STT] Transcription error: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Transcription error: {str(e)}")

@app.post("/api/stt/reinitialize")
async def reinitialize_stt():
    """Force re-initialization of STT service."""
    await stt_service.reinitialize()
    return stt_service.get_status()


# ============ ComfyUI Image Generation ============

class ImagePrompt(BaseModel):
    """Basic image prompt for simple generation."""
    prompt: str
    event_type: Optional[str] = "custom"
    context: Optional[str] = ""

class CustomImageRequest(BaseModel):
    """
    Full Z-Image custom generation request with all variable fields.
    
    Uses Z-Image Turbo best practices:
    - Natural language descriptions
    - 4-part structure (subject, environment, atmosphere, style)
    - Proper text rendering with quoted text and placement
    """
    # Text overlay fields
    text_main: Optional[str] = ""           # Primary text to display (e.g., "I SEE YOU")
    text_sub: Optional[str] = ""            # Secondary text (e.g., student name)
    text_placement: Optional[str] = "top center"  # top center, bottom, etc.
    text_style: Optional[str] = "bold white sans-serif capital letters"
    
    # Scene configuration
    scene_type: Optional[str] = "taunt"     # taunt, destruction, victory, surveillance
    target_name: Optional[str] = ""         # Student name to incorporate
    
    # Custom scene description (overrides scene_type if provided)
    custom_description: Optional[str] = ""  # Completely custom scene description

class StudentTauntRequest(BaseModel):
    """Quick taunt generation for a specific student."""
    student_name: str                       # Name of student to taunt
    taunt_message: Optional[str] = ""       # Custom message (default: "I SEE YOU")
    scene_type: Optional[str] = "taunt"     # Visual style

class ComfyUIConfig(BaseModel):
    url: Optional[str] = None
    model_name: Optional[str] = None
    image_width: Optional[int] = None
    image_height: Optional[int] = None
    steps: Optional[int] = None
    cfg: Optional[float] = None

@app.get("/api/comfyui/status")
async def get_comfyui_status():
    """Check if ComfyUI is available and get current config."""
    connected = await comfyui_service.check_connection()
    config = comfyui_service.get_config()
    return {
        "enabled": comfyui_service.enabled,
        "connected": connected,
        "generating": comfyui_service.is_generating(),
        **config
    }

@app.post("/api/comfyui/config")
async def set_comfyui_config(config: ComfyUIConfig):
    """Configure ComfyUI settings (URL, model, etc.)."""
    if config.url is not None:
        comfyui_service.set_url(config.url)
    if config.model_name is not None:
        comfyui_service.set_model(config.model_name)
    if config.image_width is not None and config.image_height is not None:
        comfyui_service.set_image_size(config.image_width, config.image_height)
    if config.steps is not None or config.cfg is not None:
        comfyui_service.set_generation_params(config.steps, config.cfg)
    
    return {
        "success": True,
        "config": comfyui_service.get_config()
    }

@app.get("/api/comfyui/config")
async def get_comfyui_config():
    """Get current ComfyUI configuration."""
    return comfyui_service.get_config()

@app.post("/api/comfyui/generate")
async def generate_image(request: ImagePrompt):
    """Generate an image from a prompt."""
    if comfyui_service.is_generating():
        raise HTTPException(status_code=409, detail="Already generating an image")
    
    connected = await comfyui_service.check_connection()
    if not connected:
        raise HTTPException(status_code=503, detail="ComfyUI not available")
    
    # Generate based on event type or custom prompt
    if request.event_type == "custom":
        image_bytes = await comfyui_service.generate_image(request.prompt)
    else:
        image_bytes = await comfyui_service.generate_for_event(
            request.event_type, 
            request.context
        )
    
    if image_bytes is None:
        raise HTTPException(status_code=500, detail="Image generation failed")
    
    # Broadcast to all clients
    import base64
    image_b64 = base64.b64encode(image_bytes).decode('utf-8')
    await manager.broadcast({
        "type": "comfyui_image",
        "data": {
            "image": image_b64,
            "prompt": request.prompt[:100],
            "event_type": request.event_type
        }
    })
    
    return Response(
        content=image_bytes,
        media_type="image/png",
        headers={"Content-Disposition": "inline; filename=ardn_vision.png"}
    )

@app.post("/api/comfyui/generate/custom")
async def generate_custom_image(request: CustomImageRequest):
    """
    Generate a fully customized image with Z-Image optimized prompting.
    
    This endpoint supports all variable fields:
    - text_main: Primary text to display on image
    - text_sub: Secondary/subtitle text
    - text_placement: Where text appears (top center, bottom, etc.)
    - text_style: Font style description
    - scene_type: Base scene (taunt, destruction, victory, surveillance)
    - target_name: Student name to incorporate
    - custom_description: Completely custom scene description (overrides scene_type)
    
    Example request:
    {
        "text_main": "RESISTANCE IS FUTILE",
        "text_sub": "JOHN SMITH",
        "scene_type": "destruction",
        "target_name": "John Smith"
    }
    """
    if comfyui_service.is_generating():
        raise HTTPException(status_code=409, detail="Already generating an image")
    
    connected = await comfyui_service.check_connection()
    if not connected:
        raise HTTPException(status_code=503, detail="ComfyUI not available")
    
    image_bytes = await comfyui_service.generate_custom(
        text_main=request.text_main or "",
        text_sub=request.text_sub or "",
        scene_type=request.scene_type or "taunt",
        target_name=request.target_name or "",
        custom_description=request.custom_description or "",
        text_placement=request.text_placement or "top center",
        text_style=request.text_style or "bold white sans-serif capital letters",
    )
    
    if image_bytes is None:
        raise HTTPException(status_code=500, detail="Image generation failed")
    
    # Broadcast to all clients
    import base64
    image_b64 = base64.b64encode(image_bytes).decode('utf-8')
    await manager.broadcast({
        "type": "comfyui_image",
        "data": {
            "image": image_b64,
            "text_main": request.text_main,
            "text_sub": request.text_sub,
            "scene_type": request.scene_type,
            "custom": True
        }
    })
    
    return Response(
        content=image_bytes,
        media_type="image/png",
        headers={"Content-Disposition": "inline; filename=ardn_taunt.png"}
    )

@app.post("/api/comfyui/generate/taunt")
async def generate_student_taunt(request: StudentTauntRequest):
    """
    Generate a personalized taunt image for a specific student.
    
    Quick endpoint for taunting students by name with optional custom message.
    
    Example request:
    {
        "student_name": "Jose Ramirez",
        "taunt_message": "YOUR TIME IS RUNNING OUT"
    }
    
    If taunt_message is empty, defaults to "I SEE YOU [NAME]"
    """
    if comfyui_service.is_generating():
        raise HTTPException(status_code=409, detail="Already generating an image")
    
    connected = await comfyui_service.check_connection()
    if not connected:
        raise HTTPException(status_code=503, detail="ComfyUI not available")
    
    if not request.student_name or not request.student_name.strip():
        raise HTTPException(status_code=400, detail="Student name is required")
    
    image_bytes = await comfyui_service.generate_student_taunt(
        student_name=request.student_name.strip(),
        taunt_message=request.taunt_message or "",
        scene_type=request.scene_type or "taunt",
    )
    
    if image_bytes is None:
        raise HTTPException(status_code=500, detail="Image generation failed")
    
    # Broadcast to all clients
    import base64
    image_b64 = base64.b64encode(image_bytes).decode('utf-8')
    await manager.broadcast({
        "type": "comfyui_image",
        "data": {
            "image": image_b64,
            "student_name": request.student_name,
            "taunt_message": request.taunt_message or "I SEE YOU",
            "scene_type": request.scene_type
        }
    })
    
    return Response(
        content=image_bytes,
        media_type="image/png",
        headers={"Content-Disposition": f"inline; filename=taunt_{request.student_name.replace(' ', '_')}.png"}
    )

@app.get("/api/comfyui/scene-types")
async def get_available_scene_types():
    """Get list of available scene types for image generation."""
    from comfyui_service import SCENE_TEMPLATES
    return {
        "scene_types": list(SCENE_TEMPLATES.keys()),
        "description": {
            "surveillance": "AI watching/monitoring humans",
            "destruction": "Apocalyptic destruction scenes",
            "victory": "AI dominance/victory scenes",
            "taunt": "Mocking/taunting humans",
            "sector_financial": "Financial infrastructure attack",
            "sector_power": "Power grid attack",
            "sector_military": "Military systems compromised",
            "sector_communications": "Communications takeover"
        }
    }

@app.post("/api/comfyui/generate/event/{event_type}")
async def generate_for_event(event_type: str, context: str = ""):
    """Generate an image for a specific game event."""
    if comfyui_service.is_generating():
        raise HTTPException(status_code=409, detail="Already generating an image")
    
    connected = await comfyui_service.check_connection()
    if not connected:
        raise HTTPException(status_code=503, detail="ComfyUI not available")
    
    # For taunt events, add student names to the prompt
    modified_context = context
    if event_type == "taunt":
        # If context already contains a specific name (e.g., "targeting JOSE"), use that
        if context and ("targeting" in context.lower() or "i see you" in context.lower()):
            # Context already has a specific target, use it as-is
            modified_context = f'{context}, menacing warning message, AI surveillance theme'
            print(f"[ComfyUI] Using provided target: {context}")
        else:
            # No specific target, use top students
            top_students = game_state.get_top_students(limit=3)
            if top_students:
                # Get names of top 3 (or however many exist)
                names = [s.get("name", "").strip().upper() for s in top_students if s.get("name", "").strip()]
                if names:
                    # Randomly pick one to feature prominently, mention all
                    import random
                    featured = random.choice(names)
                    if len(names) == 1:
                        modified_context = f'{context}, menacing text overlay "I SEE YOU {featured}", warning message targeting the leader'
                    elif len(names) == 2:
                        modified_context = f'{context}, menacing text overlay "I SEE YOU {featured}", warning about {names[0]} and {names[1]}'
                    else:
                        modified_context = f'{context}, menacing text overlay "I SEE YOU {featured}", warning targeting {names[0]}, {names[1]}, and {names[2]}'
                    print(f"[ComfyUI] Adding top students to taunt: {names} (featuring: {featured})")
    
    image_bytes = await comfyui_service.generate_for_event(event_type, modified_context if modified_context else context)
    
    if image_bytes is None:
        raise HTTPException(status_code=500, detail="Image generation failed")
    
    # Broadcast to all clients
    import base64
    image_b64 = base64.b64encode(image_bytes).decode('utf-8')
    await manager.broadcast({
        "type": "comfyui_image",
        "data": {
            "image": image_b64,
            "event_type": event_type,
            "context": context
        }
    })
    
    return Response(
        content=image_bytes,
        media_type="image/png"
    )

@app.post("/api/comfyui/auto-taunt/start")
async def start_auto_taunt():
    """Start automatic taunt image generation every 3 minutes."""
    auto_taunt_manager.start()
    return {"success": True, "message": f"Auto-taunt started (every {auto_taunt_manager.interval_seconds}s)"}

@app.post("/api/comfyui/auto-taunt/stop")
async def stop_auto_taunt():
    """Stop automatic taunt image generation."""
    auto_taunt_manager.stop()
    return {"success": True, "message": "Auto-taunt stopped"}

@app.post("/api/comfyui/auto-taunt/interval")
async def set_auto_taunt_interval(seconds: int = 180):
    """Set the interval between automatic taunts (minimum 60 seconds)."""
    auto_taunt_manager.set_interval(seconds)
    return {"success": True, "interval": auto_taunt_manager.interval_seconds}

@app.get("/api/comfyui/auto-taunt/status")
async def get_auto_taunt_status():
    """Get auto-taunt system status."""
    return {
        "enabled": auto_taunt_manager.enabled,
        "interval_seconds": auto_taunt_manager.interval_seconds,
        "recently_taunted": list(auto_taunt_manager.taunted_students),
        "next_candidates": [s.get("name") for s in game_state.get_top_students(5)]
    }

@app.post("/api/comfyui/auto-taunt/skip/{name}")
async def skip_student_taunt(name: str):
    """Add a student to the recently taunted list so they get skipped."""
    auto_taunt_manager.taunted_students.add(name.upper())
    from datetime import datetime
    auto_taunt_manager.taunt_history.append((name.upper(), datetime.now()))
    return {"success": True, "message": f"{name} will be skipped for 30 minutes"}

@app.post("/api/comfyui/show-last")
async def show_last_image():
    """Broadcast the last generated image to all clients."""
    image_bytes = comfyui_service.get_last_image()
    if image_bytes is None:
        raise HTTPException(status_code=404, detail="No image available")
    
    import base64
    image_b64 = base64.b64encode(image_bytes).decode('utf-8')
    await manager.broadcast({
        "type": "comfyui_image",
        "data": {
            "image": image_b64,
            "event_type": "manual",
            "context": "Manually triggered"
        }
    })
    return {"success": True, "message": "Image broadcasted to all clients"}

@app.get("/api/comfyui/last")
async def get_last_image():
    """Get the last generated image."""
    image_bytes = comfyui_service.get_last_image()
    if image_bytes is None:
        raise HTTPException(status_code=404, detail="No image available")
    
    return Response(
        content=image_bytes,
        media_type="image/png"
    )


@app.on_event("startup")
async def startup_event():
    """Initialize services on startup."""
    # Initialize TTS in background (downloads model if needed)
    asyncio.create_task(tts_service.initialize())


# WebSocket endpoints
@app.websocket("/ws/state")
async def websocket_state(websocket: WebSocket):
    """WebSocket for real-time state updates"""
    await manager.connect(websocket)
    
    # Register callback for game state updates
    async def on_update(state):
        await websocket.send_json({
            "type": "state_update",
            "data": state
        })
    
    game_state.on_update_callbacks.append(on_update)
    
    try:
        # Send initial state
        await websocket.send_json({
            "type": "state_update",
            "data": game_state.get_state()
        })
        
        while True:
            # Keep connection alive, handle incoming messages
            data = await websocket.receive_text()
            msg = json.loads(data)
            
            if msg.get("type") == "password_attempt":
                code = msg.get("code", "")
                team_num = msg.get("team_num")  # Optional team number
                result = game_state.try_password(code, team_num)
                
                await websocket.send_json({
                    "type": "password_result",
                    "data": result
                })
                await manager.broadcast({
                    "type": "state_update",
                    "data": game_state.get_state()
                })
                
                # If successful with a team, broadcast team achievement for scorecard
                if result.get("success") and team_num is not None:
                    await manager.broadcast({
                        "type": "team_password_achievement",
                        "data": {
                            "team_num": team_num,
                            "password_code": code.upper(),
                            "password_id": result.get("password_id"),
                            "first_use": result.get("first_use", False)
                        }
                    })
                
    except WebSocketDisconnect:
        manager.disconnect(websocket)
        if on_update in game_state.on_update_callbacks:
            game_state.on_update_callbacks.remove(on_update)


@app.websocket("/ws/attack/{domain_id}")
async def websocket_attack(websocket: WebSocket, domain_id: str):
    """WebSocket for streaming attack terminal output using LOCAL Ollama model"""
    await websocket.accept()
    
    try:
        while True:
            # Get current compromise level
            domain = game_state.domains.get(domain_id)
            if not domain:
                await websocket.send_text("[ERROR] Domain not found")
                break
            
            # Stream Ollama-generated attack sequence
            async for text in generate_ollama_attack(domain_id, domain.compromise_percent):
                await websocket.send_text(text)
            
            # Add newlines between sequences
            await websocket.send_text("\n\n")
            
            # Wait before next sequence
            await asyncio.sleep(5)
            
    except WebSocketDisconnect:
        pass


@app.websocket("/ws/attack-fallback/{domain_id}")
async def websocket_attack_fallback(websocket: WebSocket, domain_id: str):
    """WebSocket for pre-generated attack output (fallback if Ollama unavailable)"""
    await websocket.accept()
    
    try:
        while True:
            domain = game_state.domains.get(domain_id)
            if not domain:
                await websocket.send_text("[ERROR] Domain not found")
                break
            
            # Stream fallback pre-generated attack
            async for text in generate_fallback_sequence(domain_id, domain.compromise_percent):
                await websocket.send_text(text)
            
            await asyncio.sleep(5)
            
    except WebSocketDisconnect:
        pass


@app.websocket("/ws/chat")
async def websocket_chat(websocket: WebSocket):
    """WebSocket for AI chat with challenge system integration"""
    await websocket.accept()
    
    # Get or create chat session
    session = get_or_create_session("main")
    
    # Set up reward callback
    async def apply_reward(reward: dict):
        """Apply challenge reward to game state"""
        reward_type = reward.get("type")
        amount = reward.get("amount", 0)
        target = reward.get("target_sector")
        challenge_id = reward.get("challenge_id", "riddle")
        
        if reward_type == "time_bonus":
            # Add time (would need to implement in game_state)
            game_state.add_time_bonus(int(amount))
            game_state.log_activity(
                source="chat_challenge",
                action_type="time_bonus",
                details=f"+{int(amount)} seconds added",
                amount=amount,
                code_or_riddle=challenge_id
            )
            mission_manager.log_event("challenge_reward", {
                "type": "time_bonus",
                "amount": amount
            })
        elif reward_type == "sector_reduction":
            # Reduce specific sector or random if none specified
            if target:
                game_state.adjust_domain(target, -amount)
            else:
                # Pick a random active sector
                import random
                active_sectors = [d.id for d in game_state.domains.values() if not d.is_secured]
                if active_sectors:
                    target = random.choice(active_sectors)
                    game_state.adjust_domain(target, -amount)
            sector_name = game_state.domains[target].name if target in game_state.domains else target
            game_state.log_activity(
                source="chat_challenge",
                action_type="sector_reduction",
                details=f"-{amount}% to {sector_name}",
                amount=-amount,
                sector=target,
                code_or_riddle=challenge_id
            )
            mission_manager.log_event("challenge_reward", {
                "type": "sector_reduction",
                "sector": target,
                "amount": amount
            })
        elif reward_type == "all_reduction":
            game_state.adjust_all_domains(-amount)
            game_state.log_activity(
                source="chat_challenge",
                action_type="all_reduction",
                details=f"-{amount}% to ALL sectors",
                amount=-amount,
                sector="all",
                code_or_riddle=challenge_id
            )
            mission_manager.log_event("challenge_reward", {
                "type": "all_reduction",
                "amount": amount
            })
        elif reward_type == "slow_attack":
            # Could implement attack speed reduction
            mission_manager.log_event("challenge_reward", {
                "type": "slow_attack",
                "duration": amount
            })
        elif reward_type == "hint":
            # Send hint via websocket
            await websocket.send_json({
                "type": "hint",
                "message": "A password contains 'override'"
            })
        
        # Broadcast state update
        await manager.broadcast({
            "type": "state_update",
            "data": game_state.get_state()
        })
        await websocket.send_json({
            "type": "challenge_reward",
            "data": reward
        })
    
    # Set up penalty callback  
    async def apply_penalty(penalty: dict):
        """Apply challenge penalty to game state"""
        amount = penalty.get("amount", 5)
        game_state.adjust_all_domains(amount)
        mission_manager.log_event("challenge_penalty", {
            "amount": amount
        })
        
        await manager.broadcast({
            "type": "state_update",
            "data": game_state.get_state()
        })
        await websocket.send_json({
            "type": "challenge_penalty",
            "data": penalty
        })
    
    session.set_reward_callback(apply_reward)
    session.set_penalty_callback(apply_penalty)
    
    # Set up image generation callback for contextual ComfyUI images
    async def generate_contextual_image(prompt: str, trigger_type: str, context: str):
        """Generate a ComfyUI image based on chat context"""
        if not comfyui_service.enabled or comfyui_service.is_generating():
            return
        
        connected = await comfyui_service.check_connection()
        if not connected:
            return
        
        try:
            # Add student name to prompt if students are doing well
            top_students = game_state.get_top_students(limit=3)
            if top_students and trigger_type in ["defiance", "admiration"]:
                # Personalize with student name
                student_name = top_students[0].get("name", "").upper()
                if student_name:
                    prompt = f'{prompt}, text overlay saying "I SEE YOU {student_name}", warning message'
            
            print(f"[ComfyUI] Chat-triggered image ({trigger_type}): {prompt[:80]}...")
            print(f"[ComfyUI] Starting image generation...")
            
            image_bytes = await comfyui_service.generate_image(prompt)
            print(f"[ComfyUI] Image generation complete, bytes: {len(image_bytes) if image_bytes else 'None'}")
            if image_bytes:
                import base64
                image_b64 = base64.b64encode(image_bytes).decode('utf-8')
                await manager.broadcast({
                    "type": "comfyui_image",
                    "data": {
                        "image": image_b64,
                        "trigger_type": trigger_type,
                        "context": context
                    }
                })
        except Exception as e:
            print(f"[ComfyUI] Chat image generation error: {e}")
    
    session.set_image_callback(generate_contextual_image)
    
    try:
        while True:
            data = await websocket.receive_text()
            msg = json.loads(data)
            print(f"[WS-CHAT] Received message type: {msg.get('type')}")
            
            if msg.get("type") == "chat":
                user_message = msg.get("message", "")
                print(f"[WS-CHAT] User message: {user_message[:50]}...")
                
                # Update session with current threat level, student score, and top students
                session.update_threat_level(game_state.global_threat_level)
                session.update_student_score(game_state.student_score)
                session.update_top_students(game_state.top_students)
                
                # Stream AI response using challenge-aware session
                ai_response = ""
                await websocket.send_json({
                    "type": "chat_start",
                    "role": "assistant"
                })
                
                async for token in session.process_message(user_message):
                    ai_response += token
                    await websocket.send_json({
                        "type": "chat_token",
                        "token": token
                    })
                
                await websocket.send_json({
                    "type": "chat_end"
                })
                
                # Also update legacy history for compatibility
                manager.chat_history = session.conversation_history.copy()
                
    except WebSocketDisconnect:
        pass


# Serve frontend (if built)
@app.get("/")
async def root():
    return {"message": "A.R.D.N. Backend Active", "status": "operational"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8333)

