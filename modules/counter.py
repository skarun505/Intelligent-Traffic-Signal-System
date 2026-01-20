"""
MODULE 4: Vehicle Counting
===========================
Counts vehicles class-wise and lane-wise using virtual counting lines.
"""

import cv2
import numpy as np
from typing import List, Dict, Tuple, Set
from collections import defaultdict
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config


class TrackedVehicle:
    """Represents a tracked vehicle with its history."""
    
    def __init__(self, detection, vehicle_id: int):
        self.id = vehicle_id
        self.class_name = detection.class_name
        self.positions = [detection.center]
        self.bbox = detection.bbox
        self.last_seen = 0
        self.counted = False
        
    def update(self, detection, frame_count: int):
        self.positions.append(detection.center)
        self.bbox = detection.bbox
        self.last_seen = frame_count
        self.class_name = detection.class_name
        if len(self.positions) > 30:
            self.positions.pop(0)


class VehicleCounter:
    """Vehicle counting module with tracking and virtual counting lines."""
    
    def __init__(self, frame_width: int = 1280, frame_height: int = 720):
        self.frame_width = frame_width
        self.frame_height = frame_height
        self.line_y = int(frame_height * config.COUNTING_LINE_POSITION)
        self.line_start = (0, self.line_y)
        self.line_end = (frame_width, self.line_y)
        
        self.total_count = 0
        self.class_counts = defaultdict(int)
        self.lane_counts = defaultdict(int)
        
        self.tracked_vehicles: Dict[int, TrackedVehicle] = {}
        self.next_vehicle_id = 0
        self.frame_count = 0
        self.max_disappeared = 30
        self.crossing_threshold = 10
        self.num_lanes = 3
        self.lane_width = frame_width // self.num_lanes
        
    def update_frame_dimensions(self, width: int, height: int):
        self.frame_width = width
        self.frame_height = height
        self.line_y = int(height * config.COUNTING_LINE_POSITION)
        self.line_start = (0, self.line_y)
        self.line_end = (width, self.line_y)
        self.lane_width = width // self.num_lanes
        
    def count(self, detections) -> Dict:
        self.frame_count += 1
        self._update_tracking(detections)
        crossed = self._check_line_crossings()
        self._cleanup_tracks()
        
        return {
            "total_count": self.total_count,
            "class_counts": dict(self.class_counts),
            "lane_counts": dict(self.lane_counts),
            "crossed_this_frame": crossed,
            "active_tracks": len(self.tracked_vehicles)
        }
    
    def _update_tracking(self, detections):
        if not detections:
            return
        used: Set[int] = set()
        
        for track_id, track in list(self.tracked_vehicles.items()):
            best_match, best_dist = None, float('inf')
            for i, det in enumerate(detections):
                if i in used:
                    continue
                dx = track.positions[-1][0] - det.center[0]
                dy = track.positions[-1][1] - det.center[1]
                dist = np.sqrt(dx**2 + dy**2)
                max_dist = max(det.width, det.height) * 1.5
                if dist < max_dist and dist < best_dist:
                    best_match, best_dist = i, dist
            if best_match is not None:
                track.update(detections[best_match], self.frame_count)
                used.add(best_match)
        
        for i, det in enumerate(detections):
            if i not in used:
                self.tracked_vehicles[self.next_vehicle_id] = TrackedVehicle(det, self.next_vehicle_id)
                self.next_vehicle_id += 1
    
    def _check_line_crossings(self):
        crossed = []
        for track in self.tracked_vehicles.values():
            if track.counted or len(track.positions) < 2:
                continue
            prev_y, curr_y = track.positions[-2][1], track.positions[-1][1]
            if (prev_y < self.line_y - self.crossing_threshold and curr_y >= self.line_y - self.crossing_threshold) or \
               (prev_y > self.line_y + self.crossing_threshold and curr_y <= self.line_y + self.crossing_threshold):
                track.counted = True
                self.total_count += 1
                self.class_counts[track.class_name] += 1
                lane = min(track.positions[-1][0] // self.lane_width + 1, self.num_lanes)
                self.lane_counts[f"Lane_{lane}"] += 1
                crossed.append(track)
        return crossed
    
    def _cleanup_tracks(self):
        to_remove = [tid for tid, t in self.tracked_vehicles.items() 
                     if self.frame_count - t.last_seen > self.max_disappeared]
        for tid in to_remove:
            del self.tracked_vehicles[tid]
    
    def draw_counting_info(self, frame: np.ndarray) -> np.ndarray:
        output = frame.copy()
        cv2.line(output, self.line_start, self.line_end, config.COUNTING_LINE_COLOR, 3)
        cv2.putText(output, "COUNTING LINE", (10, self.line_y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, config.COUNTING_LINE_COLOR, 2)
        
        for track in self.tracked_vehicles.values():
            color = (0, 255, 255) if track.counted else (0, 255, 0)
            if len(track.positions) > 1:
                for i in range(1, len(track.positions)):
                    cv2.line(output, track.positions[i-1], track.positions[i], color, 2)
            cv2.circle(output, track.positions[-1], 5, color, -1)
        
        cv2.rectangle(output, (10, 10), (200, 80), (0, 0, 0), -1)
        cv2.putText(output, f"Total: {self.total_count}", (20, 35), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
        cv2.putText(output, f"Active: {len(self.tracked_vehicles)}", (20, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        return output
    
    def reset_counts(self):
        self.total_count = 0
        self.class_counts = defaultdict(int)
        self.lane_counts = defaultdict(int)
        self.tracked_vehicles = {}
        self.next_vehicle_id = 0
        self.frame_count = 0
    
    def get_counts(self) -> Dict:
        return {"total_count": self.total_count, "class_counts": dict(self.class_counts), 
                "lane_counts": dict(self.lane_counts), "active_tracks": len(self.tracked_vehicles)}
