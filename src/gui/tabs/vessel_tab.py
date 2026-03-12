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
                             QPushButton, QFrame, QListWidget, QListWidgetItem, 
                             QMessageBox, QInputDialog)
from PyQt6.QtCore import pyqtSignal, Qt
from PyQt6.QtGui import QPainter, QPen, QBrush, QColor


class VesselRouteMap(FigureCanvas):
    """Interactive map for vessel route planning with geographical overlay"""
    route_point_added = pyqtSignal(float, float)
    
    def __init__(self):
        self.figure = Figure(figsize=(16, 14))
        super().__init__(self.figure)
       
        self.tracks = []
        self.active_track_index = 0
        self.next_track_id = 1  
        
        self.track_colors = ['red', 'blue', 'green', 'orange', 'purple', 
                            'cyan', 'magenta', 'yellow', 'lime', 'pink']
        
        self.add_track()
        
        self.setup_map()
        self.setup_interactivity()
        
    def add_track(self):
        """Add a new track"""
        track_id = self.next_track_id
        color = self.track_colors[(track_id - 1) % len(self.track_colors)]
        
        new_track = {
            'id': track_id,
            'name': f'Vessel {track_id}',
            'route_points': [],
            'color': color,
            'speed_knots': 10.0,
            'elevation': -10.0,
            'enabled': True
        }
        self.tracks.append(new_track)
        self.next_track_id += 1
        
        if self.active_track_index is None:
            self.active_track_index = 0
            
        return track_id
    
    def remove_track(self, index):
        """remove track by id"""
        if len(self.tracks) <= 1:
            logger.info("Cannot remove last track")
            return False
        
        del self.tracks[index]
        
        if self.active_track_index >= len(self.tracks):
            self.active_track_index = len(self.tracks) - 1
            
        return True
    
    def get_active_track(self):
        """get the currently active track"""
        if self.active_track_index is not None and self.active_track_index < len(self.tracks):
            return self.tracks[self.active_track_index]
        return None
    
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
            
           
        
        # Add grid overlay
        self.add_grid_overlay()
        
        # Add station markers
        # self.add_station_markers()  # Commented out for now
        
        
        self.ax.set_title("Vessel Route Planning - Click to Add Waypoints")
        self.ax.set_xlabel("Longitude (degrees)")
        self.ax.set_ylabel("Latitude (degrees)")
        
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
        """Set up mouse interaction for route planning"""
        self.mpl_connect('button_press_event', self.on_click)
        
    def on_click(self, event):
        """Handle mouse clicks to add route points"""
        try:
            if event.inaxes != self.ax:
                return
                
            if event.button == 1:  # Left click
                active_track = self.get_active_track()
                if active_track:
                    active_track['route_points'].append((event.xdata, event.ydata))
                    logger.info(f"Added point to track {active_track['name']}: ({event.xdata:.3f}, {event.ydata:.3f})")
                    self.update_route_display()
                    self.route_point_added.emit(event.xdata, event.ydata)
                else:
                    logger.error("No active track found!")
        except Exception as e:
            logger.error(f"Error in on_click: {e}")
            import traceback
            traceback.print_exc()
                
    def add_route_point(self, x, y):
        """Add a route point to active track and update the display"""
        active_track = self.get_active_track()
        if active_track:
            active_track['route_points'].append((x, y))
            self.update_route_display()
            self.route_point_added.emit(x, y)
            logger.info(f"Route point {len(active_track['route_points'])} added at [{x:.3f}, {y:.3f}]")
        
    def update_route_display(self):
        """Update the route display"""
        for ele in self.ax.lines + self.ax.collections:
            if hasattr(ele, '_route_line') or hasattr(ele, '_route_points'):
                ele.remove()
        
        for text in self.ax.texts[:]:
            if hasattr(text, '_route_waypoint_label'):
                text.remove()
        
        for i, track in enumerate(self.tracks):
            if not track['enabled']:
                continue
            
            route_points = track['route_points']
            if len(route_points) == 0:
                continue
            
            color = track['color']
            is_active = (i == self.active_track_index)
            
            points = np.array(route_points)
            x_coords = points[:, 0]
            y_coords = points[:, 1]
            
            
            linewidth = 3 if is_active else 2
            alpha = 0.9 if is_active else 0.5
            
            if len(points) > 1:
                route_line = self.ax.plot(x_coords, y_coords, '-', 
                                          color=color, linewidth=linewidth,
                                          alpha=alpha, label=track['name'])[0]
                route_line._route_line = True
                
            waypoints = self.ax.scatter(x_coords, y_coords,
                                        c=color, s=100 if is_active else 70,
                                        marker='o', 
                                        edgecolors='black',
                                        linewidth=2,
                                        alpha=alpha, zorder=5)
            waypoints._route_points = True
            
            if is_active:
                for j, (x, y) in enumerate(route_points):
                    text = self.ax.text(x + 0.005, y + 0.005, str(j + 1),
                                        fontsize=10, weight='bold',
                                        color='white', ha='left', va='bottom',
                                        bbox=dict(boxstyle='circle,pad=0.2',
                                                facecolor=color, alpha=0.8))
                    text._route_waypoint_label = True
        
        # Add legend if multiple tracks visible
        if len([t for t in self.tracks if t['enabled'] and len(t['route_points']) > 0]) > 1:
            self.ax.legend(loc='upper right', fontsize=8, framealpha=0.9)
        
        self.draw()
        
    def clear_route(self):
        """Clear all route points from active track"""
        active_track = self.get_active_track()
        if active_track:
            active_track['route_points'].clear()
            self.update_route_display()
            # Emit signal to notify other components
            self.route_point_added.emit(0, 0)  # Special signal to indicate clearing
        
    def get_route_points(self):
        """Get current route points from active track"""
        active_track = self.get_active_track()
        if active_track:
            return active_track['route_points'].copy()
        return []
    
    def set_route_points(self, points):
        """Set route points for active track from external data"""
        active_track = self.get_active_track()
        if active_track:
            active_track['route_points'] = points.copy()
            self.update_route_display()


class VesselTab(QWidget):
    """Vessel setup tab with properties and route drawing"""
    
    # Signals
    vessel_updated = pyqtSignal(dict)  # Emits vessel data when updated
    
    def __init__(self):
        super().__init__()
        self.init_ui()
        
    def init_ui(self):
        """Initialize the vessel tab UI"""
        # Main horizontal layout
        main_layout = QHBoxLayout(self)
        main_layout.setSpacing(15)
        
        # Left side - Controls column
        left_column = QVBoxLayout()
        left_column.setSpacing(15)
        
        # Vessel properties
        vessel_group = QGroupBox("Vessel Properties")
        vessel_layout = QGridLayout(vessel_group)
        vessel_layout.setColumnStretch(0, 0)
        vessel_layout.setColumnStretch(1, 1)
        
        vessel_layout.addWidget(QLabel("Vessel Name:"), 0, 0)
        self.vessel_name_edit = QLineEdit()
        self.vessel_name_edit.setPlaceholderText("Enter vessel name...")
        vessel_layout.addWidget(self.vessel_name_edit, 0, 1)
        
        vessel_layout.addWidget(QLabel("Vessel Type:"), 1, 0)
        self.vessel_type_combo = QComboBox()
        self.vessel_type_combo.addItems([
            "Cruise Ship", "Tour Boat", "Research Vessel", "Fishing Boat", "Custom"
        ])
        vessel_layout.addWidget(self.vessel_type_combo, 1, 1)
        
        vessel_layout.addWidget(QLabel("Speed (knots):"), 2, 0)
        self.speed_spinbox = QDoubleSpinBox()
        self.speed_spinbox.setRange(0.1, 50.0)
        self.speed_spinbox.setValue(10.0)
        self.speed_spinbox.setSuffix(" kn")
        vessel_layout.addWidget(self.speed_spinbox, 2, 1)
        
        vessel_layout.addWidget(QLabel("Route Length:"), 3, 0)
        self.length_label = QLabel("No route")
        self.length_label.setStyleSheet("font-weight: bold; color: black; font-size: 12pt;")
        vessel_layout.addWidget(self.length_label, 3, 1)
        
        vessel_layout.addWidget(QLabel("Elevation (m):"), 4, 0)
        self.depth_spinbox = QDoubleSpinBox()
        self.depth_spinbox.setRange(-1000.0, 100.0)
        self.depth_spinbox.setValue(-10.0)
        self.depth_spinbox.setSuffix(" m")
        self.depth_spinbox.setToolTip("Negative = below sea level")
        vessel_layout.addWidget(self.depth_spinbox, 4, 1)
        
        vessel_layout.addWidget(QLabel("Frequency (Hz):"), 5, 0)
        self.frequency_spinbox = QDoubleSpinBox()
        self.frequency_spinbox.setRange(10.0, 10000.0)
        self.frequency_spinbox.setValue(1000.0)
        self.frequency_spinbox.setSuffix(" Hz")
        vessel_layout.addWidget(self.frequency_spinbox, 5, 1)
        
        left_column.addWidget(vessel_group)
        left_column.addStretch()  # Push controls to top
        
        # Add left column to main layout (1/3 of width)
        main_layout.addLayout(left_column, 1)
        
        # Right side - Route drawing map (bigger)
        route_group = QGroupBox("Vessel Route Planning")
        route_layout = QVBoxLayout(route_group)
        
        # Map canvas with geographical overlay
        self.map_canvas = VesselRouteMap()
        route_layout.addWidget(self.map_canvas)
        
        # Route controls
        route_controls = QHBoxLayout()
        self.clear_route_btn = QPushButton("Clear Route")
        self.clear_route_btn.setStyleSheet("""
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
        
        self.export_route_btn = QPushButton("Export Route")
        self.export_route_btn.setStyleSheet("""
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
        
        route_controls.addWidget(self.clear_route_btn)
        route_controls.addWidget(self.export_route_btn)
        route_controls.addStretch()
        
        # Route info
        self.route_info_label = QLabel("Click on the map to add waypoints")
        self.route_info_label.setStyleSheet("font-weight: bold; color: #006699;")
        route_controls.addWidget(self.route_info_label)
        
        route_layout.addLayout(route_controls)
        
        # Add route group to main layout (2/3 of width - bigger map)
        main_layout.addWidget(route_group, 2)
        
        # Connect signals
        self.clear_route_btn.clicked.connect(self.map_canvas.clear_route)
        self.export_route_btn.clicked.connect(self.export_route)
        self.map_canvas.route_point_added.connect(self.on_route_point_added)
        
        # Connect parameter changes
        self.speed_spinbox.valueChanged.connect(self.on_parameter_changed)
        self.depth_spinbox.valueChanged.connect(self.on_parameter_changed)
        self.frequency_spinbox.valueChanged.connect(self.on_parameter_changed)

        track_group = QGroupBox("Vessel Track Manager")
        track_layout = QVBoxLayout(track_group)
        
        # Track list widget
        self.track_list = QListWidget()
        self.track_list.setMaximumHeight(150)
        self.track_list.setSelectionMode(QListWidget.SelectionMode.SingleSelection)
        self.track_list.itemSelectionChanged.connect(self.on_track_selection_changed)
        self.track_list.itemChanged.connect(self.on_track_item_changed)
        track_layout.addWidget(QLabel("Vessel Tracks:"))
        track_layout.addWidget(self.track_list)
        
        # Buttons for track management
        track_buttons = QHBoxLayout()
        
        self.add_track_btn = QPushButton("➕ Add Track")
        self.add_track_btn.setStyleSheet("""
            QPushButton {
                background-color: #28a745;
                color: white;
                border: none;
                border-radius: 4px;
                padding: 6px 12px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #34ce57;
            }
        """)
        self.add_track_btn.clicked.connect(self.add_new_track)
        
        self.remove_track_btn = QPushButton("🗑️ Remove Track")
        self.remove_track_btn.setStyleSheet("""
            QPushButton {
                background-color: #dc3545;
                color: white;
                border: none;
                border-radius: 4px;
                padding: 6px 12px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #e65563;
            }
        """)
        self.remove_track_btn.clicked.connect(self.remove_current_track)
        
        self.rename_track_btn = QPushButton("✏️ Rename")
        self.rename_track_btn.setStyleSheet("""
            QPushButton {
                background-color: #007bff;
                color: white;
                border: none;
                border-radius: 4px;
                padding: 6px 12px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #0056b3;
            }
        """)
        self.rename_track_btn.clicked.connect(self.rename_current_track)
        
        track_buttons.addWidget(self.add_track_btn)
        track_buttons.addWidget(self.remove_track_btn)
        track_buttons.addWidget(self.rename_track_btn)
        track_layout.addLayout(track_buttons)
        
        # Track-specific properties
        track_props = QGridLayout()
        
        track_props.addWidget(QLabel("Track Speed (kn):"), 0, 0)
        self.track_speed_spinbox = QDoubleSpinBox()
        self.track_speed_spinbox.setRange(0.1, 50.0)
        self.track_speed_spinbox.setValue(10.0)
        self.track_speed_spinbox.setSuffix(" kn")
        self.track_speed_spinbox.valueChanged.connect(self.on_track_property_changed)
        track_props.addWidget(self.track_speed_spinbox, 0, 1)
        
        track_props.addWidget(QLabel("Track Elevation (m):"), 1, 0)
        self.track_elevation_spinbox = QDoubleSpinBox()
        self.track_elevation_spinbox.setRange(-1000.0, 100.0)
        self.track_elevation_spinbox.setValue(-10.0)
        self.track_elevation_spinbox.setSuffix(" m")
        self.track_elevation_spinbox.valueChanged.connect(self.on_track_property_changed)
        track_props.addWidget(self.track_elevation_spinbox, 1, 1)
        
        track_layout.addLayout(track_props)
        
        left_column.addWidget(track_group)
        
        # Initialize track list display
        self.refresh_track_list()
        
        # Emit initial vessel update to sync with other tabs
        # Use QTimer to ensure this happens after all widgets are fully initialized
        from PyQt6.QtCore import QTimer
        QTimer.singleShot(100, self.emit_vessel_update)
            
            
            
    def refresh_track_list(self):
        """Refresh the track list to show all tracks"""
        self.track_list.clear()
        
        for i, track in enumerate(self.map_canvas.tracks):
            
            item_text = f"● {track['name']} ({len(track['route_points'])} points)"
            item = QListWidgetItem(item_text)
            
            color = QColor(track['color'])
            item.setForeground(color)
            
            if i == self.map_canvas.active_track_index:
                font = item.font()
                font.setBold(True)
                item.setFont(font)
                
            item.setFlags(item.flags() | Qt.ItemFlag.ItemIsUserCheckable)
            item.setCheckState(Qt.CheckState.Checked if track['enabled'] else Qt.CheckState.Unchecked)
            
            self.track_list.addItem(item)
            
        if self.map_canvas.active_track_index is not None:
            self.track_list.setCurrentRow(self.map_canvas.active_track_index)
            
    def add_new_track(self):
        """Add a new vessel"""
        track_id = self.map_canvas.add_track()
        self.refresh_track_list()
        
        self.track_list.setCurrentRow(len(self.map_canvas.tracks) - 1)
        logger.info(f"Added new track: Vessel {track_id}")
        
        # Emit update so environment tab knows about all tracks
        self.emit_vessel_update()
        
    def remove_current_track(self):
        """Remove the current track"""
        index = self.track_list.currentRow()
        if index < 0:
            return
        
        if len(self.map_canvas.tracks) <= 1:
            QMessageBox.warning(self, "cant remove",
                                "must have at least one track")
            return
        
        track_name = self.map_canvas.tracks[index]['name']
        
        reply = QMessageBox.question(self, "Remove track",
                                     f"Remove {track_name}?",
                                     QMessageBox.StandardButton.Yes |
                                     QMessageBox.StandardButton.No)
        
        if reply == QMessageBox.StandardButton.Yes:
            self.map_canvas.remove_track(index)
            self.refresh_track_list()
            self.map_canvas.update_route_display()
            logger.info(f"Removed track: {track_name}")
            
            # Emit update so environment tab knows about all tracks
            self.emit_vessel_update()
            
    def rename_current_track(self):
        """Rename current track"""
        index = self.track_list.currentRow()
        if index < 0:
            return
        
        from PyQt6.QtWidgets import QInputDialog
    
        current_name = self.map_canvas.tracks[index]['name']
        new_name, ok = QInputDialog.getText(self, 'Rename Track',
                                        'Enter new name:',
                                        text=current_name)
        
        if ok and new_name:
            self.map_canvas.tracks[index]['name'] = new_name
            self.refresh_track_list()
            logger.info(f"Renamed track: {current_name} -> {new_name}")
            
            # Emit update so environment tab knows about the rename
            self.emit_vessel_update()
            
    def on_track_selection_changed(self):
        """Handle track selection changes"""
        index = self.track_list.currentRow()
        if index >= 0:
            self.map_canvas.active_track_index = index
            self.map_canvas.update_route_display()
            self.load_track_properties()
    
    def on_track_item_changed(self, item):
        """Handle track item changes (like checkbox toggling)"""
        index = self.track_list.row(item)
        if 0 <= index < len(self.map_canvas.tracks):
            # Update the track's enabled status based on checkbox
            is_checked = item.checkState() == Qt.CheckState.Checked
            self.map_canvas.tracks[index]['enabled'] = is_checked
            
            # Update the display
            self.map_canvas.update_route_display()
            
            # Emit update so environment tab knows about the change
            self.emit_vessel_update()
            
            logger.info(f"Track '{self.map_canvas.tracks[index]['name']}' {'enabled' if is_checked else 'disabled'}")
        
    def load_track_properties(self):
        """Load the properties of the active track"""
        track = self.map_canvas.get_active_track()
        if track:
            self.track_speed_spinbox.blockSignals(True)
            self.track_elevation_spinbox.blockSignals(True)
            
            self.track_speed_spinbox.setValue(track['speed_knots'])
            self.track_elevation_spinbox.setValue(track['elevation'])
            
            self.track_speed_spinbox.blockSignals(False)
            self.track_elevation_spinbox.blockSignals(False)
            
    def on_track_property_changed(self):
        """Handle track property changes"""
        track = self.map_canvas.get_active_track()
        if track:
            track['speed_knots'] = self.track_speed_spinbox.value()
            track['elevation'] = self.track_elevation_spinbox.value()
            
            # Emit update so environment tab knows about property changes
            self.emit_vessel_update()

    def on_route_point_added(self, x, y):
        """Handle route point addition"""
        route_points = self.map_canvas.get_route_points()
        
        # Calculate total route distance
        if len(route_points) >= 2:
            total_distance = self._calculate_route_distance(route_points)
            self.route_info_label.setText(f"Route points: {len(route_points)}")
            # Update vessel properties length field
            self.length_label.setText(f"{total_distance:.0f} m ({total_distance/1000:.2f} km)")
        elif len(route_points) == 1:
            self.route_info_label.setText(f"Route points: {len(route_points)}")
            self.length_label.setText("1 waypoint")
        else:
            self.route_info_label.setText("Click on the map to add waypoints")
            self.length_label.setText("No route")
        
        # Emit vessel update with current data
        self.emit_vessel_update()
    
    
    def get_all_tracks_data(self):
        """Get all tracks data for export"""
        return [{
            'name': track['name'],
            'route_points': track['route_points'].copy(),
            'speed_knots': track['speed_knots'],
            'elevation': track['elevation'],
            'color': track['color'],
            'enabled': track['enabled']
    } for track in self.map_canvas.tracks]
    
    def get_enabled_tracks(self):
        """Get all enabled tracks"""
        return [t for t in self.tracks if t['emnabled']]
    
    def export_tracks_data(self):
        """Export tracks for simulation"""
        return [{
            'name': track['name'],
            'route_points': track['route_points'].copy(),
            'speed_knots': track['elevation'], 
            'color': track['color']    
        } for track in self.tracks if track['enabled']]
    
    def _calculate_route_distance(self, points):
        """Calculate total distance along the route using Haversine formula"""
        from math import radians, sin, cos, sqrt, atan2
        
        if len(points) < 2:
            return 0.0
        
        total_distance = 0.0
        R = 6371000.0  # Earth radius in meters
        
        for i in range(1, len(points)):
            lon1, lat1 = points[i-1]
            lon2, lat2 = points[i]
            
            phi1 = radians(lat1)
            phi2 = radians(lat2)
            dphi = radians(lat2 - lat1)
            dlambda = radians(lon2 - lon1)
            
            a = sin(dphi / 2) ** 2 + cos(phi1) * cos(phi2) * sin(dlambda / 2) ** 2
            c = 2 * atan2(sqrt(a), sqrt(1 - a))
            distance = R * c
            
            total_distance += distance
        
        return total_distance
        
    def on_parameter_changed(self):
        """Handle parameter changes"""
        self.emit_vessel_update()
        
    def emit_vessel_update(self):
        """Emit vessel update signal with current data"""
        vessel_data = {
            'name': self.vessel_name_edit.text(),
            'type': self.vessel_type_combo.currentText(),
            'speed': self.speed_spinbox.value(),
            'depth': self.depth_spinbox.value(),
            'frequency': self.frequency_spinbox.value(),
            'route_points': self.map_canvas.get_route_points(),  # Active track only (legacy)
            'tracks': self.get_all_tracks_data()  # NEW: All tracks
        }
        self.vessel_updated.emit(vessel_data)
        
    def export_route(self):
        """Export route data"""
        route_points = self.map_canvas.get_route_points()
        if route_points:
            logger.info(f"Exporting route with {len(route_points)} waypoints:")
            for i, (x, y) in enumerate(route_points):
                logger.info(f"  Waypoint {i+1}: ({x:.2f}, {y:.2f})")
        else:
            logger.info("No route points to export")
            
        
    def update_vessel_data(self, data):
        """Update vessel fields from external data"""
        if 'name' in data:
            self.vessel_name_edit.setText(data['name'])
        if 'type' in data:
            self.vessel_type_combo.setCurrentText(data['type'])
        if 'speed' in data:
            self.speed_spinbox.setValue(data['speed'])
        if 'depth' in data:
            self.depth_spinbox.setValue(data['depth'])
        if 'frequency' in data:
            self.frequency_spinbox.setValue(data['frequency'])
        if 'route_points' in data:
            self.map_canvas.set_route_points(data['route_points'])
            route_points = data['route_points']
            if len(route_points) >= 2:
                total_distance = self._calculate_route_distance(route_points)
                self.route_info_label.setText(f"Route points: {len(route_points)}")
                self.length_label.setText(f"{total_distance:.0f} m ({total_distance/1000:.2f} km)")
            elif len(route_points) == 1:
                self.route_info_label.setText(f"Route points: {len(route_points)}")
                self.length_label.setText("1 waypoint")
            else:
                self.route_info_label.setText("Click on the map to add waypoints")
                self.length_label.setText("No route")

    def get_vessel_config(self):
        """Return vessel configuration for scenario saving"""
        return {
            'name': self.vessel_name_edit.text(),
            'type': self.vessel_type_combo.currentText(),
            'speed': self.speed_spinbox.value(),
            'depth': self.depth_spinbox.value(),
            'frequency': self.frequency_spinbox.value(),
            'route_points': self.map_canvas.get_route_points()
        }
