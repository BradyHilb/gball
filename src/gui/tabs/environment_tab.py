import numpy as np
from src.utils.logger import setup_logger
from src.data.sound_speed_profiles import sound_speed_profiles

logger = setup_logger(__name__)

import matplotlib.pyplot as plt
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
from matplotlib.image import imread
import os
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, 
                             QGroupBox, QLabel, QLineEdit, QComboBox, QDoubleSpinBox, 
                             QPushButton, QFrame)
from PyQt6.QtCore import pyqtSignal, Qt
from PyQt6.QtGui import QPainter, QPen, QBrush, QColor


class SensorMapCanvas(FigureCanvas):
    """Interactive map for sensor placement with geographical overlay"""
    sensor_placed = pyqtSignal(float, float)
    
    def __init__(self):
        self.figure = Figure(figsize=(16, 14))
        super().__init__(self.figure)
        self.sensors = []
        self.vessel_tracks = []  # Store all vessel tracks
        self.setup_map()
        self.setup_interactivity()
        
    def setup_map(self):
        """Set up the geographical map with NCEI DEM overlay"""
        self.ax = self.figure.add_subplot(111)
        
        # Load the NCEI DEM image from desktop
        desktop_path = os.path.expanduser("~/Desktop")
        image_path = os.path.join(desktop_path, "NCEI_DEM_NEW.png")
        
        # Check if image exists, if not use a fallback
        if os.path.exists(image_path):
            try:
                # Load the actual NCEI DEM image
                img = imread(image_path)
                # Display the image with proper extent (coordinates from the image description)
                # Latitude: 58.4 to 59.1, Longitude: -137 to -135.8
                self.ax.imshow(img, extent=[-137, -135.8, 58.4, 59.1], aspect='equal')
                self.ax.set_xlim(-137, -135.8)
                self.ax.set_ylim(58.4, 59.1)
                logger.info(f"Loaded NCEI DEM image from {image_path}")
            except Exception as e:
                logger.info(f"Error loading image: {e}")
                self._create_fallback_map()

        
        # Add grid overlay
        self.add_grid_overlay()
        
        # Add station markers
        # self.add_station_markers()  # Commented out for now
        
        # Add geographical labels
        
        self.ax.set_title("Sensor Placement - Click to Add Acoustic Sensors (Colored lines show vessel routes)")
        self.ax.set_xlabel("Longitude (degrees)")
        self.ax.set_ylabel("Latitude (degrees)")
        
        # Display vessel tracks if available
        self.update_vessel_tracks_display()
        
        self.draw()
        
    def add_grid_overlay(self):
        """Add grid overlay on top of the map"""
        # Fine grid for longitude (X-axis: -137 to -135.8)
        for i in np.arange(-137, -135.8, 0.1):
            self.ax.axvline(x=i, color='white', linewidth=0.5, alpha=0.6)
        
        # Fine grid for latitude (Y-axis: 58.4 to 59.1)
        for i in np.arange(58.4, 59.1, 0.05):
            self.ax.axhline(y=i, color='white', linewidth=0.5, alpha=0.6)
        
        # Major grid lines
        for i in np.arange(-137, -135.8, 0.2):
            self.ax.axvline(x=i, color='white', linewidth=1, alpha=0.8)
        for i in np.arange(58.4, 59.1, 0.1):
            self.ax.axhline(y=i, color='white', linewidth=1, alpha=0.8)
            
        # Coordinate labels
        for i in np.arange(-137, -135.8, 0.2):
            self.ax.text(i, 58.38, f'{i:.1f}°', ha='center', va='top', color='white', 
                       fontsize=8, weight='bold')
        for i in np.arange(58.4, 59.1, 0.1):
            self.ax.text(-136.95, i, f'{i:.1f}°', ha='right', va='center', color='white', 
                       fontsize=8, weight='bold')
    
    # def add_station_markers(self):
    #     """Add markers for all sound speed profile stations"""
    #     for station_key, station_data in sound_speed_profiles.items():
    #         lon = station_data['lon']
    #         lat = station_data['lat']
    #         station_num = station_data['station']
    #         
    #         # Plot marker for station
    #         self.ax.plot(lon, lat, 'o', color='yellow', markersize=8, 
    #                     markeredgecolor='black', markeredgewidth=1.5, 
    #                     zorder=10, label=f'Station {station_num}' if station_num == '0' else '')
    #         
    #         # Add station label
    #         self.ax.text(lon, lat, f'  {station_num}', fontsize=8, weight='bold',
    #                     color='white', ha='left', va='center',
    #                     bbox=dict(boxstyle='round,pad=0.2', facecolor='blue', 
    #                              edgecolor='white', alpha=0.8))
    #     
    #     # Add legend for stations (only once)
    #     self.ax.plot([], [], 'o', color='yellow', markersize=8, 
    #                 markeredgecolor='black', markeredgewidth=1.5, 
    #                 label='CTD Stations')
    
    def setup_interactivity(self):
        """Set up mouse interaction for sensor placement"""
        self.mpl_connect('button_press_event', self.on_click)
        
    def on_click(self, event):
        """Handle mouse clicks to add sensors"""
        if event.inaxes != self.ax:
            return
            
        if event.button == 1:  # Left click
            x, y = event.xdata, event.ydata
            if x is not None and y is not None:
                self.add_sensor(x, y)
                
    def add_sensor(self, x, y):
        """Add a sensor and update the display"""
        # Check if position is already occupied (within 0.01 degrees for the new coordinate system)
        for sx, sy in self.sensors:
            if abs(sx - x) < 0.01 and abs(sy - y) < 0.01:
                logger.info(f"Sensor already exists near ({x:.3f}, {y:.3f})")
                return
                
        self.sensors.append((x, y))
        self.update_sensor_display()
        self.sensor_placed.emit(x, y)
        logger.info(f"Sensor {len(self.sensors)} placed at [{x:.3f}, {y:.3f}]")
        
    def update_sensor_display(self):
        """Update the sensor display on the map"""
        # Clear previous sensor elements
        for collection in self.ax.collections:
            if hasattr(collection, '_sensors'):
                collection.remove()
        # Clear sensor text labels
        for text in self.ax.texts:
            if hasattr(text, '_sensor_label'):
                text.remove()
        
        if not self.sensors:
            # If no sensors, just redraw and return
            self.draw()
            return
                
        # Convert to arrays
        points = np.array(self.sensors)
        x_coords = points[:, 0]
        y_coords = points[:, 1]
        
        # Draw sensors
        if len(points) > 0:
            sensors = self.ax.scatter(x_coords, y_coords, c='lime', s=150, 
                                    marker='^', edgecolors='darkgreen', linewidth=2, 
                                    alpha=0.9, zorder=5)
            sensors._sensors = True
            
            # Add sensor numbers
            for i, (x, y) in enumerate(self.sensors):
                text = self.ax.text(x + 0.005, y + 0.005, str(i + 1), fontsize=10, 
                           weight='bold', color='white', ha='left', va='bottom',
                           bbox=dict(boxstyle='circle,pad=0.2', facecolor='lime', alpha=0.8))
                text._sensor_label = True
        
        self.draw()
        
    def clear_sensors(self):
        """Clear all sensors"""
        self.sensors.clear()
        self.update_sensor_display()
        
    def get_sensors(self):
        """Get current sensor positions"""
        return self.sensors.copy()
    
    def set_sensors(self, sensors):
        """Set sensors from external configuration"""
        self.sensors = sensors.copy()
        self.update_sensor_display()
        
    def update_vessel_tracks(self, tracks):
        """Update all vessel tracks"""
        self.vessel_tracks = tracks.copy() if tracks else []
        self.update_vessel_tracks_display()
        
    def update_vessel_route(self, route_points):
        """Update the vessel route points (legacy single-track support)"""
        if route_points:
            tracks = [{
                'name': 'Vessel 1',
                'route_points': route_points.copy(),
                'color': 'red',
                'enabled': True
            }]
            self.update_vessel_tracks(tracks)
        else:
            self.update_vessel_tracks([])
        
    def update_vessel_tracks_display(self):
        """Update the vessel tracks display on the map"""
        # Clear previous route elements
        for line in self.ax.lines:
            if hasattr(line, '_vessel_route_line'):
                line.remove()
        for collection in self.ax.collections:
            if hasattr(collection, '_vessel_route_points'):
                collection.remove()
        # Clear waypoint text labels
        for text in self.ax.texts:
            if hasattr(text, '_vessel_waypoint_label'):
                text.remove()
        
        if not self.vessel_tracks:
            # If no tracks, just redraw and return
            self.draw()
            return
        
        # Draw each enabled track
        for track in self.vessel_tracks:
            if not track.get('enabled', True):
                continue
                
            route_points = track.get('route_points', [])
            if not route_points:
                continue
                
            color = track.get('color', 'red')
            name = track.get('name', 'Vessel')
            
            points = np.array(route_points)
            x_coords = points[:, 0]
            y_coords = points[:, 1]
            
            # Draw vessel route line
            if len(points) > 1:
                route_line = self.ax.plot(x_coords, y_coords, '--', 
                                        color=color, linewidth=3, 
                                        alpha=0.7, label=name)[0]
                route_line._vessel_route_line = True
                
            # Draw vessel waypoints
            if len(points) > 0:
                waypoints = self.ax.scatter(x_coords, y_coords, 
                                          c=color, s=100, 
                                          marker='s', edgecolors='black', 
                                          linewidth=2, alpha=0.8, zorder=4)
                waypoints._vessel_route_points = True
                
                # Add waypoint numbers
                for i, (x, y) in enumerate(route_points):
                    text = self.ax.text(x + 0.005, y + 0.005, f'{i+1}', 
                               fontsize=8, weight='bold', color='white', 
                               ha='left', va='bottom',
                               bbox=dict(boxstyle='round,pad=0.2', 
                                       facecolor=color, alpha=0.8))
                    text._vessel_waypoint_label = True
        
        # Add legend if tracks exist
        if self.vessel_tracks:
            self.ax.legend(loc='upper right', fontsize=8, framealpha=0.9)
        
        self.draw()
        
    def update_vessel_route_display(self):
        """Legacy method - redirects to update_vessel_tracks_display"""
        self.update_vessel_tracks_display()


class EnvironmentTab(QWidget):
    """Environment setup tab with conditions and sensor placement"""
    
    # Signals
    environment_updated = pyqtSignal(dict)  # Emits environment data when updated
    
    def __init__(self):
        super().__init__()
        self.sensor_count = 0
        self.vessel_tracks = []  # Store all vessel tracks
        self.init_ui()
        
    def init_ui(self):
        """Initialize the environment tab UI"""
        # Main horizontal layout
        main_layout = QHBoxLayout(self)
        main_layout.setSpacing(15)
        
        # Left side - Controls column
        left_column = QVBoxLayout()
        left_column.setSpacing(15)
        
        # Environmental conditions
        conditions_group = QGroupBox("Environmental Conditions")
        conditions_layout = QGridLayout(conditions_group)
        conditions_layout.setColumnStretch(0, 0)
        conditions_layout.setColumnStretch(1, 1)
        
        conditions_layout.addWidget(QLabel("Season:"), 0, 0)
        self.season_combo = QComboBox()
        self.season_combo.addItems(["Spring", "Summer", "Fall", "Winter"])
        conditions_layout.addWidget(self.season_combo, 0, 1)
        
        conditions_layout.addWidget(QLabel("Water Temperature (°C):"), 1, 0)
        self.water_temp_spinbox = QDoubleSpinBox()
        self.water_temp_spinbox.setRange(-2.0, 30.0)
        self.water_temp_spinbox.setValue(10.0)
        self.water_temp_spinbox.setSuffix(" °C")
        conditions_layout.addWidget(self.water_temp_spinbox, 1, 1)
        
        conditions_layout.addWidget(QLabel("Ambient Noise (dB):"), 2, 0)
        self.ambient_noise_spinbox = QDoubleSpinBox()
        self.ambient_noise_spinbox.setRange(0.0, 200.0)
        self.ambient_noise_spinbox.setValue(85.0)
        self.ambient_noise_spinbox.setSuffix(" dB")
        conditions_layout.addWidget(self.ambient_noise_spinbox, 2, 1)
        
        left_column.addWidget(conditions_group)
        
        # Acoustic Parameters
        acoustic_group = QGroupBox("Acoustic Parameters")
        acoustic_layout = QGridLayout(acoustic_group)
        acoustic_layout.setColumnStretch(0, 0)
        acoustic_layout.setColumnStretch(1, 1)
        
        acoustic_layout.addWidget(QLabel("Receiver Elevation (m):"), 0, 0)
        self.receiver_depth_spinbox = QDoubleSpinBox()
        self.receiver_depth_spinbox.setRange(-1000.0, 100.0)
        self.receiver_depth_spinbox.setValue(-10.0)
        self.receiver_depth_spinbox.setSuffix(" m")
        self.receiver_depth_spinbox.setToolTip("Negative = below sea level")
        acoustic_layout.addWidget(self.receiver_depth_spinbox, 0, 1)
        
        acoustic_layout.addWidget(QLabel("Horizontal Range (m):"), 1, 0)
        self.horizontal_range_spinbox = QDoubleSpinBox()
        self.horizontal_range_spinbox.setRange(10.0, 10000.0)
        self.horizontal_range_spinbox.setValue(1000.0)
        self.horizontal_range_spinbox.setSuffix(" m")
        acoustic_layout.addWidget(self.horizontal_range_spinbox, 1, 1)
        
        acoustic_layout.addWidget(QLabel("Sound Speed Source:"), 2, 0)
        self.sound_speed_source_combo = QComboBox()
        self.sound_speed_source_combo.addItems(["From Ship Data", "Manual Input"])
        acoustic_layout.addWidget(self.sound_speed_source_combo, 2, 1)
        
        acoustic_layout.addWidget(QLabel("Manual Sound Speed (m/s):"), 3, 0)
        self.manual_sound_speed_spinbox = QDoubleSpinBox()
        self.manual_sound_speed_spinbox.setRange(1400.0, 1600.0)
        self.manual_sound_speed_spinbox.setValue(1500.0)
        self.manual_sound_speed_spinbox.setSuffix(" m/s")
        acoustic_layout.addWidget(self.manual_sound_speed_spinbox, 3, 1)
        
        left_column.addWidget(acoustic_group)
        left_column.addStretch()  # Push controls to top
        
        # Add left column to main layout (1/3 of width)
        main_layout.addLayout(left_column, 1)
        
        # Right side - Sensor placement map
        sensor_group = QGroupBox("Acoustic Sensor Placement (Horizontal Location)")
        sensor_group.setToolTip("Sensors define the horizontal (lat/lon) receiver positions.\nElevation is set in Simulation tab.")
        sensor_layout = QVBoxLayout(sensor_group)
        
        # Sensor map canvas with geographical overlay
        self.sensor_canvas = SensorMapCanvas()
        sensor_layout.addWidget(self.sensor_canvas)
        
        # Sensor controls
        sensor_controls = QHBoxLayout()
        self.clear_sensors_btn = QPushButton("Clear All Sensors")
        self.clear_sensors_btn.setStyleSheet("""
            QPushButton {
                background-color: #DC143C;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 8px 16px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #FF6347;
            }
        """)
        
        self.export_sensors_btn = QPushButton("Export Sensors")
        self.export_sensors_btn.setStyleSheet("""
            QPushButton {
                background-color: #006699;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 8px 16px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #0099CC;
            }
        """)
        
        
        sensor_controls.addWidget(self.clear_sensors_btn)
        sensor_controls.addWidget(self.export_sensors_btn)
        sensor_controls.addStretch()
        
        # Sensor count label
        self.sensor_count_label = QLabel("Sensors placed: 0")
        self.sensor_count_label.setStyleSheet("font-weight: bold; color: #006699;")
        self.sensor_count_label.setToolTip("Multi-source spectrogram uses FIRST sensor only")
        sensor_controls.addWidget(self.sensor_count_label)
        
        sensor_layout.addLayout(sensor_controls)
        
        # Add sensor group to main layout (2/3 of width - bigger map)
        main_layout.addWidget(sensor_group, 2)
        
        # Connect signals
        self.clear_sensors_btn.clicked.connect(self.clear_all_sensors)
        self.export_sensors_btn.clicked.connect(self.export_sensors)
        self.sensor_canvas.sensor_placed.connect(self.on_sensor_placed)
        
    def on_sensor_placed(self, x, y):
        """Handle sensor placement"""
        self.sensor_count += 1
        self.sensor_count_label.setText(f"Sensors placed: {self.sensor_count}")
        
        # Emit environment update
        env_data = {
            'season': self.season_combo.currentText(),
            'water_temp': self.water_temp_spinbox.value(),
            'ambient_noise': self.ambient_noise_spinbox.value(),
            'sensor_count': self.sensor_count,
            'receiver_depth': self.receiver_depth_spinbox.value(),
            'horizontal_range': self.horizontal_range_spinbox.value(),
            'sound_speed_source': self.sound_speed_source_combo.currentText(),
            'manual_sound_speed': self.manual_sound_speed_spinbox.value(),
            'sensors': self.sensor_canvas.get_sensors()
        }
        self.environment_updated.emit(env_data)
        
    def clear_all_sensors(self):
        """Clear all sensors"""
        self.sensor_canvas.clear_sensors()
        self.sensor_count = 0
        self.sensor_count_label.setText("Sensors placed: 0")
        env_data = {
            'season': self.season_combo.currentText(),
            'water_temp': self.water_temp_spinbox.value(),
            'ambient_noise': self.ambient_noise_spinbox.value(),
            'sensor_count': self.sensor_count,
            'receiver_depth': self.receiver_depth_spinbox.value(),
            'horizontal_range': self.horizontal_range_spinbox.value(),
            'sound_speed_source': self.sound_speed_source_combo.currentText(),
            'manual_sound_speed': self.manual_sound_speed_spinbox.value(),
            'sensors': self.sensor_canvas.get_sensors()
        }
        self.environment_updated.emit(env_data)
        
        
    def export_sensors(self):
        """Export sensor data"""
        sensors = self.sensor_canvas.get_sensors()
        if sensors:
            logger.info(f"Exporting {len(sensors)} sensors:")
            for i, (x, y) in enumerate(sensors):
                logger.info(f"  Sensor {i+1}: ({x:.2f}, {y:.2f})")
        else:
            logger.info("No sensors to export")
        
    def update_environment_data(self, data):
        """Update environment fields from external data"""
        if 'season' in data:
            self.season_combo.setCurrentText(data['season'])
        if 'water_temp' in data:
            self.water_temp_spinbox.setValue(data['water_temp'])
        if 'ambient_noise' in data:
            self.ambient_noise_spinbox.setValue(data['ambient_noise'])
        if 'receiver_depth' in data:
            self.receiver_depth_spinbox.setValue(data['receiver_depth'])
        if 'horizontal_range' in data:
            self.horizontal_range_spinbox.setValue(data['horizontal_range'])
        if 'sound_speed_source' in data:
            self.sound_speed_source_combo.setCurrentText(data['sound_speed_source'])
        if 'manual_sound_speed' in data:
            self.manual_sound_speed_spinbox.setValue(data['manual_sound_speed'])
        if 'sensors' in data:
            self.sensor_canvas.set_sensors(data['sensors'])
            self.sensor_count = len(data['sensors'])
            self.sensor_count_label.setText(f"Sensors placed: {self.sensor_count}")
            
    def update_vessel_tracks(self, tracks):
        """Update all vessel tracks for sensor placement reference"""
        self.vessel_tracks = tracks.copy() if tracks else []
        self.sensor_canvas.update_vessel_tracks(tracks)
        logger.info(f"Environment tab received {len(tracks)} vessel tracks")
            
    def update_vessel_route(self, route_points):
        """Update the vessel route for sensor placement reference (legacy single-track support)"""
        if route_points:
            tracks = [{
                'name': 'Vessel 1',
                'route_points': route_points.copy(),
                'color': 'red',
                'enabled': True
            }]
            self.update_vessel_tracks(tracks)
        else:
            self.update_vessel_tracks([])
        logger.info(f"Environment tab received vessel route with {len(route_points)} waypoints")
        
    def clear_vessel_route(self):
        """Clear the vessel route display"""
        self.vessel_tracks = []
        if hasattr(self.sensor_canvas, 'vessel_tracks'):
            self.sensor_canvas.vessel_tracks = []
        self.sensor_canvas.update_vessel_tracks_display()
        logger.info("Environment tab cleared vessel routes")

    def get_environment_config(self):
        """Return environment configuration for scenario saving"""
        return {
            'season': self.season_combo.currentText(),
            'water_temp': self.water_temp_spinbox.value(),
            'ambient_noise': self.ambient_noise_spinbox.value(),
            'receiver_depth': self.receiver_depth_spinbox.value(),
            'horizontal_range': self.horizontal_range_spinbox.value(),
            'sound_speed_source': self.sound_speed_source_combo.currentText(),
            'manual_sound_speed': self.manual_sound_speed_spinbox.value(),
            'sensors': self.sensor_canvas.get_sensors(),
            'vessel_tracks': getattr(self.sensor_canvas, 'vessel_tracks', []).copy()
        }

    def apply_environment_config(self, config: dict):
        """Apply environment configuration from scenario file"""
        if not config:
            return
        self.update_environment_data(config)
        if 'vessel_tracks' in config:
            self.update_vessel_tracks(config['vessel_tracks'])
        elif 'vessel_route' in config:
            # Legacy support for old configs
            self.update_vessel_route(config['vessel_route'])
