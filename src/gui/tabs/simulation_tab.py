from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QGridLayout, 
                             QGroupBox, QLabel, QComboBox, QDoubleSpinBox,
                             QPushButton, QTextEdit, QLineEdit)
from PyQt6.QtCore import pyqtSignal
import numpy as np
from datetime import datetime, timedelta
from src.models.lloyds_mirror import LloydsMirror
from src.data.sound_speed_profiles import sound_speed_profiles
from src.utils.logger import setup_logger

logger = setup_logger(__name__)


class SimulationTab(QWidget):
    """Simulation setup tab with physics engine and progress tracking"""
    
    # Signals
    propagation_computed = pyqtSignal(dict)
    def __init__(self):
        super().__init__()
        self.vessel_route_points = []  # Legacy single track support
        self.sensor_positions = []
        self.vessel_speed_knots = 10.0  # Default vessel speed in knots
        self.vessel_tracks = []  # All vessel tracks
        self.init_ui()
        
    def init_ui(self):
        """Initialize the simulation tab UI"""
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        
        # Propagation Parameters - Expanded to take up more space
        propagation_group = QGroupBox("Propagation Parameters")
        propagation_group.setMinimumHeight(500)  # Increased height
        propagation_layout = QGridLayout(propagation_group)
        propagation_layout.setSpacing(20)  # Increased spacing
        
        # Vessel parameters - larger spinboxes
        propagation_layout.addWidget(QLabel("Vessel Elevation (m):"), 0, 0)
        self.vessel_depth_spinbox = QDoubleSpinBox()
        self.vessel_depth_spinbox.setRange(-1000.0, 100.0)
        self.vessel_depth_spinbox.setValue(-10.0)
        self.vessel_depth_spinbox.setDecimals(1)
        self.vessel_depth_spinbox.setMinimumWidth(150)
        self.vessel_depth_spinbox.setMinimumHeight(35)
        self.vessel_depth_spinbox.setSuffix(" m")
        self.vessel_depth_spinbox.setToolTip("Negative = below sea level, 0 = surface, Positive = above water")
        propagation_layout.addWidget(self.vessel_depth_spinbox, 0, 1)
        
        # Frequency array input (comma-separated)
        propagation_layout.addWidget(QLabel("Frequencies (Hz):"), 1, 0)
        self.frequency_input = QLineEdit()
        self.frequency_input.setPlaceholderText("e.g., 100, 500, 1000 or 100:50:1000")
        self.frequency_input.setText("100, 500, 1000")
        self.frequency_input.setMinimumWidth(150)
        self.frequency_input.setMinimumHeight(35)
        propagation_layout.addWidget(self.frequency_input, 1, 1)
        
        # Receiver elevation array input (comma-separated)
        rd_label = QLabel("Receiver Elevations (m):")
        rd_label.setToolTip("Negative = below sea level\nFor single propagation: uses all elevations\nFor multi-source spectrogram: uses FIRST elevation only")
        propagation_layout.addWidget(rd_label, 2, 0)
        self.rd_input = QLineEdit()
        self.rd_input.setPlaceholderText("e.g., -10, -20, -30 or -50:-10:-10 (negative = underwater)")
        self.rd_input.setText("-10, -20, -30")
        self.rd_input.setMinimumWidth(150)
        self.rd_input.setMinimumHeight(35)
        self.rd_input.setToolTip("Negative values = below sea level (e.g., -10 = 10m underwater)\nFor multi-source spectrogram, only the FIRST elevation will be used")
        propagation_layout.addWidget(self.rd_input, 2, 1)
        
        # Range array input (comma-separated)
        propagation_layout.addWidget(QLabel("Ranges (m):"), 3, 0)
        self.range_input = QLineEdit()
        self.range_input.setPlaceholderText("e.g., 100, 500, 1000 or 10:50:1500")
        self.range_input.setText("10:50:1500")
        self.range_input.setMinimumWidth(150)
        self.range_input.setMinimumHeight(35)
        propagation_layout.addWidget(self.range_input, 3, 1)
        
        # Sound speed source selection
        propagation_layout.addWidget(QLabel("Sound Speed Source:"), 4, 0)
        self.sound_speed_source_combo = QComboBox()
        self.sound_speed_source_combo.addItems(["From CTD Profile", "Manual"])
        self.sound_speed_source_combo.setMinimumWidth(150)
        self.sound_speed_source_combo.setMinimumHeight(35)
        propagation_layout.addWidget(self.sound_speed_source_combo, 4, 1)
        
        # CTD Profile Date selector
        propagation_layout.addWidget(QLabel("CTD Profile Date:"), 5, 0)
        self.ctd_profile_combo = QComboBox()
        self.ctd_profile_combo.addItems(sorted(sound_speed_profiles.keys()))
        self.ctd_profile_combo.setMinimumWidth(150)
        self.ctd_profile_combo.setMinimumHeight(35)
        propagation_layout.addWidget(self.ctd_profile_combo, 5, 1)
        
        propagation_layout.addWidget(QLabel("Manual Sound Speed (m/s):"), 6, 0)
        self.manual_sound_speed_spinbox = QDoubleSpinBox()
        self.manual_sound_speed_spinbox.setRange(1000.0, 2000.0)
        self.manual_sound_speed_spinbox.setValue(1500.0)
        self.manual_sound_speed_spinbox.setDecimals(1)
        self.manual_sound_speed_spinbox.setMinimumWidth(150)
        self.manual_sound_speed_spinbox.setMinimumHeight(35)
        propagation_layout.addWidget(self.manual_sound_speed_spinbox, 6, 1)
        
        # Vessel type selection
        propagation_layout.addWidget(QLabel("Vessel Type:"), 7, 0)
        self.vessel_type_combo = QComboBox()
        self.vessel_type_combo.addItems(["Cruise", "Tour", "Fishing", "Cargo", "Military"])
        self.vessel_type_combo.setMinimumWidth(150)
        self.vessel_type_combo.setMinimumHeight(35)
        propagation_layout.addWidget(self.vessel_type_combo, 7, 1)
        
        
        layout.addWidget(propagation_group)
        
        # Propagation Control Section
        control_group = QGroupBox("Propagation Control")
        control_layout = QVBoxLayout(control_group)
        
        # Run propagation button
        self.run_propagation_btn = QPushButton("Run Propagation Model")
        self.run_propagation_btn.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                font-weight: bold;
                padding: 8px;
                border-radius: 6px;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
        """)
        control_layout.addWidget(self.run_propagation_btn)

        # Multi-source propagation button
        self.run_multi_source_btn = QPushButton("Run Multi-Source Simulation (Spectrogram)")
        self.run_multi_source_btn.setStyleSheet("""
            QPushButton {
                background-color: #FFA500;
                color: white;
                font-weight: bold;
                padding: 8px;
                border-radius: 6px;
            }
            QPushButton:hover {
                background-color: #FF8C00;
            }
        """)
        self.run_multi_source_btn.setToolTip("Creates time-frequency spectrogram using FIRST sensor and FIRST receiver depth")
        control_layout.addWidget(self.run_multi_source_btn)
        
        # Status display - shows when propagation is running
        self.status_text = QTextEdit()
        self.status_text.setReadOnly(True)
        self.status_text.setMaximumHeight(100)
        self.status_text.setPlaceholderText("Propagation status will appear here...")
        self.status_text.setStyleSheet("""
            QTextEdit {
                font-family: 'Courier New', monospace;
                font-size: 10pt;
                background-color: #f8f9fa;
                border: 1px solid #dee2e6;
                border-radius: 4px;
                padding: 8px;
            }
        """)
        control_layout.addWidget(QLabel("Status:"))
        control_layout.addWidget(self.status_text)
        
        layout.addWidget(control_group)
        
        # Connect signals
        self.run_propagation_btn.clicked.connect(self.run_propagation)
        self.run_multi_source_btn.clicked.connect(self.run_multi_source_simulation)
        self.vessel_type_combo.currentTextChanged.connect(self.update_sound_speed_from_vessel_type)
        self.sound_speed_source_combo.currentTextChanged.connect(self.on_sound_speed_source_changed)
        
        # Set initial sound speed based on default vessel type
        self.update_sound_speed_from_vessel_type(self.vessel_type_combo.currentText())
            
        
    def parse_array_input(self, input_string):
        """Parse input string to numpy array
        Supports formats:
        - Comma-separated: "10, 20, 30"
        - MATLAB-style range: "10:5:50" (start:step:stop)
        - MATLAB-style linspace: "10:50" (start:stop, generates 50 points)
        """
        input_string = input_string.strip()
        
        # Check for MATLAB-style range (start:step:stop)
        if ':' in input_string:
            parts = input_string.split(':')
            if len(parts) == 3:
                # start:step:stop
                start = float(parts[0])
                step = float(parts[1])
                stop = float(parts[2])
                return np.arange(start, stop + step, step)
            elif len(parts) == 2:
                # start:stop (generate 50 points by default)
                start = float(parts[0])
                stop = float(parts[1])
                return np.linspace(start, stop, 50)
        
        # Comma-separated values
        values = [float(x.strip()) for x in input_string.split(',')]
        return np.array(values)
    
    def run_propagation(self):
        """Run the Lloyd's Mirror propagation model for each sensor"""
        try:
            # Get parameters from GUI (now in elevation)
            vessel_elevation = self.vessel_depth_spinbox.value()
            vessel_type = self.vessel_type_combo.currentText()
            
            # Parse array inputs (now in elevation)
            base_range_array = self.parse_array_input(self.range_input.text())
            rd_array = self.parse_array_input(self.rd_input.text())  # Elevations (negative below surface)
            freq_array = self.parse_array_input(self.frequency_input.text())
            
            # Get sound speed at vessel elevation (convert to positive depth for lookup)
            sound_speed = self.get_sound_speed_at_depth(abs(vessel_elevation))
            
            source = self.sound_speed_source_combo.currentText()
            if source == "From CTD Profile":
                profile_date = self.ctd_profile_combo.currentText()
                profile = sound_speed_profiles[profile_date]
                self.status_text.append(f"Using CTD profile from {profile_date}")
                self.status_text.append(f"Location: ({profile['lat']:.4f}, {profile['lon']:.4f})")
                self.status_text.append(f"Sound speed at {abs(vessel_elevation)}m depth: {sound_speed:.1f} m/s")
            
            # Check if we have sensors and vessel route - if so, compute for each sensor
            if self.sensor_positions and self.vessel_route_points:
                self.status_text.append(f"Computing propagation for {len(self.sensor_positions)} sensor(s)...")
                
                # Use first vessel position as source location
                vessel_pos = self.vessel_route_points[0]
                
                receiver_models = {}
                for sensor_idx, sensor_pos in enumerate(self.sensor_positions):
                    sensor_name = f"Sensor {sensor_idx + 1}"
                    
                    # Compute distance from vessel to this sensor
                    distance = self._compute_distance_meters(vessel_pos[0], vessel_pos[1], 
                                                            sensor_pos[0], sensor_pos[1])
                    
                    self.status_text.append(f"  {sensor_name}: {distance:.1f}m from vessel at ({sensor_pos[0]:.4f}°, {sensor_pos[1]:.4f}°)")
                    
                    # Use the user's input range array for Lloyd's Mirror visualization
                    # This gives proper resolution to see interference patterns
                    # The sensor distance is just shown as a reference line
                    range_array = base_range_array.copy()
                    
                    # Create Lloyd's Mirror model for this sensor
                    lloyds_model = LloydsMirror(
                        r=range_array,
                        sd=vessel_elevation,
                        rd=rd_array,
                        c=sound_speed,
                        f_center_array=freq_array
                    )
                    lloyds_model.compute_propagation_loss()
                    
                    receiver_models[sensor_name] = {
                        'model': lloyds_model,
                        'distance': distance,
                        'position': sensor_pos,
                        'range_array': range_array
                    }
                
                # Use first sensor's model as default
                first_sensor = list(receiver_models.keys())[0]
                lloyds_model = receiver_models[first_sensor]['model']
                range_array = receiver_models[first_sensor]['range_array']
                
                # Get results
                propagation_loss = lloyds_model.get_propagation_loss()
                avg_pl = np.mean(propagation_loss)
                
                self.status_text.append(f"Propagation model completed for {len(self.sensor_positions)} sensors!")
                self.status_text.append(f"→ Use receiver dropdown in Results tab to switch between sensors")
                
                # Prepare inputs for export
                inputs = {
                    'vessel_elevation': vessel_elevation,
                    'vessel_type': vessel_type,
                    'ranges': range_array.tolist(),
                    'receiver_elevations': rd_array.tolist(),
                    'frequencies': freq_array.tolist(),
                    'sound_speed': sound_speed,
                    'sound_speed_source': self.sound_speed_source_combo.currentText(),
                    'ctd_profile': self.ctd_profile_combo.currentText() if self.sound_speed_source_combo.currentText() == "From CTD Profile" else None,
                    'sensor_positions': self.sensor_positions.copy()
                }
                
                # Emit results with multi-receiver data
                results = {
                    'mode': 'multi_receiver_propagation',
                    'vessel_elevation': vessel_elevation,
                    'receiver_elevation_range': f"{rd_array[0]:.1f} to {rd_array[-1]:.1f}",
                    'range_range': f"{range_array[0]:.1f}-{range_array[-1]:.1f}",
                    'frequency_range': f"{freq_array[0]:.1f}-{freq_array[-1]:.1f}",
                    'sound_speed': sound_speed,
                    'propagation_loss': avg_pl,
                    'model': lloyds_model,
                    'receiver_models': receiver_models,
                    'num_receivers': len(self.sensor_positions),
                    'inputs': inputs
                }
                self.propagation_computed.emit(results)
                
            else:
                # No sensors - use standard range array
                range_array = base_range_array
                
                # Create Lloyd's Mirror model with elevation values
                lloyds_model = LloydsMirror(
                    r=range_array,
                    sd=vessel_elevation,  # Elevation (negative below surface)
                    rd=rd_array,          # Elevations (negative below surface)
                    c=sound_speed,
                    f_center_array=freq_array
                )
                
                # Compute propagation loss
                lloyds_model.compute_propagation_loss()
                
                # Get results
                propagation_loss = lloyds_model.get_propagation_loss()
                
                # Calculate average propagation loss for summary
                avg_pl = np.mean(propagation_loss)
                
                # Display status
                self.status_text.append(f"Propagation model completed successfully!")
                self.status_text.append(f"Computed for {len(range_array)} ranges, {len(rd_array)} elevations, {len(freq_array)} frequencies")
                self.status_text.append(f"Range: {range_array[0]:.1f} to {range_array[-1]:.1f} m")
                self.status_text.append(f"Receiver Elevations: {rd_array[0]:.1f} to {rd_array[-1]:.1f} m")
                self.status_text.append(f"Frequencies: {freq_array[0]:.1f} to {freq_array[-1]:.1f} Hz")
                self.status_text.append(f"Results sent to Results tab")
                
                if not self.sensor_positions:
                    self.status_text.append("TIP: Place sensors in Environment tab to compute per-sensor propagation")
                if not self.vessel_route_points:
                    self.status_text.append("TIP: Add vessel route in Vessel tab for distance-based computation")
                
                # Prepare inputs for export
                inputs = {
                    'vessel_elevation': vessel_elevation,
                    'vessel_type': vessel_type,
                    'ranges': range_array.tolist(),
                    'receiver_elevations': rd_array.tolist(),
                    'frequencies': freq_array.tolist(),
                    'sound_speed': sound_speed,
                    'sound_speed_source': self.sound_speed_source_combo.currentText(),
                    'ctd_profile': self.ctd_profile_combo.currentText() if self.sound_speed_source_combo.currentText() == "From CTD Profile" else None
                }
                
                # Emit results
                results = {
                    'vessel_elevation': vessel_elevation,
                    'receiver_elevation_range': f"{rd_array[0]:.1f} to {rd_array[-1]:.1f}",
                    'range_range': f"{range_array[0]:.1f}-{range_array[-1]:.1f}",
                    'frequency_range': f"{freq_array[0]:.1f}-{freq_array[-1]:.1f}",
                    'sound_speed': sound_speed,
                    'propagation_loss': avg_pl,
                    'model': lloyds_model,
                    'inputs': inputs
                }
                self.propagation_computed.emit(results)
            
        except Exception as e:
            self.status_text.append(f"Error running propagation model: {str(e)}")
            
    def update_sound_speed_from_vessel_type(self, vessel_type):
        """Update sound speed when vessel type changes - currently unused"""
        pass
    
    def set_vessel_data(self, vessel_data):
        """Receive full vessel data including speed from main window"""
        # Store all tracks for multi-track simulation
        if 'tracks' in vessel_data:
            self.vessel_tracks = []
            for track in vessel_data['tracks']:
                if track.get('enabled', True) and track.get('route_points'):
                    self.vessel_tracks.append(track.copy())
            if self.vessel_tracks:
                logger.info(f"Loaded {len(self.vessel_tracks)} enabled vessel track(s)")
                self.status_text.append(f"Loaded {len(self.vessel_tracks)} vessel track(s)")
        
        # Legacy single track support
        if 'route_points' in vessel_data:
            self.vessel_route_points = vessel_data['route_points'].copy()
        if 'speed' in vessel_data:
            self.vessel_speed_knots = vessel_data['speed']
            vessel_speed_ms = self.vessel_speed_knots * 0.514444
            logger.info(f"Default vessel speed: {self.vessel_speed_knots} knots = {vessel_speed_ms:.2f} m/s")
    
    def set_sensor_positions(self, sensors):
        """Receive sensor positions from environment tab"""
        self.sensor_positions = sensors.copy()

    def get_simulation_config(self):
        """Return current simulation parameters for scenario config"""
        return {
            'vessel_depth': self.vessel_depth_spinbox.value(),
            'frequencies': self.frequency_input.text(),
            'receiver_depths': self.rd_input.text(),
            'ranges': self.range_input.text(),
            'sound_speed_source': self.sound_speed_source_combo.currentText(),
            'ctd_profile': self.ctd_profile_combo.currentText(),
            'manual_sound_speed': self.manual_sound_speed_spinbox.value(),
            'vessel_type_selection': self.vessel_type_combo.currentText()
        }

    def apply_simulation_config(self, config: dict):
        """Apply simulation parameters from scenario config"""
        if not config:
            return
        if 'vessel_depth' in config:
            self.vessel_depth_spinbox.setValue(config['vessel_depth'])
        if 'frequencies' in config:
            self.frequency_input.setText(config['frequencies'])
        if 'receiver_depths' in config:
            self.rd_input.setText(config['receiver_depths'])
        if 'ranges' in config:
            self.range_input.setText(config['ranges'])
        if 'sound_speed_source' in config:
            self.sound_speed_source_combo.setCurrentText(config['sound_speed_source'])
        if 'ctd_profile' in config:
            self.ctd_profile_combo.setCurrentText(config['ctd_profile'])
        if 'manual_sound_speed' in config:
            self.manual_sound_speed_spinbox.setValue(config['manual_sound_speed'])
        if 'vessel_type_selection' in config:
            self.vessel_type_combo.setCurrentText(config['vessel_type_selection'])

    def run_multi_source_simulation(self):
        """Run propagation for ALL tracks and ALL sensors"""
        try:
            # Check for tracks (multi-track) or fallback to single route
            tracks_to_process = []
            if self.vessel_tracks:
                tracks_to_process = [t for t in self.vessel_tracks if t.get('enabled', True) and t.get('route_points')]
            elif self.vessel_route_points:
                # Legacy single track fallback
                tracks_to_process = [{
                    'name': 'Vessel 1',
                    'route_points': self.vessel_route_points,
                    'speed_knots': self.vessel_speed_knots,
                    'elevation': self.vessel_depth_spinbox.value(),
                    'color': 'red'
                }]
            
            if not tracks_to_process:
                self.status_text.append("ERROR: No vessel route points available.")
                self.status_text.append("→ Go to Vessel tab and click on the map to add route waypoints.")
                return
            
            if not self.sensor_positions:
                self.status_text.append("ERROR: No sensor positions available.")
                self.status_text.append("→ Go to Environment tab and click on the map to add sensor(s).")
                return

            range_array = self.parse_array_input(self.range_input.text())
            rd_array = self.parse_array_input(self.rd_input.text())
            freq_array = self.parse_array_input(self.frequency_input.text())

            if len(rd_array) == 0 or len(freq_array) == 0 or len(range_array) == 0:
                self.status_text.append("ERROR: Invalid input arrays for multi-source simulation.")
                return

            # Use first receiver elevation only for spectrogram
            elevation_index = 0
            receiver_elevation = rd_array[elevation_index]
            if len(rd_array) > 1:
                self.status_text.append(f"NOTE: Using FIRST receiver elevation only: {receiver_elevation:.1f}m (of {len(rd_array)} specified)")
            else:
                self.status_text.append(f"Using receiver elevation: {receiver_elevation:.1f}m")
            
            self.status_text.append(f"Processing {len(tracks_to_process)} track(s) × {len(self.sensor_positions)} sensor(s)...")
            
            # Store results for each track
            track_results = {}
            all_track_spectrograms = []  # For combined view
            combined_time_labels = []
            
            for track_idx, track in enumerate(tracks_to_process):
                track_name = track.get('name', f'Track {track_idx + 1}')
                track_speed = track.get('speed_knots', self.vessel_speed_knots)
                track_elevation = track.get('elevation', self.vessel_depth_spinbox.value())
                route_points = track.get('route_points', [])
                
                self.status_text.append(f"\n{'='*40}")
                self.status_text.append(f"Processing {track_name}:")
                self.status_text.append(f"  Speed: {track_speed:.1f} knots, Elevation: {track_elevation:.1f}m")
                self.status_text.append(f"  Route points: {len(route_points)}")
                
                # Get sound speed at this track's elevation
                sound_speed = self.get_sound_speed_at_depth(abs(track_elevation))
                
                # Resample route for this track
                # Temporarily set speed for resampling
                original_speed = self.vessel_speed_knots
                self.vessel_speed_knots = track_speed
                sampled_points, sample_labels = self._resample_route(route_points)
                self.vessel_speed_knots = original_speed
                
                if track_idx == 0:
                    combined_time_labels = sample_labels
                
                # Store results for each sensor for this track
                receiver_spectrograms = {}
                
                for sensor_idx, receiver_pos in enumerate(self.sensor_positions):
                    sensor_name = f"Sensor {sensor_idx + 1}"
                    self.status_text.append(f"    Computing {sensor_name}...")
                    
                    spectrogram_rows = []
                    
                    for idx, (lon, lat) in enumerate(sampled_points):
                        distance = self._compute_distance_meters(lon, lat, receiver_pos[0], receiver_pos[1])
                        if distance < 1.0:
                            distance = max(range_array[0], 1.0)
                        single_range = np.array([distance])

                        lloyds_model = LloydsMirror(
                            r=single_range,
                            sd=track_elevation,
                            rd=rd_array,
                            c=sound_speed,
                            f_center_array=freq_array
                        )
                        lloyds_model.compute_propagation_loss()
                        pl_data = lloyds_model.pl
                        freq_slice = pl_data[elevation_index, 0, :]
                        spectrogram_rows.append(freq_slice)
                    
                    receiver_spectrograms[sensor_name] = {
                        'data': np.array(spectrogram_rows),
                        'position': receiver_pos,
                        'sensor_index': sensor_idx
                    }
                
                # Compute per-track aggregate
                track_all_spectrograms = np.stack([r['data'] for r in receiver_spectrograms.values()], axis=0)
                all_track_spectrograms.append(track_all_spectrograms)
                
                track_results[track_name] = {
                    'receiver_spectrograms': receiver_spectrograms,
                    'all_spectrograms': track_all_spectrograms,
                    'time_labels': sample_labels,
                    'speed_knots': track_speed,
                    'elevation': track_elevation,
                    'sound_speed': sound_speed,
                    'color': track.get('color', 'red'),
                    'aggregate_stats': {
                        'mean': np.mean(track_all_spectrograms, axis=0),
                        'min': np.min(track_all_spectrograms, axis=0),
                        'max': np.max(track_all_spectrograms, axis=0),
                        'std': np.std(track_all_spectrograms, axis=0),
                    }
                }
                
                self.status_text.append(f"  ✓ {track_name} completed: {len(sampled_points)} samples")
            
            # Compute combined aggregate across ALL tracks and sensors
            # Only possible if all tracks have the same number of time samples
            combined_spectrograms = []
            track_shapes = []
            for track_name, track_data in track_results.items():
                # Each track's all_spectrograms is (num_sensors, num_times, num_freqs)
                combined_spectrograms.append(track_data['all_spectrograms'])
                track_shapes.append(track_data['all_spectrograms'].shape[1])  # num_times dimension
            
            # Check if all tracks have the same time dimension
            combined_aggregate_stats = None
            if len(set(track_shapes)) == 1:
                # All tracks have same length - can compute combined stats
                track_means = np.stack([np.mean(t, axis=0) for t in combined_spectrograms], axis=0)
                combined_aggregate_stats = {
                    'mean': np.mean(track_means, axis=0),  # Average across all tracks
                    'min': np.min(track_means, axis=0),    # Best track at each point
                    'max': np.max(track_means, axis=0),    # Worst track at each point
                    'std': np.std(track_means, axis=0),    # Variability between tracks
                }
            else:
                # Tracks have different lengths - skip combined aggregate
                self.status_text.append(f"Note: Tracks have different lengths ({track_shapes}), combined stats not available.")
            
            # Use first track's first sensor for backward compatibility
            first_track = list(track_results.keys())[0]
            first_receiver_data = track_results[first_track]['receiver_spectrograms']['Sensor 1']['data']
            
            results = {
                'mode': 'multi_track',
                'num_tracks': len(tracks_to_process),
                'num_receivers': len(self.sensor_positions),
                'track_results': track_results,
                'track_names': list(track_results.keys()),
                'combined_aggregate_stats': combined_aggregate_stats,
                'receiver_elevation_range': f"{receiver_elevation:.1f}",
                'range_range': f"{range_array[0]:.1f}-{range_array[-1]:.1f}",
                'frequency_range': f"{freq_array[0]:.1f}-{freq_array[-1]:.1f}",
                'frequencies': freq_array,
                'time_labels': combined_time_labels,
                # Backward compatibility
                'receiver_spectrograms': track_results[first_track]['receiver_spectrograms'],
                'aggregate_stats': track_results[first_track]['aggregate_stats'],
                'all_spectrograms': track_results[first_track]['all_spectrograms'],
                'spectrogram': {
                    'data': first_receiver_data,
                    'frequencies': freq_array,
                    'time_labels': track_results[first_track]['time_labels'],
                    'receiver_elevation': receiver_elevation
                },
                'inputs': {
                    'receiver_elevations': rd_array.tolist(),
                    'frequencies': freq_array.tolist(),
                    'ranges': range_array.tolist(),
                    'sensor_positions': self.sensor_positions.copy(),
                    'tracks': [{
                        'name': t.get('name'),
                        'speed_knots': t.get('speed_knots'),
                        'elevation': t.get('elevation'),
                        'num_points': len(t.get('route_points', []))
                    } for t in tracks_to_process]
                }
            }

            self.status_text.append("\n" + "="*50)
            self.status_text.append(f"✓ MULTI-TRACK SIMULATION COMPLETED")
            self.status_text.append(f"  • Tracks processed: {len(tracks_to_process)}")
            self.status_text.append(f"  • Sensors per track: {len(self.sensor_positions)}")
            self.status_text.append(f"  • Frequencies: {len(freq_array)} bands")
            self.status_text.append(f"  • Receiver elevation: {receiver_elevation:.1f}m")
            self.status_text.append("→ View results in Results tab")
            self.status_text.append("  Use Track dropdown to switch between tracks")
            self.propagation_computed.emit(results)

        except Exception as e:
            import traceback
            error_trace = traceback.format_exc()
            self.status_text.append(f"Error running multi-source simulation: {str(e)}")
            self.status_text.append(f"Traceback:\n{error_trace}")
            logger.error(f"Multi-source simulation error: {e}\n{error_trace}")

    def _compute_distance_meters(self, lon1, lat1, lon2, lat2):
        """Compute distance in meters using haversine formula"""
        from math import radians, sin, cos, sqrt, atan2
        R = 6371000.0
        phi1 = radians(lat1)
        phi2 = radians(lat2)
        dphi = radians(lat2 - lat1)
        dlambda = radians(lon2 - lon1)
        a = sin(dphi / 2) ** 2 + cos(phi1) * cos(phi2) * sin(dlambda / 2) ** 2
        c = 2 * atan2(sqrt(a), sqrt(1 - a))
        return R * c

    def _resample_route(self, points, samples_per_segment=5):
        if len(points) < 2:
            # Generate simple timestamps for single point
            start_time = datetime.now()
            labels = [start_time.strftime('%H:%M:%S')]
            return points, labels
        
        route = np.array(points)
        cumulative = [0.0]
        for i in range(1, len(route)):
            length = self._compute_distance_meters(route[i-1][0], route[i-1][1],
                                                   route[i][0], route[i][1])
            cumulative.append(cumulative[-1] + length)
        total_length = cumulative[-1]
        num_samples = max(len(points)*samples_per_segment, len(points))
        if total_length <= 0:
            start_time = datetime.now()
            labels = [start_time.strftime('%H:%M:%S') for _ in range(len(points))]
            return points, labels
        
        # Convert vessel speed from knots to m/s (1 knot = 0.514444 m/s)
        vessel_speed_ms = self.vessel_speed_knots * 0.514444
        
        sample_distances = np.linspace(0.0, total_length, num_samples)
        resampled = []
        labels = []
        start_time = datetime.now()
        
        logger.info(f"Resampling route: {len(points)} waypoints over {total_length:.1f}m at {self.vessel_speed_knots:.1f} knots ({vessel_speed_ms:.2f} m/s)")
        logger.info(f"Total estimated time: {total_length/vessel_speed_ms/60:.1f} minutes, generating {num_samples} samples")
        
        for idx, dist in enumerate(sample_distances):
            seg_index = min(np.searchsorted(cumulative, dist, side='right'), len(route)-1)
            if seg_index == 0:
                resampled.append(route[0])
                time_offset = timedelta(seconds=0)
                labels.append((start_time + time_offset).strftime('%H:%M:%S'))
                continue
            d0 = cumulative[seg_index-1]
            d1 = cumulative[seg_index]
            if d1 == d0:
                t = 0.0
            else:
                t = (dist - d0) / (d1 - d0)
            lon = route[seg_index-1][0] + t * (route[seg_index][0] - route[seg_index-1][0])
            lat = route[seg_index-1][1] + t * (route[seg_index][1] - route[seg_index-1][1])
            resampled.append((lon, lat))
            
            # Calculate timestamp based on distance traveled and vessel speed
            time_elapsed_seconds = dist / vessel_speed_ms
            time_offset = timedelta(seconds=time_elapsed_seconds)
            timestamp = start_time + time_offset
            labels.append(timestamp.strftime('%H:%M:%S'))
        
        return resampled, labels
    
    def on_sound_speed_source_changed(self, source):
        """Show/hide controls based on sound speed source"""
        # Show/hide CTD profile selector
        is_ctd = (source == "From CTD Profile")
        self.ctd_profile_combo.setVisible(is_ctd)
        
        # Show/hide manual input
        is_manual = (source == "Manual")
        self.manual_sound_speed_spinbox.setVisible(is_manual)
        
        # Update display
        if is_ctd:
            profile_date = self.ctd_profile_combo.currentText()
            vessel_depth = self.vessel_depth_spinbox.value()
            sound_speed = self.get_sound_speed_at_depth(vessel_depth)
            self.status_text.append(f"Sound speed at {vessel_depth}m: {sound_speed:.1f} m/s from CTD profile {profile_date}")
    
    def get_sound_speed_at_depth(self, depth):
        """Get sound speed at specific depth based on selected source"""
        source = self.sound_speed_source_combo.currentText()
        
        if source == "From CTD Profile":
            profile_date = self.ctd_profile_combo.currentText()
            profile = sound_speed_profiles[profile_date]
            sound_speed = np.interp(depth, profile['depths'], profile['sound_speeds'])
            return sound_speed
        else:
            # Manual sound speed
            return self.manual_sound_speed_spinbox.value()
        
