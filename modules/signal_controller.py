"""
MODULE 7: Dynamic Traffic Signal Controller
=============================================
Controls traffic signals dynamically based on traffic density.
"""

import time
from typing import Dict, Tuple
from enum import Enum
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config


class SignalState(Enum):
    RED = "RED"
    YELLOW = "YELLOW"
    GREEN = "GREEN"


class SignalController:
    """
    Dynamic traffic signal controller.
    
    Signal Timing Logic:
    - LOW Traffic → Green: 20 seconds
    - MEDIUM Traffic → Green: 40 seconds
    - HIGH Traffic → Green: 60 seconds
    
    Signal Flow: RED → YELLOW → GREEN → (repeat)
    """
    
    def __init__(self):
        self.timing = config.SIGNAL_TIMING
        self.yellow_duration = config.YELLOW_DURATION
        
        self.current_state = SignalState.RED
        self.current_density = "LOW"
        self.green_duration = self.timing["LOW"]
        
        self.state_start_time = time.time()
        self.time_remaining = 0
        self.cycle_count = 0
        
        self.colors = {
            SignalState.RED: (0, 0, 255),
            SignalState.YELLOW: (0, 255, 255),
            SignalState.GREEN: (0, 255, 0)
        }
        
    def update_density(self, density: str):
        """Update traffic density and adjust timing."""
        if density in self.timing:
            self.current_density = density
            if self.current_state == SignalState.GREEN:
                new_duration = self.timing[density]
                if new_duration > self.green_duration:
                    self.green_duration = new_duration
    
    def update(self) -> Dict:
        """
        Update signal state based on elapsed time.
        
        Returns:
            Dict with current signal status
        """
        current_time = time.time()
        elapsed = current_time - self.state_start_time
        
        if self.current_state == SignalState.RED:
            duration = self.green_duration
            self.time_remaining = max(0, duration - elapsed)
            if elapsed >= duration:
                self._transition_to(SignalState.YELLOW)
                
        elif self.current_state == SignalState.YELLOW:
            self.time_remaining = max(0, self.yellow_duration - elapsed)
            if elapsed >= self.yellow_duration:
                self._transition_to(SignalState.GREEN)
                
        elif self.current_state == SignalState.GREEN:
            self.time_remaining = max(0, self.green_duration - elapsed)
            if elapsed >= self.green_duration:
                self._transition_to(SignalState.RED)
                self.cycle_count += 1
        
        return self.get_status()
    
    def _transition_to(self, new_state: SignalState):
        """Transition to a new signal state."""
        self.current_state = new_state
        self.state_start_time = time.time()
        
        if new_state == SignalState.GREEN:
            self.green_duration = self.timing.get(self.current_density, 20)
    
    def get_status(self) -> Dict:
        """Get current signal status."""
        return {
            "state": self.current_state.value,
            "color": self.colors[self.current_state],
            "time_remaining": round(self.time_remaining, 1),
            "density": self.current_density,
            "green_duration": self.green_duration,
            "cycle_count": self.cycle_count
        }
    
    def force_state(self, state: str):
        """Force a specific signal state (for testing)."""
        state_map = {"RED": SignalState.RED, "YELLOW": SignalState.YELLOW, "GREEN": SignalState.GREEN}
        if state in state_map:
            self._transition_to(state_map[state])
    
    def reset(self):
        """Reset the signal controller."""
        self.current_state = SignalState.RED
        self.state_start_time = time.time()
        self.cycle_count = 0
