"""
MODULE 5 & 6: Traffic Density Calculation & Clustering
========================================================
Calculates traffic density using weighted vehicle counts and clusters into Low/Medium/High.
"""

import numpy as np
from typing import Dict, Tuple
from collections import defaultdict
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config


class TrafficDensityAnalyzer:
    """
    Analyzes traffic density based on vehicle counts and types.
    
    Weighted Formula:
    Traffic Score = (Car × 1) + (Bus × 3) + (Truck × 3) + (Auto × 1.5) + (Motorcycle × 0.5) + ...
    
    Clustering Rules:
    - Score < 10 → LOW Traffic
    - Score 10-25 → MEDIUM Traffic
    - Score > 25 → HIGH Traffic
    """
    
    def __init__(self):
        self.weights = config.VEHICLE_WEIGHTS
        self.low_threshold = config.DENSITY_LOW_THRESHOLD
        self.high_threshold = config.DENSITY_HIGH_THRESHOLD
        self.current_score = 0.0
        self.current_density = "LOW"
        self.score_history = []
        self.max_history = 30
        
    def calculate_score(self, class_counts: Dict[str, int]) -> float:
        """
        Calculate weighted traffic score.
        
        Args:
            class_counts: Dictionary of vehicle class counts
            
        Returns:
            float: Weighted traffic score
        """
        score = 0.0
        for vehicle_class, count in class_counts.items():
            weight = self.weights.get(vehicle_class, 1.0)
            score += count * weight
        
        self.current_score = round(score, 2)
        self.score_history.append(self.current_score)
        if len(self.score_history) > self.max_history:
            self.score_history.pop(0)
            
        return self.current_score
    
    def cluster_density(self, score: float = None) -> str:
        """
        Cluster traffic into Low, Medium, or High density.
        
        Args:
            score: Traffic score (uses current_score if None)
            
        Returns:
            str: Density level (LOW, MEDIUM, or HIGH)
        """
        if score is None:
            score = self.current_score
            
        if score < self.low_threshold:
            self.current_density = "LOW"
        elif score <= self.high_threshold:
            self.current_density = "MEDIUM"
        else:
            self.current_density = "HIGH"
            
        return self.current_density
    
    def analyze(self, class_counts: Dict[str, int]) -> Dict:
        """
        Complete traffic analysis.
        
        Args:
            class_counts: Dictionary of vehicle class counts
            
        Returns:
            Dict with score, density level, and color
        """
        score = self.calculate_score(class_counts)
        density = self.cluster_density(score)
        
        color_map = {"LOW": "#00FF00", "MEDIUM": "#FFD700", "HIGH": "#FF4444"}
        
        return {
            "score": score,
            "density": density,
            "color": color_map.get(density, "#FFFFFF"),
            "breakdown": self._get_breakdown(class_counts)
        }
    
    def _get_breakdown(self, class_counts: Dict[str, int]) -> Dict:
        """Get detailed score breakdown by vehicle type."""
        breakdown = {}
        for vehicle_class, count in class_counts.items():
            if count > 0:
                weight = self.weights.get(vehicle_class, 1.0)
                breakdown[vehicle_class] = {
                    "count": count,
                    "weight": weight,
                    "contribution": round(count * weight, 2)
                }
        return breakdown
    
    def get_average_score(self) -> float:
        """Get average score from history."""
        if not self.score_history:
            return 0.0
        return round(sum(self.score_history) / len(self.score_history), 2)
    
    def get_status(self) -> Dict:
        """Get current traffic status."""
        return {
            "current_score": self.current_score,
            "density": self.current_density,
            "average_score": self.get_average_score(),
            "thresholds": {"low": self.low_threshold, "high": self.high_threshold}
        }
