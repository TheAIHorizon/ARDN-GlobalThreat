"""
Game state management for A.R.D.N. escape room experience.
Handles domain compromise levels, passwords, and game progression.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Callable, Any
from datetime import datetime
import asyncio
import random
import time

@dataclass
class ActivityLogEntry:
    """Single entry in the activity log."""
    timestamp: str
    source: str  # "security_code", "chat_challenge", "scorecard", "gm_action"
    action_type: str  # "sector_reduction", "all_reduction", "time_bonus", "score_change"
    details: str
    amount: float
    sector: Optional[str] = None
    code_or_riddle: Optional[str] = None

@dataclass
class Domain:
    id: str
    name: str
    icon: str
    description: str
    compromise_percent: float = 0.0
    status: str = "SCANNING"
    attack_speed: float = 1.0
    is_active: bool = True
    is_locked: bool = False  # When True, sector won't increase
    is_secured: bool = False  # Fully secured (0% and locked)

@dataclass 
class Password:
    code: str
    domain_id: Optional[str]
    reduction_percent: float
    one_time: bool = True
    used: bool = False  # Global "used" flag (for reduction)
    hint: str = ""
    team_usage: Dict[int, float] = field(default_factory=dict)  # team_num -> timestamp when used

class GameState:
    # Cooldown time between teams using the same password (in seconds)
    PASSWORD_TEAM_COOLDOWN_SECONDS = 10 * 60  # 10 minutes
    
    def __init__(self):
        self.domains: Dict[str, Domain] = self._init_domains()
        self.passwords: Dict[str, Password] = {}
        self.global_threat_level: float = 0.0
        self.game_active: bool = False
        
        # Session timing
        self.session_duration_minutes: int = 60  # Default 60 minutes
        self.start_time: Optional[float] = None
        self.elapsed_seconds: int = 0
        
        # Team score tracking
        self.score: int = 0
        self.student_score: int = 0  # Alias for compatibility
        
        # Top students tracking (synced from frontend scorecard)
        self.top_students: List[Dict] = []
        
        # Callbacks
        self.on_update_callbacks: List[Callable] = []
        self._attack_task: Optional[asyncio.Task] = None
        
        # Activity log - tracks all point/percentage changes
        self.activity_log: List[ActivityLogEntry] = []
        
        # Scorecard data (synced across all GMs)
        self.scorecard_students: List[Dict] = []
        self.scorecard_columns: List[Dict] = []
        self.scorecard_version: int = 0  # Increments on each change
        
        # Initialize default passwords
        self._init_default_passwords()
    
    def log_activity(self, source: str, action_type: str, details: str, 
                     amount: float, sector: Optional[str] = None, 
                     code_or_riddle: Optional[str] = None):
        """Log an activity (reduction, bonus, score change)."""
        entry = ActivityLogEntry(
            timestamp=datetime.now().strftime("%H:%M:%S"),
            source=source,
            action_type=action_type,
            details=details,
            amount=amount,
            sector=sector,
            code_or_riddle=code_or_riddle
        )
        self.activity_log.append(entry)
        # Keep last 100 entries
        if len(self.activity_log) > 100:
            self.activity_log = self.activity_log[-100:]
        print(f"[ACTIVITY LOG] {entry.timestamp} | {source} | {action_type} | {details}")
    
    def get_activity_log(self) -> List[dict]:
        """Get the activity log as a list of dicts."""
        return [
            {
                "timestamp": e.timestamp,
                "source": e.source,
                "action_type": e.action_type,
                "details": e.details,
                "amount": e.amount,
                "sector": e.sector,
                "code_or_riddle": e.code_or_riddle
            }
            for e in self.activity_log
        ]
    
    def clear_activity_log(self):
        """Clear the activity log."""
        self.activity_log = []
    
    def _init_domains(self) -> Dict[str, Domain]:
        """Initialize all critical infrastructure domains."""
        domains_data = [
            ("financial", "Financial Systems", "💰", "Banking, stock markets, payment processing"),
            ("telecom", "Telecommunications", "📡", "Cell networks, internet backbone, satellites"),
            ("power", "Power Grid", "⚡", "Electrical infrastructure, nuclear plants"),
            ("water", "Water Systems", "💧", "Treatment plants, distribution networks"),
            ("transport", "Transportation", "🚆", "Air traffic, rail systems, traffic control"),
            ("healthcare", "Healthcare", "🏥", "Hospitals, medical devices, pharma supply"),
            ("government", "Government/Military", "🛡️", "Defense networks, intelligence agencies"),
            ("emergency", "Emergency Services", "🚨", "911 dispatch, first responders"),
            ("satellite", "Satellite/Space", "🛰️", "GPS, weather, communications satellites"),
            ("supply", "Supply Chain", "📦", "Shipping, logistics, port systems"),
            ("media", "Media/Broadcast", "📺", "News networks, social media, broadcasting"),
            ("nuclear", "Nuclear Systems", "☢️", "Reactor controls, enrichment facilities"),
        ]
        
        domains = {}
        for id, name, icon, desc in domains_data:
            domains[id] = Domain(
                id=id,
                name=name, 
                icon=icon,
                description=desc,
                compromise_percent=random.uniform(5, 15),  # Start with some compromise
                attack_speed=random.uniform(0.8, 1.2)  # Slight variation per domain
            )
        return domains
    
    def _init_default_passwords(self):
        """Initialize default passwords - includes Intel Document challenge codes."""
        default_passwords = [
            # ═══════════════════════════════════════════════════════════════
            # INTEL DOCUMENT CODES (12 sectors - from crypto challenges)
            # ═══════════════════════════════════════════════════════════════
            Password("SWORDFISH", "financial", 15.0, True, False, "Intel Doc: MD5 Hash"),
            Password("SIGNAL_CLEAR", "telecom", 15.0, True, False, "Intel Doc: Base64"),
            Password("GRID_ISOLATE", "power", 20.0, True, False, "Intel Doc: Hex Dump"),
            Password("AQUA_SAFE", "water", 20.0, True, False, "Intel Doc: Elements"),
            Password("FLIGHT_HALT", "transport", 15.0, True, False, "Intel Doc: Binary"),
            Password("PATIENT_ZERO", "healthcare", 15.0, True, False, "Intel Doc: HL7"),
            Password("DEFCON_ALPHA", "government", 25.0, True, False, "Intel Doc: XOR"),
            Password("RESCUE_TEAM", "emergency", 20.0, True, False, "Intel Doc: Morse"),
            Password("ORBIT_SYNC", "satellite", 25.0, True, False, "Intel Doc: Octal"),
            Password("CARGO_STOP", "supply", 15.0, True, False, "Intel Doc: ROT13"),
            Password("BROADCAST_OFF", "media", 15.0, True, False, "Intel Doc: URL Encode"),
            Password("REACTOR_COLD", "nuclear", 30.0, True, False, "Intel Doc: Acrostic"),
            
            # ═══════════════════════════════════════════════════════════════
            # IMAGE TAUNT CODES (hidden in ComfyUI-generated images on lab PCs)
            # ═══════════════════════════════════════════════════════════════
            Password("BANKRUPT", "financial", 10.0, True, False, "Image Taunt: Financial"),
            Password("SILENCE", "telecom", 10.0, True, False, "Image Taunt: Telecom"),
            Password("BLACKOUT", "power", 10.0, True, False, "Image Taunt: Power"),
            Password("POISONED", "water", 10.0, True, False, "Image Taunt: Water"),
            Password("DERAILED", "transport", 10.0, True, False, "Image Taunt: Transport"),
            Password("FLATLINE", "healthcare", 10.0, True, False, "Image Taunt: Healthcare"),
            Password("EXPOSED", "government", 10.0, True, False, "Image Taunt: Government"),
            Password("HELPLESS", "emergency", 10.0, True, False, "Image Taunt: Emergency"),
            Password("BLINDED", "satellite", 10.0, True, False, "Image Taunt: Satellite"),
            Password("STARVING", "supply", 10.0, True, False, "Image Taunt: Supply"),
            Password("DECEIVED", "media", 10.0, True, False, "Image Taunt: Media"),
            Password("MELTDOWN", "nuclear", 10.0, True, False, "Image Taunt: Nuclear"),
            
            # ═══════════════════════════════════════════════════════════════
            # SPECIAL CODES (master overrides)
            # ═══════════════════════════════════════════════════════════════
            Password("GLOBAL_RESET", None, 10.0, True, False, "Affects all systems"),
            Password("BACKDOOR_EXIT", None, 5.0, False, False, "Reusable emergency code"),
        ]
        for pw in default_passwords:
            self.passwords[pw.code.upper()] = pw
    
    def set_session_duration(self, minutes: int):
        """Set the session duration in minutes (30, 40, 60, etc.)"""
        self.session_duration_minutes = max(10, min(120, minutes))  # Clamp 10-120 min
    
    def _calculate_attack_increment(self) -> float:
        """
        Calculate attack increment based on session duration.
        We want to go from ~10% average to 100% in the session time.
        With updates every 2 seconds, that's (session_minutes * 30) updates.
        Need to cover ~90% in that time, so increment = 90 / (minutes * 30)
        """
        updates_in_session = self.session_duration_minutes * 30  # Updates every 2 sec
        base_increment = 90.0 / updates_in_session  # ~90% to cover
        return base_increment
    
    def _calculate_eta_seconds(self) -> int:
        """
        Calculate estimated seconds until total collapse (all at 100%).
        Based on current average and attack rate.
        """
        if not self.game_active:
            return self.session_duration_minutes * 60
        
        # Calculate remaining percentage to cover
        avg_compromise = self.global_threat_level
        remaining_percent = 100 - avg_compromise
        
        if remaining_percent <= 0:
            return 0
        
        # Calculate time based on attack rate
        base_increment = self._calculate_attack_increment()
        if base_increment <= 0:
            return 9999
        
        updates_needed = remaining_percent / base_increment
        seconds_remaining = int(updates_needed * 2)  # 2 seconds per update
        
        return max(0, seconds_remaining)
    
    def _calculate_time_remaining(self) -> int:
        """Calculate remaining session time in seconds."""
        if not self.game_active or self.start_time is None:
            return self.session_duration_minutes * 60
        
        elapsed = time.time() - self.start_time
        remaining = (self.session_duration_minutes * 60) - elapsed
        return max(0, int(remaining))
    
    def add_time_bonus(self, seconds: int):
        """Add bonus time to the session (from challenge rewards)."""
        if self.start_time is not None:
            # Effectively subtract from elapsed time by moving start_time forward
            self.start_time += seconds
        # Also could extend session duration
        # self.session_duration_minutes += seconds // 60
    
    def subtract_time(self, seconds: int):
        """Remove time from the session (penalty)."""
        if self.start_time is not None:
            # Move start_time back to reduce remaining time
            self.start_time -= seconds
    
    def add_password(self, code: str, domain_id: Optional[str], reduction: float, 
                     one_time: bool = True, hint: str = "") -> bool:
        """Add a new password to the system."""
        code = code.upper().strip()
        if code in self.passwords:
            return False
        self.passwords[code] = Password(code, domain_id, reduction, one_time, False, hint)
        return True
    
    def remove_password(self, code: str) -> bool:
        """Remove a password from the system."""
        code = code.upper().strip()
        if code in self.passwords:
            del self.passwords[code]
            return True
        return False
    
    def try_password(self, code: str, team_num: Optional[int] = None) -> dict:
        """
        Attempt to use a password to reduce compromise.
        
        If team_num is provided:
        - Each team can use a password once
        - There's a 15-minute cooldown between different teams using the same password
        - Reduction is only applied on the FIRST use (not per team)
        
        If team_num is None: old behavior (GM/admin use)
        """
        code = code.upper().strip()
        # Accept both / and _ as word separators (Morse code uses /)
        code = code.replace('/', '_')
        
        if code not in self.passwords:
            return {
                "success": False,
                "message": "ACCESS DENIED - Invalid security code",
                "reduction": 0,
                "affected_domains": [],
                "team_num": team_num
            }
        
        password = self.passwords[code]
        current_time = time.time()
        
        # Team-based validation
        if team_num is not None:
            # Check if this team already used this password
            if team_num in password.team_usage:
                return {
                    "success": False,
                    "message": f"ACCESS DENIED - Team {team_num} already used this code",
                    "reduction": 0,
                    "affected_domains": [],
                    "team_num": team_num,
                    "already_used_by_team": True
                }
            
            # Check cooldown from other teams
            if password.team_usage:
                last_use_time = max(password.team_usage.values())
                time_since_last = current_time - last_use_time
                if time_since_last < self.PASSWORD_TEAM_COOLDOWN_SECONDS:
                    remaining_seconds = int(self.PASSWORD_TEAM_COOLDOWN_SECONDS - time_since_last)
                    remaining_minutes = remaining_seconds // 60
                    remaining_secs = remaining_seconds % 60
                    return {
                        "success": False,
                        "message": f"ACCESS DENIED - Code on cooldown. Available in {remaining_minutes}m {remaining_secs}s",
                        "reduction": 0,
                        "affected_domains": [],
                        "team_num": team_num,
                        "cooldown_remaining_seconds": remaining_seconds
                    }
            
            # Record this team's usage
            password.team_usage[team_num] = current_time
        else:
            # Old behavior: check global used flag
            if password.used and password.one_time:
                return {
                    "success": False, 
                    "message": "ACCESS DENIED - Security code already utilized",
                    "reduction": 0,
                    "affected_domains": [],
                    "team_num": None
                }
        
        # Apply the reduction only if not already applied globally
        affected = []
        reduction_applied = 0
        
        if not password.used:
            # First time this password is being used - apply reduction
            if password.domain_id:
                if password.domain_id in self.domains:
                    domain = self.domains[password.domain_id]
                    old_percent = domain.compromise_percent
                    domain.compromise_percent = max(0, domain.compromise_percent - password.reduction_percent)
                    affected.append({
                        "id": domain.id,
                        "name": domain.name,
                        "old_percent": old_percent,
                        "new_percent": domain.compromise_percent
                    })
            else:
                for domain in self.domains.values():
                    old_percent = domain.compromise_percent
                    domain.compromise_percent = max(0, domain.compromise_percent - password.reduction_percent)
                    affected.append({
                        "id": domain.id,
                        "name": domain.name,
                        "old_percent": old_percent,
                        "new_percent": domain.compromise_percent
                    })
            
            password.used = True
            reduction_applied = password.reduction_percent
            self._update_global_threat()
            
            # Log the activity
            team_str = f" (Team {team_num})" if team_num else ""
            if password.domain_id:
                sector_name = self.domains[password.domain_id].name if password.domain_id in self.domains else password.domain_id
                self.log_activity(
                    source="security_code",
                    action_type="sector_reduction",
                    details=f"-{password.reduction_percent}% to {sector_name}{team_str}",
                    amount=-password.reduction_percent,
                    sector=password.domain_id,
                    code_or_riddle=code
                )
            else:
                self.log_activity(
                    source="security_code",
                    action_type="all_reduction",
                    details=f"-{password.reduction_percent}% to ALL sectors{team_str}",
                    amount=-password.reduction_percent,
                    sector="all",
                    code_or_riddle=code
                )
        
        # Build response message
        if reduction_applied > 0:
            message = f"COUNTERMEASURE DEPLOYED - {reduction_applied}% reduction applied"
        else:
            message = f"CODE ACCEPTED - Team {team_num} gets credit (reduction already applied)"
        
        return {
            "success": True,
            "message": message,
            "reduction": reduction_applied,
            "affected_domains": affected,
            "team_num": team_num,
            "password_id": self._get_password_scorecard_id(code),
            "first_use": reduction_applied > 0
        }
    
    def _get_password_scorecard_id(self, code: str) -> Optional[str]:
        """Map password codes to scorecard column IDs."""
        # Map the image taunt codes to phase2 scorecard IDs
        phase2_map = {
            "FLATLINE": "phase2_flatline",
            "POISONED": "phase2_poisoned",
            "HELPLESS": "phase2_helpless",
            "BANKRUPT": "phase2_bankrupt",
            "EXPOSED": "phase2_exposed",
            "DECEIVED": "phase2_deceived",
            "MELTDOWN": "phase2_meltdown",
            "BLACKOUT": "phase2_blackout",
            "BLINDED": "phase2_blinded",
            "STARVING": "phase2_starving",
            "SILENCE": "phase2_silence",
            "DERAILED": "phase2_derailed",
        }
        
        # Map intel doc codes to phase3 scorecard IDs
        phase3_map = {
            "SWORDFISH": "intel_1",
            "SIGNAL_CLEAR": "intel_2",
            "GRID_ISOLATE": "intel_3",
            "AQUA_SAFE": "intel_4",
            "FLIGHT_HALT": "intel_5",
            "PATIENT_ZERO": "intel_6",
            "DEFCON_ALPHA": "intel_7",
            "RESCUE_TEAM": "intel_8",
            "ORBIT_SYNC": "intel_9",
            "CARGO_STOP": "intel_10",
            "BROADCAST_OFF": "intel_2",  # Reusing some IDs
            "REACTOR_COLD": "intel_3",
        }
        
        code_upper = code.upper()
        return phase2_map.get(code_upper) or phase3_map.get(code_upper)
    
    def set_domain_compromise(self, domain_id: str, percent: float) -> bool:
        """Directly set a domain's compromise percentage."""
        if domain_id in self.domains:
            self.domains[domain_id].compromise_percent = max(0, min(100, percent))
            # If set to 0 and locked, mark as secured
            if percent <= 0 and self.domains[domain_id].is_locked:
                self.domains[domain_id].is_secured = True
            self._update_global_threat()
            return True
        return False
    
    def adjust_domain(self, domain_id: str, adjustment: float, lock: bool = False) -> dict:
        """
        Adjust a domain's compromise by a percentage amount.
        Negative = reduce compromise, Positive = increase compromise
        """
        if domain_id not in self.domains:
            return {"success": False, "message": "Domain not found"}
        
        domain = self.domains[domain_id]
        old_percent = domain.compromise_percent
        domain.compromise_percent = max(0, min(100, domain.compromise_percent + adjustment))
        
        if lock:
            domain.is_locked = True
            if domain.compromise_percent <= 0:
                domain.is_secured = True
        
        self._update_global_threat()
        
        return {
            "success": True,
            "domain_id": domain_id,
            "old_percent": old_percent,
            "new_percent": domain.compromise_percent,
            "is_locked": domain.is_locked,
            "is_secured": domain.is_secured
        }
    
    def adjust_all_domains(self, adjustment: float) -> dict:
        """Adjust all domains by a percentage amount."""
        results = []
        for domain_id in self.domains:
            result = self.adjust_domain(domain_id, adjustment, lock=False)
            if result["success"]:
                results.append(result)
        
        self._update_global_threat()
        return {"success": True, "adjusted": results}
    
    def lock_domain(self, domain_id: str, lock: bool = True) -> bool:
        """Lock or unlock a domain."""
        if domain_id in self.domains:
            domain = self.domains[domain_id]
            domain.is_locked = lock
            if not lock:
                domain.is_secured = False  # Unlocking removes secured status
            return True
        return False
    
    def secure_domain(self, domain_id: str) -> bool:
        """Fully secure a domain (0% and locked)."""
        if domain_id in self.domains:
            domain = self.domains[domain_id]
            domain.compromise_percent = 0.0
            domain.is_locked = True
            domain.is_secured = True
            self._update_global_threat()
            return True
        return False
    
    def _update_global_threat(self):
        """Recalculate global threat level."""
        if not self.domains:
            self.global_threat_level = 0
            return
        total = sum(d.compromise_percent for d in self.domains.values())
        self.global_threat_level = total / len(self.domains)
    
    def get_state(self) -> dict:
        """Get the full game state as a dictionary."""
        self._update_global_threat()
        
        # Calculate timing
        eta_seconds = self._calculate_eta_seconds()
        time_remaining = self._calculate_time_remaining()
        
        if self.start_time:
            self.elapsed_seconds = int(time.time() - self.start_time)
        
        return {
            "domains": {
                id: {
                    "id": d.id,
                    "name": d.name,
                    "icon": d.icon,
                    "description": d.description,
                    "compromise_percent": round(d.compromise_percent, 1),
                    "status": self._get_domain_status(d),
                    "is_active": d.is_active,
                    "is_locked": d.is_locked,
                    "is_secured": d.is_secured
                }
                for id, d in self.domains.items()
            },
            "global_threat_level": round(self.global_threat_level, 1),
            "game_active": self.game_active,
            "session_duration_minutes": self.session_duration_minutes,
            "elapsed_seconds": self.elapsed_seconds,
            "time_remaining_seconds": time_remaining,
            "eta_collapse_seconds": eta_seconds,
            "score": self.score,
        }
    
    def _get_domain_status(self, domain: Domain) -> str:
        """Determine domain status based on compromise level."""
        if domain.is_secured:
            return "SECURED"
        if domain.is_locked:
            return "LOCKED"
        if domain.compromise_percent >= 100:
            return "COMPROMISED"
        elif domain.compromise_percent >= 75:
            return "CRITICAL"
        elif domain.compromise_percent >= 50:
            return "ATTACKING"
        elif domain.compromise_percent >= 25:
            return "BREACHING"
        else:
            return "SCANNING"
    
    async def start_attack_simulation(self):
        """Start the automatic attack progression."""
        self.game_active = True
        self.start_time = time.time()
        self._attack_task = asyncio.create_task(self._attack_loop())
    
    async def stop_attack_simulation(self):
        """Stop the automatic attack progression."""
        self.game_active = False
        if self._attack_task:
            self._attack_task.cancel()
            try:
                await self._attack_task
            except asyncio.CancelledError:
                pass
    
    async def _attack_loop(self):
        """Main attack progression loop."""
        while self.game_active:
            base_increment = self._calculate_attack_increment()
            
            # Count unlocked sectors for potential difficulty compensation
            unlocked_count = sum(1 for d in self.domains.values() if not d.is_locked and d.is_active)
            locked_count = len(self.domains) - unlocked_count
            
            # Optional: increase attack speed on remaining sectors if some are locked
            compensation_multiplier = 1.0
            if locked_count > 0 and unlocked_count > 0:
                # Mild compensation - attack spreads to remaining sectors
                compensation_multiplier = 1.0 + (locked_count * 0.05)  # 5% faster per locked sector
            
            for domain in self.domains.values():
                # Skip locked or secured sectors
                if domain.is_locked or domain.is_secured:
                    continue
                    
                if domain.is_active and domain.compromise_percent < 100:
                    # Apply increment with domain-specific speed variation
                    variation = random.uniform(0.7, 1.3)
                    increment = base_increment * domain.attack_speed * variation * compensation_multiplier
                    domain.compromise_percent = min(100, domain.compromise_percent + increment)
            
            self._update_global_threat()
            
            # Check for total collapse
            if self.global_threat_level >= 100:
                # All systems compromised - game over
                pass
            
            # Notify callbacks
            for callback in self.on_update_callbacks:
                try:
                    await callback(self.get_state())
                except Exception:
                    pass
            
            await asyncio.sleep(2)  # Update every 2 seconds
    
    def adjust_score(self, amount: int) -> dict:
        """Adjust the team score by amount (positive or negative)."""
        old_score = self.score
        self.score += amount
        return {
            "success": True,
            "old_score": old_score,
            "new_score": self.score,
            "change": amount
        }
    
    def set_score(self, value: int) -> dict:
        """Set the score to a specific value."""
        old_score = self.score
        self.score = value
        return {
            "success": True,
            "old_score": old_score,
            "new_score": self.score
        }
    
    def update_top_students(self, students: List[Dict[str, Any]]):
        """
        Update top students from frontend scorecard.
        Expected format: [{"name": "Jose", "score": 45}, ...]
        """
        self.top_students = students[:10]  # Keep top 10
        if students:
            self.student_score = students[0].get("score", 0)
        print(f"[GAME] Updated top students: {[s.get('name') for s in self.top_students[:3]]}")
    
    def get_top_students(self, limit: int = 3) -> List[Dict[str, Any]]:
        """Get top performing students."""
        return self.top_students[:limit]
    
    def reset(self):
        """Reset the game to initial state."""
        self.domains = self._init_domains()
        self.global_threat_level = 0.0
        self.start_time = None
        self.elapsed_seconds = 0
        self.game_active = False
        self.score = 0  # Reset score
        # Reset password usage (both global flag and team tracking)
        for pw in self.passwords.values():
            pw.used = False
            pw.team_usage = {}
        # Reset all domain locks
        for domain in self.domains.values():
            domain.is_locked = False
            domain.is_secured = False
    
    # ═══════════════════════════════════════════════════════════════════════════
    # SCORECARD SYNC - Real-time sync across all GM clients
    # ═══════════════════════════════════════════════════════════════════════════
    
    def update_scorecard(self, students: List[Dict], columns: List[Dict]) -> int:
        """Update scorecard data and increment version."""
        self.scorecard_students = students
        self.scorecard_columns = columns
        self.scorecard_version += 1
        print(f"[SCORECARD] Updated v{self.scorecard_version} - {len(students)} students, {len(columns)} columns")
        return self.scorecard_version
    
    def get_scorecard(self) -> Dict:
        """Get current scorecard data."""
        return {
            "students": self.scorecard_students,
            "columns": self.scorecard_columns,
            "version": self.scorecard_version
        }
    
    def get_scorecard_version(self) -> int:
        """Get current scorecard version number."""
        return self.scorecard_version


# Global game state instance
game_state = GameState()
