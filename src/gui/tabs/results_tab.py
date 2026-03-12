from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout,
                             QGroupBox, QLabel, QPushButton, QTextEdit, QTableWidget, 
                             QTableWidgetItem, QHeaderView, QFileDialog, QComboBox)
from PyQt6.QtCore import Qt
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
import numpy as np
from datetime import datetime

from src.utils.logger import setup_logger
from src.utils.export_utils import export_simulation_to_env

logger = setup_logger(__name__)


class ResultsTab(QWidget):
    """Results display tab with simulation outputs and analysis"""
    
    def __init__(self):
        super().__init__()
        self.simulation_inputs = {}
        self.simulation_results = {}
        self.multi_receiver_data = None  # Store multi-receiver spectrogram results
        self.receiver_models_data = None  # Store multi-receiver Lloyd's Mirror models
        self.multi_track_data = None  # Store multi-track results
        self.current_track = None  # Currently selected track name
        self.init_ui()
    def init_ui(self):
        """Initialize the results tab UI"""
        # Main horizontal layout
        main_layout = QHBoxLayout(self)
        main_layout.setSpacing(15)
        
        # Left side - Map and visualization display
        viz_group = QGroupBox("Acoustic Propagation Visualization")
        viz_layout = QVBoxLayout(viz_group)
        
        # View selector controls - Row 1
        view_controls = QHBoxLayout()
        
        view_controls.addWidget(QLabel("View Mode:"))
        self.view_mode_combo = QComboBox()
        self.view_mode_combo.addItems([
            "Individual Receiver",
            "Combined Heatmap (All Receivers)",
            "Aggregate Statistics",
            "All Tracks Combined"
        ])
        self.view_mode_combo.setMinimumWidth(200)
        self.view_mode_combo.currentTextChanged.connect(self.on_view_mode_changed)
        view_controls.addWidget(self.view_mode_combo)
        
        view_controls.addWidget(QLabel("Track:"))
        self.track_selector = QComboBox()
        self.track_selector.setMinimumWidth(120)
        self.track_selector.addItem("All Tracks")
        self.track_selector.currentTextChanged.connect(self.on_track_changed)
        self.track_selector.setToolTip("Select vessel track to view")
        view_controls.addWidget(self.track_selector)
        
        view_controls.addWidget(QLabel("Receiver:"))
        self.receiver_selector = QComboBox()
        self.receiver_selector.setMinimumWidth(120)
        self.receiver_selector.currentTextChanged.connect(self.on_receiver_changed)
        view_controls.addWidget(self.receiver_selector)
        
        # Hidden frequency selector (kept for internal use but not displayed)
        self.frequency_selector = QComboBox()
        self.frequency_selector.setVisible(False)
        
        view_controls.addStretch()
        viz_layout.addLayout(view_controls)
        
        # Matplotlib canvas for propagation visualization
        self.figure = Figure(figsize=(8, 6))
        self.canvas = FigureCanvas(self.figure)
        self.ax = self.figure.add_subplot(111)
        
        # Initial placeholder text
        self.ax.text(0.5, 0.5, 'Run propagation model to see visualization', 
                    ha='center', va='center', fontsize=12, color='gray')
        self.ax.set_xlim(0, 1)
        self.ax.set_ylim(0, 1)
        self.ax.axis('off')
        
        viz_layout.addWidget(self.canvas)
        main_layout.addWidget(viz_group, 2)  # Takes 2/3 of the space
        
        # Right side - Data column
        right_column = QVBoxLayout()
        right_column.setSpacing(15)
        
        # Propagation Results Section
        propagation_group = QGroupBox("Propagation Results")
        propagation_layout = QVBoxLayout(propagation_group)
        
        self.propagation_results = QTextEdit()
        self.propagation_results.setReadOnly(True)
        self.propagation_results.setMinimumHeight(200)
        self.propagation_results.setMaximumHeight(300)
        self.propagation_results.setPlaceholderText("Propagation results will appear here...")
        self.propagation_results.setStyleSheet("""
            QTextEdit {
                font-family: 'Courier New', monospace;
                font-size: 11pt;
                background-color: #f8f9fa;
                border: 1px solid #dee2e6;
                border-radius: 4px;
                padding: 8px;
            }
        """)
        propagation_layout.addWidget(QLabel("Propagation Loss Results:"))
        propagation_layout.addWidget(self.propagation_results)
        
        right_column.addWidget(propagation_group)
        
        # Results summary
        summary_group = QGroupBox("Simulation Results Summary")
        summary_layout = QVBoxLayout(summary_group)
        
        self.results_text = QTextEdit()
        self.results_text.setMaximumHeight(120)
        self.results_text.setStyleSheet("""
            QTextEdit {
                border: 2px solid #6495ED;
                border-radius: 6px;
                background-color: #F0F8FF;
                font-family: monospace;
                font-size: 10pt;
            }
        """)
        self.results_text.setPlainText("No simulation results available yet.\nRun a simulation to see results here.")
        summary_layout.addWidget(self.results_text)
        
        right_column.addWidget(summary_group)
        
        # Data table
        data_group = QGroupBox("Acoustic Data")
        data_layout = QVBoxLayout(data_group)
        
        self.data_table = QTableWidget(0, 3)
        self.data_table.setHorizontalHeaderLabels(["Sensor ID", "Max SPL (dB)", "Frequency (Hz)"])
        self.data_table.setStyleSheet("""
            QTableWidget {
                border: 2px solid #6495ED;
                border-radius: 6px;
                background-color: white;
                gridline-color: #B0C4DE;
                font-size: 9pt;
            }
            QHeaderView::section {
                background-color: #006699;
                color: white;
                padding: 6px;
                border: 1px solid #6495ED;
                font-weight: bold;
                font-size: 9pt;
            }
        """)
        
        # Set table properties
        header = self.data_table.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.data_table.setAlternatingRowColors(True)
        
        data_layout.addWidget(self.data_table)
        right_column.addWidget(data_group)
        
        # Clear results
        clear_group = QGroupBox("Results Management")
        clear_layout = QVBoxLayout(clear_group)
        
        self.clear_results_btn = QPushButton("Clear All Results")
        self.clear_results_btn.setStyleSheet("""
            QPushButton {
                background-color: #666666;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 8px 16px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #888888;
            }
        """)
        
        self.export_env_btn = QPushButton("Export to .env File")
        self.export_env_btn.setStyleSheet("""
            QPushButton {
                background-color: #28a745;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 8px 16px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #34ce57;
            }
        """)
        
        clear_layout.addWidget(self.clear_results_btn)
        clear_layout.addWidget(self.export_env_btn)
        right_column.addWidget(clear_group)
        
        # Add right column to main layout
        main_layout.addLayout(right_column, 1)  # Takes 1/3 of the space
        
        # Connect signals
        self.clear_results_btn.clicked.connect(self.clear_results)
        self.export_env_btn.clicked.connect(self.export_to_env)
        
    def clear_results(self):
        """Clear all results"""
        self.results_text.setPlainText("Results cleared.")
        self.propagation_results.setPlainText("")
        self.data_table.clearContents()
        self.data_table.setRowCount(0)
        self.data_table.setColumnCount(3)
        self.data_table.setHorizontalHeaderLabels(["Sensor ID", "Max SPL (dB)", "Frequency (Hz)"])
        
        # Clear the visualization plot and colorbar
        self.figure.clear()
        self.ax = self.figure.add_subplot(111)
        self.ax.text(0.5, 0.5, 'Run propagation model to see visualization',
                     ha='center', va='center', fontsize=12, color='gray')
        self.ax.set_xlim(0, 1)
        self.ax.set_ylim(0, 1)
        self.ax.axis('off')
        self.canvas.draw()
        
        logger.info("Results cleared")
        self.simulation_results = {}
        self.simulation_inputs = {}
        
    def update_results(self, results_data):
        """Update results display with new data"""
        if results_data:
            self.results_text.setPlainText(f"Simulation completed successfully!\n\nResults:\n{results_data}")
            logger.info(f"Results updated: {results_data}")
            
    def update_propagation_visualization(self, lloyds_model, sensor_name=None, distance=None):
        """Update the visualization with Lloyd's Mirror results"""
        try:
            if lloyds_model and lloyds_model.pl is not None:
                # Clear entire figure (including colorbars) and recreate axes
                self.figure.clear()
                self.ax = self.figure.add_subplot(111)
                
                # Get propagation loss data
                pl_data = lloyds_model.pl[:, :, 0]  # First frequency
                
                # Log data stats for debugging
                logger.info(f"Lloyd's Mirror data - min: {np.min(pl_data):.2f}, max: {np.max(pl_data):.2f}, "
                           f"range: [{lloyds_model.r.min():.1f}, {lloyds_model.r.max():.1f}]m, "
                           f"depths: {lloyds_model.rd}")
                
                # Build title
                if sensor_name and distance:
                    title_prefix = f"{sensor_name} - Distance: {distance:.1f}m\n"
                else:
                    title_prefix = ""
                
                # Check if we have only one receiver depth
                if len(lloyds_model.rd) == 1:
                    # Plot as 1D line plot for single receiver depth
                    self.ax.plot(lloyds_model.r, pl_data[0, :], 'b-', linewidth=2)
                    self.ax.set_xlabel('Range (m)', fontsize=11)
                    self.ax.set_ylabel('Propagation Loss (dB)', fontsize=11)
                    self.ax.set_title(f'{title_prefix}Lloyd\'s Mirror Propagation Loss\nFrequency: {lloyds_model.f_center_array[0]:.1f} Hz | Receiver Depth: {lloyds_model.rd[0]:.1f} m', 
                                    fontsize=11, fontweight='bold')
                    self.ax.grid(True, alpha=0.3)
                    self.ax.invert_yaxis()  # Higher loss = more negative on plot
                    
                    # Add vertical line at sensor distance if provided
                    if distance and distance <= lloyds_model.r.max():
                        self.ax.axvline(x=distance, color='red', linestyle='--', linewidth=2, 
                                       label=f'Sensor at {distance:.0f}m')
                        self.ax.legend()
                else:
                    # Create 2D propagation loss plot for multiple depths
                    # extent is [left, right, bottom, top]
                    # We want shallow (e.g., -10m) at top, deep (e.g., -30m) at bottom
                    im = self.ax.imshow(pl_data,
                                      extent=[lloyds_model.r.min(), lloyds_model.r.max(),
                                             lloyds_model.rd.min(), lloyds_model.rd.max()],
                                      aspect='auto', cmap='jet')
                    
                    # Add colorbar
                    cbar = self.figure.colorbar(im, ax=self.ax)
                    cbar.set_label('Propagation Loss (dB)', fontsize=10)
                    
                    # Add vertical line at sensor distance if provided
                    if distance and distance <= lloyds_model.r.max():
                        self.ax.axvline(x=distance, color='white', linestyle='--', linewidth=2, 
                                       label=f'Sensor at {distance:.0f}m')
                        self.ax.legend(loc='upper right', facecolor='black', labelcolor='white')
                    
                    # Set labels and title for 2D plot
                    self.ax.set_xlabel('Range (m)', fontsize=11)
                    self.ax.set_ylabel('Receiver Elevation (m)', fontsize=11)
                    self.ax.set_title(f'{title_prefix}Lloyd\'s Mirror Propagation Loss\nFrequency: {lloyds_model.f_center_array[0]:.1f} Hz', 
                                    fontsize=11, fontweight='bold')
                    self.ax.grid(True, alpha=0.3)
                
                # Tight layout for better spacing
                self.figure.tight_layout()
                
                # Refresh the canvas
                self.canvas.draw()
                logger.info("Propagation visualization updated")
                
                self.populate_propagation_table(lloyds_model)
        except Exception as e:
            logger.error(f"Error updating propagation visualization: {e}")
            self.ax.clear()
            self.ax.text(0.5, 0.5, f'Error creating visualization:\n{str(e)}', 
                        ha='center', va='center', fontsize=10, color='red')
            self.ax.set_xlim(0, 1)
            self.ax.set_ylim(0, 1)
            self.ax.axis('off')
            self.canvas.draw()
    
    def populate_propagation_table(self, lloyds_model):
        """Populate the data table with propagation loss values"""
        try:
            if not lloyds_model or lloyds_model.pl is None:
                return
                
            # Clear existing data
            self.data_table.clearContents()
            
            # Set up sampling intervals (to avoid huge tables)
            range_step = max(1, len(lloyds_model.r) // 10)  # Show ~10 columns
            depth_step = max(1, len(lloyds_model.rd) // 10) # Show ~10 rows
            
            # Sample indices
            range_indices = list(range(0, len(lloyds_model.r), range_step))
            depth_indices = list(range(0, len(lloyds_model.rd), depth_step))
            
            # Set table dimensions
            self.data_table.setRowCount(len(depth_indices))
            self.data_table.setColumnCount(len(range_indices))
            
            # Set headers
            col_headers = [f"{lloyds_model.r[i]:.0f}m" for i in range_indices]
            self.data_table.setHorizontalHeaderLabels(col_headers)
            
            row_headers = [f"{lloyds_model.rd[i]:.1f}m" for i in depth_indices ]
            self.data_table.setVerticalHeaderLabels(row_headers)
            
            # Populate cells with propagation loss values
            for row, depth_idx in enumerate(depth_indices):
                for col, range_idx in enumerate(range_indices):
                    pl_value = lloyds_model.pl[depth_idx, range_idx, 0]  # First frequency
                    item = QTableWidgetItem(f"{pl_value:.1f}")
                    item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                    self.data_table.setItem(row, col, item)
            
            # Resize columns to fit content
            self.data_table.resizeColumnsToContents()
            self.data_table.resizeRowsToContents()
            
            logger.info("Propagation loss table populated")
            
        except Exception as e:
            logger.error(f"Error populating propagation table: {e}")
    
    def on_view_mode_changed(self, mode):
        """Handle view mode change"""
        # Enable/disable receiver selector based on mode
        is_individual = (mode == "Individual Receiver")
        self.receiver_selector.setEnabled(is_individual)
        
        # Track selector enabled for most modes except "All Tracks Combined"
        is_all_tracks = (mode == "All Tracks Combined")
        self.track_selector.setEnabled(not is_all_tracks)
        
        # Frequency selector not needed anymore (combined uses all frequencies)
        self.frequency_selector.setEnabled(False)
        
        # Refresh the visualization
        self.refresh_visualization()
    
    def on_track_changed(self, track_name):
        """Handle track selection change"""
        if not track_name:
            return
        
        self.current_track = track_name
        logger.info(f"Track changed to: {track_name}")
        
        if not self.multi_track_data:
            return
        
        track_results = self.multi_track_data.get('track_results', {})
        
        if track_name == "All Tracks":
            # Reset to first track's data for backward compat display
            if track_results:
                first_track = list(track_results.keys())[0]
                track_data = track_results[first_track]
                self._update_receiver_data_from_track(track_data)
        elif track_name in track_results:
            # Switch to specific track's data
            track_data = track_results[track_name]
            self._update_receiver_data_from_track(track_data)
            logger.info(f"Switched to {track_name}: {len(track_data.get('time_labels', []))} time points")
        else:
            logger.warning(f"Track '{track_name}' not found in results")
            return
        
        # Refresh visualization
        self.refresh_visualization()
    
    def _update_receiver_data_from_track(self, track_data):
        """Helper to update multi_receiver_data from a track's data"""
        try:
            receiver_spectrograms = track_data.get('receiver_spectrograms', {})
            first_sensor_name = list(receiver_spectrograms.keys())[0] if receiver_spectrograms else 'Sensor 1'
            first_sensor_data = receiver_spectrograms.get(first_sensor_name, {}).get('data', [])
            
            self.multi_receiver_data = {
                'receiver_spectrograms': receiver_spectrograms,
                'all_spectrograms': track_data.get('all_spectrograms'),
                'aggregate_stats': track_data.get('aggregate_stats', {}),
                'frequencies': self.multi_track_data.get('frequencies', []),
                'time_labels': track_data.get('time_labels', []),
                'num_receivers': self.multi_track_data.get('num_receivers', 0),
                'spectrogram': {
                    'data': first_sensor_data,
                    'frequencies': self.multi_track_data.get('frequencies', []),
                    'time_labels': track_data.get('time_labels', []),
                    'receiver_elevation': self.multi_track_data.get('receiver_elevation_range')
                }
            }
        except Exception as e:
            logger.error(f"Error updating receiver data from track: {e}")
    
    def on_receiver_changed(self, receiver_name):
        """Handle receiver selection change"""
        if not receiver_name:
            return
            
        # Handle Lloyd's Mirror propagation models
        if hasattr(self, 'receiver_models_data') and self.receiver_models_data:
            receiver_models = self.receiver_models_data.get('receiver_models', {})
            if receiver_name in receiver_models:
                model_data = receiver_models[receiver_name]
                logger.info(f"Switching to {receiver_name} at {model_data['distance']:.1f}m")
                self.update_propagation_visualization(model_data['model'], 
                                                      sensor_name=receiver_name,
                                                      distance=model_data['distance'])
                return
        
        # Handle spectrogram view
        if self.view_mode_combo.currentText() == "Individual Receiver":
            self.refresh_visualization()
    
    def on_frequency_changed(self, freq):
        """Handle frequency selection change for heatmap"""
        if self.view_mode_combo.currentText() == "Combined Heatmap (All Receivers)":
            self.refresh_visualization()
    
    def refresh_visualization(self):
        """Refresh the visualization based on current settings"""
        mode = self.view_mode_combo.currentText()
        
        if mode == "All Tracks Combined":
            if self.multi_track_data:
                self.show_all_tracks_combined()
            return
        
        if self.multi_receiver_data is None:
            return
        
        if mode == "Individual Receiver":
            self.show_individual_receiver()
        elif mode == "Combined Heatmap (All Receivers)":
            self.show_combined_heatmap()
        elif mode == "Aggregate Statistics":
            self.show_aggregate_statistics()
    
    def show_individual_receiver(self):
        """Show spectrogram for selected individual receiver"""
        if self.multi_receiver_data is None:
            return
        
        receiver_name = self.receiver_selector.currentText()
        if not receiver_name:
            return
        
        receiver_spectrograms = self.multi_receiver_data.get('receiver_spectrograms', {})
        if receiver_name not in receiver_spectrograms:
            return
        
        receiver_data = receiver_spectrograms[receiver_name]
        data = receiver_data['data']
        position = receiver_data.get('position', (0, 0))
        
        # Get track name if available
        track_name = self.track_selector.currentText() if self.track_selector.currentText() != "All Tracks" else None
        
        # Log data info for debugging
        logger.info(f"{receiver_name} data shape: {data.shape}, min: {np.min(data):.2f}, max: {np.max(data):.2f}, mean: {np.mean(data):.2f}")
        logger.info(f"{receiver_name} position: ({position[0]:.4f}, {position[1]:.4f})")
        
        spectrogram_info = {
            'data': data,
            'frequencies': self.multi_receiver_data.get('frequencies', []),
            'time_labels': self.multi_receiver_data.get('time_labels', []),
            'receiver_elevation': self.multi_receiver_data.get('spectrogram', {}).get('receiver_elevation'),
            'receiver_name': receiver_name,
            'position': position,
            'track_name': track_name
        }
        self.show_spectrogram(spectrogram_info)
    
    def show_combined_heatmap(self):
        """Show combined heatmap - mean across all receivers, time vs frequency like normal spectrogram"""
        if self.multi_receiver_data is None:
            return
        
        try:
            self.figure.clear()
            self.ax = self.figure.add_subplot(111)
            
            all_spectrograms = self.multi_receiver_data.get('all_spectrograms')
            if all_spectrograms is None:
                return
            
            frequencies = np.array(self.multi_receiver_data.get('frequencies', []))
            time_labels = self.multi_receiver_data.get('time_labels', [])
            num_receivers = self.multi_receiver_data.get('num_receivers', 0)
            
            # Log individual receiver stats for debugging
            for i in range(all_spectrograms.shape[0]):
                logger.info(f"Receiver {i+1} in combined: min={np.min(all_spectrograms[i]):.2f}, max={np.max(all_spectrograms[i]):.2f}, mean={np.mean(all_spectrograms[i]):.2f}")
            
            # all_spectrograms shape: (num_sensors, num_time_steps, num_frequencies)
            # Average across all receivers to get combined view
            combined_data = np.mean(all_spectrograms, axis=0)  # Shape: (num_time_steps, num_frequencies)
            logger.info(f"Combined data: min={np.min(combined_data):.2f}, max={np.max(combined_data):.2f}, mean={np.mean(combined_data):.2f}")
            
            n_times = combined_data.shape[0]
            n_freqs = len(frequencies)
            
            # Transpose for display: frequency on y-axis, time on x-axis
            data_transposed = combined_data.T
            
            # Plot like normal spectrogram
            extent = [0, n_times, frequencies.min(), frequencies.max()]
            im = self.ax.imshow(data_transposed, aspect='auto', origin='lower', extent=extent,
                               cmap='viridis', interpolation='bilinear')
            
            # Set labels
            self.ax.set_xlabel('Time', fontsize=12)
            self.ax.set_ylabel('Frequency (Hz)', fontsize=12)
            
            receiver_elevation = self.multi_receiver_data.get('spectrogram', {}).get('receiver_elevation')
            track_name = self.track_selector.currentText() if self.track_selector.currentText() != "All Tracks" else None
            title = f"Combined Spectrogram: Mean Across {num_receivers} Receivers"
            if track_name:
                title = f"{track_name} - {title}"
            if receiver_elevation is not None:
                try:
                    elev = float(receiver_elevation) if isinstance(receiver_elevation, str) else receiver_elevation
                    title += f"\nReceiver Elevation: {elev:.1f} m ({abs(elev):.1f} m depth)"
                except (ValueError, TypeError):
                    title += f"\nReceiver Elevation: {receiver_elevation} m"
            self.ax.set_title(title, fontsize=11, fontweight='bold')
            
            # Set x-axis labels (time)
            if time_labels:
                if len(time_labels) <= 15:
                    x_ticks = np.arange(len(time_labels))
                    self.ax.set_xticks(x_ticks + 0.5)
                    self.ax.set_xticklabels(time_labels, fontsize=9, rotation=45, ha='right')
                else:
                    step = max(len(time_labels) // 10, 1)
                    x_ticks = np.arange(0, len(time_labels), step)
                    self.ax.set_xticks(x_ticks + 0.5)
                    self.ax.set_xticklabels([time_labels[i] for i in x_ticks], fontsize=9, rotation=45, ha='right')
            
            # Colorbar
            cbar = self.figure.colorbar(im, ax=self.ax)
            cbar.set_label('Propagation Loss (dB)', fontsize=11)
            
            self.ax.grid(True, alpha=0.3, linestyle='--', linewidth=0.5)
            self.figure.tight_layout()
            self.canvas.draw()
            
            logger.info(f"Combined heatmap displayed: mean of {num_receivers} receivers, {n_times} time points, {n_freqs} frequencies")
            
        except Exception as e:
            logger.error(f"Error displaying combined heatmap: {e}")
            self.ax.clear()
            self.ax.text(0.5, 0.5, f'Error creating heatmap:\n{str(e)}', 
                        ha='center', va='center', fontsize=10, color='red')
            self.canvas.draw()
    
    def show_aggregate_statistics(self):
        """Show aggregate statistics across all receivers"""
        if self.multi_receiver_data is None:
            return
        
        try:
            self.figure.clear()
            
            aggregate_stats = self.multi_receiver_data.get('aggregate_stats', {})
            frequencies = np.array(self.multi_receiver_data.get('frequencies', []))
            time_labels = self.multi_receiver_data.get('time_labels', [])
            
            if not aggregate_stats:
                return
            
            # Create 2x2 subplot grid
            axes = self.figure.subplots(2, 2)
            
            stats_to_plot = [
                ('mean', 'Mean Propagation Loss', 'viridis'),
                ('min', 'Min Loss (Strongest Signal)', 'plasma'),
                ('max', 'Max Loss (Weakest Signal)', 'inferno'),
                ('std', 'Std Dev (Variability)', 'coolwarm')
            ]
            
            for idx, (stat_key, title, cmap) in enumerate(stats_to_plot):
                ax = axes.flatten()[idx]
                data = aggregate_stats.get(stat_key)
                
                if data is None:
                    continue
                
                # Data shape: (num_time_steps, num_frequencies)
                # Transpose for display: frequency on y-axis, time on x-axis
                data_transposed = data.T
                
                n_times = data.shape[0]
                n_freqs = len(frequencies)
                
                extent = [0, n_times, frequencies.min(), frequencies.max()]
                im = ax.imshow(data_transposed, aspect='auto', origin='lower', 
                              extent=extent, cmap=cmap, interpolation='bilinear')
                
                ax.set_xlabel('Time', fontsize=9)
                ax.set_ylabel('Frequency (Hz)', fontsize=9)
                ax.set_title(title, fontsize=10, fontweight='bold')
                
                # Add actual time labels to x-axis
                if time_labels:
                    # Show a subset of labels to avoid crowding
                    step = max(len(time_labels) // 5, 1)
                    x_ticks = np.arange(0, len(time_labels), step)
                    ax.set_xticks(x_ticks + 0.5)
                    ax.set_xticklabels([time_labels[i] for i in x_ticks], fontsize=7, rotation=45, ha='right')
                
                # Colorbar
                cbar = self.figure.colorbar(im, ax=ax)
                cbar.set_label('dB', fontsize=8)
                
                ax.grid(True, alpha=0.2, linestyle='--')
            
            track_name = self.track_selector.currentText() if self.track_selector.currentText() != "All Tracks" else None
            title = f'Aggregate Statistics Across {self.multi_receiver_data.get("num_receivers", 0)} Receivers'
            if track_name:
                title = f'{track_name} - {title}'
            self.figure.suptitle(title, fontsize=12, fontweight='bold')
            self.figure.tight_layout()
            self.canvas.draw()
            
            logger.info("Aggregate statistics displayed")
            
        except Exception as e:
            logger.error(f"Error displaying aggregate statistics: {e}")
            self.ax = self.figure.add_subplot(111)
            self.ax.text(0.5, 0.5, f'Error creating aggregate view:\n{str(e)}', 
                        ha='center', va='center', fontsize=10, color='red')
            self.canvas.draw()
    
    def show_all_tracks_combined(self):
        """Show combined view of all tracks"""
        if self.multi_track_data is None:
            return
        
        try:
            self.figure.clear()
            
            track_results = self.multi_track_data.get('track_results', {})
            frequencies = np.array(self.multi_track_data.get('frequencies', []))
            combined_stats = self.multi_track_data.get('combined_aggregate_stats', {})
            
            if not track_results:
                return
            
            num_tracks = len(track_results)
            
            # Create subplot layout based on number of tracks
            if num_tracks <= 2:
                rows, cols = 1, 2
            elif num_tracks <= 4:
                rows, cols = 2, 2
            else:
                rows, cols = 2, 3
            
            # Plot each track's mean spectrogram
            for idx, (track_name, track_data) in enumerate(track_results.items()):
                if idx >= rows * cols:
                    break
                    
                ax = self.figure.add_subplot(rows, cols, idx + 1)
                
                # Get mean across all sensors for this track
                all_spectrograms = track_data.get('all_spectrograms')
                if all_spectrograms is None:
                    continue
                
                mean_data = np.mean(all_spectrograms, axis=0)  # Average across sensors
                data_transposed = mean_data.T
                
                time_labels = track_data.get('time_labels', [])
                n_times = mean_data.shape[0]
                
                extent = [0, n_times, frequencies.min(), frequencies.max()]
                im = ax.imshow(data_transposed, aspect='auto', origin='lower',
                              extent=extent, cmap='viridis', interpolation='bilinear')
                
                ax.set_xlabel('Time', fontsize=9)
                ax.set_ylabel('Frequency (Hz)', fontsize=9)
                
                track_color = track_data.get('color', 'black')
                ax.set_title(f"{track_name}\n{track_data.get('speed_knots', 0):.1f} kts", 
                           fontsize=10, fontweight='bold', color=track_color)
                
                # Add time labels
                if time_labels:
                    step = max(len(time_labels) // 4, 1)
                    x_ticks = np.arange(0, len(time_labels), step)
                    ax.set_xticks(x_ticks + 0.5)
                    ax.set_xticklabels([time_labels[i] for i in x_ticks], fontsize=7, rotation=45, ha='right')
                
                cbar = self.figure.colorbar(im, ax=ax)
                cbar.set_label('dB', fontsize=8)
            
            self.figure.suptitle(f'All Tracks Combined View ({num_tracks} tracks)', 
                               fontsize=12, fontweight='bold')
            self.figure.tight_layout()
            self.canvas.draw()
            
            logger.info(f"All tracks combined view displayed: {num_tracks} tracks")
            
        except Exception as e:
            logger.error(f"Error displaying all tracks combined: {e}")
            self.ax = self.figure.add_subplot(111)
            self.ax.text(0.5, 0.5, f'Error creating all tracks view:\n{str(e)}', 
                        ha='center', va='center', fontsize=10, color='red')
            self.canvas.draw()

    def update_propagation_results(self, propagation_data):
        """Update propagation results display with new data"""
        if propagation_data:
            # Check mode
            mode = propagation_data.get('mode', '')
            is_multi_receiver = mode == 'multi_receiver'
            is_multi_receiver_propagation = mode == 'multi_receiver_propagation'
            is_multi_track = mode == 'multi_track'
            
            # Format the propagation results nicely
            results_text = f"Propagation Model Results:\n"
            
            if is_multi_track:
                num_tracks = propagation_data.get('num_tracks', 0)
                num_receivers = propagation_data.get('num_receivers', 0)
                results_text += f"Number of Tracks: {num_tracks}\n"
                results_text += f"Number of Receivers: {num_receivers}\n"
                results_text += f"Receiver Elevation Range: {propagation_data.get('receiver_elevation_range', 'N/A')} m\n"
                results_text += f"Frequency Range: {propagation_data.get('frequency_range', 'N/A')} Hz\n"
                
                # Show per-track summary
                track_results = propagation_data.get('track_results', {})
                for track_name, track_data in track_results.items():
                    track_mean = np.mean(track_data['aggregate_stats']['mean'])
                    results_text += f"\n{track_name}:\n"
                    results_text += f"  Speed: {track_data.get('speed_knots', 'N/A')} knots\n"
                    results_text += f"  Elevation: {track_data.get('elevation', 'N/A')} m\n"
                    results_text += f"  Mean Loss: {track_mean:.2f} dB\n"
                
                # Combined aggregate summary
                combined_stats = propagation_data.get('combined_aggregate_stats')
                if combined_stats is not None and isinstance(combined_stats, dict) and 'mean' in combined_stats:
                    results_text += f"\nCOMBINED (all tracks):\n"
                    results_text += f"  Overall Mean Loss: {np.mean(combined_stats['mean']):.2f} dB\n"
                else:
                    results_text += "\nNote: Tracks have different lengths; combined stats not available.\n"
            else:
                results_text += f"Vessel Elevation: {propagation_data.get('vessel_elevation', 'N/A')} m\n"
                results_text += f"Receiver Elevation Range: {propagation_data.get('receiver_elevation_range', 'N/A')} m\n"
                results_text += f"Range: {propagation_data.get('range_range', 'N/A')} m\n"
                results_text += f"Frequency Range: {propagation_data.get('frequency_range', 'N/A')} Hz\n"
                results_text += f"Sound Speed: {propagation_data.get('sound_speed', 'N/A')} m/s\n"
                
                if is_multi_receiver:
                    num_receivers = propagation_data.get('num_receivers', 0)
                    results_text += f"Number of Receivers: {num_receivers}\n"
                    
                    # Calculate aggregate stats summary
                    aggregate_stats = propagation_data.get('aggregate_stats', {})
                    if 'mean' in aggregate_stats:
                        mean_pl = np.mean(aggregate_stats['mean'])
                        results_text += f"Overall Mean Propagation Loss: {mean_pl:.2f} dB\n"
                    if 'min' in aggregate_stats:
                        min_pl = np.mean(aggregate_stats['min'])
                        results_text += f"Mean Minimum Loss (strongest): {min_pl:.2f} dB\n"
                    if 'max' in aggregate_stats:
                        max_pl = np.mean(aggregate_stats['max'])
                        results_text += f"Mean Maximum Loss (weakest): {max_pl:.2f} dB\n"
                elif is_multi_receiver_propagation:
                    num_receivers = propagation_data.get('num_receivers', 0)
                    results_text += f"Number of Receivers: {num_receivers}\n"
                    
                    # Show per-receiver distances
                    receiver_models = propagation_data.get('receiver_models', {})
                    for name, data in receiver_models.items():
                        results_text += f"  {name}: {data['distance']:.1f}m from vessel\n"
                else:
                    pl_value = propagation_data.get('propagation_loss', 'N/A')
                    if isinstance(pl_value, (int, float, np.number)):
                        results_text += f"Average Propagation Loss: {pl_value:.2f} dB\n"
                    else:
                        results_text += f"Average Propagation Loss: {pl_value}\n"
            
            results_text += "=" * 50
            
            self.propagation_results.setPlainText(results_text)
            logger.info(f"Propagation results updated")
            
            # Store the results and inputs for export
            self.simulation_results = propagation_data.copy()
            if 'inputs' in propagation_data:
                self.simulation_inputs = propagation_data['inputs'].copy()
            
            # Handle multi-track data
            if is_multi_track:
                self.multi_track_data = propagation_data.copy()
                self.multi_receiver_data = propagation_data.copy()  # For backward compat
                self.receiver_models_data = None
                
                # Populate track selector
                self.track_selector.blockSignals(True)
                self.track_selector.clear()
                self.track_selector.addItem("All Tracks")
                track_names = propagation_data.get('track_names', [])
                for track_name in track_names:
                    self.track_selector.addItem(track_name)
                # Select first individual track by default if available
                if track_names:
                    self.track_selector.setCurrentIndex(1)  # First track after "All Tracks"
                self.track_selector.blockSignals(False)
                
                # Populate receiver selector from first track
                self.receiver_selector.blockSignals(True)
                self.receiver_selector.clear()
                receiver_spectrograms = propagation_data.get('receiver_spectrograms', {})
                for receiver_name in receiver_spectrograms.keys():
                    self.receiver_selector.addItem(receiver_name)
                self.receiver_selector.blockSignals(False)
                
                # Populate frequency selector
                self.frequency_selector.blockSignals(True)
                self.frequency_selector.clear()
                frequencies = propagation_data.get('frequencies', [])
                for idx, freq in enumerate(frequencies):
                    self.frequency_selector.addItem(f"{idx}: {freq:.1f} Hz")
                self.frequency_selector.blockSignals(False)
                
                # Set up data for the first track
                if track_names:
                    first_track = track_names[0]
                    track_results = propagation_data.get('track_results', {})
                    if first_track in track_results:
                        self._update_receiver_data_from_track(track_results[first_track])
                        self.current_track = first_track
                
                # Show the visualization
                self.refresh_visualization()
            
            # Handle multi-receiver spectrogram data
            elif is_multi_receiver:
                self.multi_receiver_data = propagation_data.copy()
                self.multi_track_data = None
                self.receiver_models_data = None
                
                # Clear track selector
                self.track_selector.blockSignals(True)
                self.track_selector.clear()
                self.track_selector.addItem("All Tracks")
                self.track_selector.blockSignals(False)
                
                # Populate receiver selector
                self.receiver_selector.blockSignals(True)
                self.receiver_selector.clear()
                receiver_spectrograms = propagation_data.get('receiver_spectrograms', {})
                for receiver_name in receiver_spectrograms.keys():
                    self.receiver_selector.addItem(receiver_name)
                self.receiver_selector.blockSignals(False)
                
                # Populate frequency selector
                self.frequency_selector.blockSignals(True)
                self.frequency_selector.clear()
                frequencies = propagation_data.get('frequencies', [])
                for idx, freq in enumerate(frequencies):
                    self.frequency_selector.addItem(f"{idx}: {freq:.1f} Hz")
                self.frequency_selector.blockSignals(False)
                
                # Show the visualization based on current mode
                self.refresh_visualization()
            
            # Handle multi-receiver Lloyd's Mirror propagation data
            elif is_multi_receiver_propagation:
                self.multi_receiver_data = None
                self.receiver_models_data = propagation_data.copy()
                
                # Populate receiver selector for Lloyd's Mirror models
                self.receiver_selector.blockSignals(True)
                self.receiver_selector.clear()
                receiver_models = propagation_data.get('receiver_models', {})
                for receiver_name in receiver_models.keys():
                    self.receiver_selector.addItem(receiver_name)
                self.receiver_selector.blockSignals(False)
                
                # Enable receiver selector
                self.receiver_selector.setEnabled(True)
                
                # Show first receiver's model
                if receiver_models:
                    first_sensor = list(receiver_models.keys())[0]
                    model_data = receiver_models[first_sensor]
                    self.update_propagation_visualization(model_data['model'],
                                                         sensor_name=first_sensor,
                                                         distance=model_data['distance'])
                
            # Show spectrogram if provided (single receiver or backward compat)
            elif 'spectrogram' in propagation_data:
                self.multi_receiver_data = None
                self.receiver_models_data = None
                spec_data = propagation_data['spectrogram'].get('data')
                if spec_data is not None:
                    mean_val = np.mean(spec_data)
                    results_text += f"\nMulti-source mean propagation loss: {mean_val:.2f} dB\n"
                    self.propagation_results.setPlainText(results_text)
                self.show_spectrogram(propagation_data['spectrogram'])
            # Update visualization if model is available
            elif 'model' in propagation_data:
                self.multi_receiver_data = None
                self.receiver_models_data = None
                self.update_propagation_visualization(propagation_data['model'])
    
    def export_to_env(self):
        """Export simulation inputs and results to .env file"""
        if not self.simulation_results:
            logger.warning("No results to export")
            return
        
        filename, _ = QFileDialog.getSaveFileName(
            self,
            "Export Simulation to .env File",
            f"simulation_{datetime.now().strftime('%Y%m%d_%H%M%S')}.env",
            "Environment Files (*.env)"
        )
        
        if filename:
            try:
                export_simulation_to_env(self.simulation_inputs, self.simulation_results, filename)
                logger.info(f"Simulation exported to .env: {filename}")
            except Exception as e:
                logger.error(f"Error exporting to .env: {e}")
    
    def set_simulation_inputs(self, inputs: dict):
        """Store simulation input parameters for export"""
        self.simulation_inputs = inputs.copy()
        
    def show_spectrogram(self, spectrogram_info: dict):
        """Display spectrogram of RL (Received Level) with time on x-axis"""
        try:
            data = np.array(spectrogram_info.get('data', []))
            if data.size == 0:
                logger.warning("Spectrogram data is empty")
                return
            
            frequencies = np.array(spectrogram_info.get('frequencies', []))
            time_labels = spectrogram_info.get('time_labels', [])
            
            self.figure.clear()
            self.ax = self.figure.add_subplot(111)
            
            # Data is shape (time, frequency), transpose for display
            n_times = data.shape[0]
            n_freqs = len(frequencies)
            
            # Transpose data so time is on x-axis, frequency on y-axis
            data_transposed = data.T
            
            # Use imshow with transposed data
            # extent: [left, right, bottom, top] = [time_start, time_end, freq_min, freq_max]
            extent = [0, n_times, frequencies.min(), frequencies.max()]
            im = self.ax.imshow(data_transposed, aspect='auto', origin='lower', extent=extent,
                               cmap='viridis', interpolation='bilinear')
            
            # Set labels with time on x-axis, frequency on y-axis
            self.ax.set_xlabel('Time', fontsize=12)
            self.ax.set_ylabel('Frequency (Hz)', fontsize=12)
            
            # Build title with receiver info
            receiver_name = spectrogram_info.get('receiver_name', None)
            position = spectrogram_info.get('position', None)
            receiver_elevation = spectrogram_info.get('receiver_elevation', None)
            track_name = spectrogram_info.get('track_name', None)
            
            if receiver_name:
                title = f"{receiver_name}: Propagation Loss over Time and Frequency"
                if track_name:
                    title = f"{track_name} - {title}"
                if position:
                    title += f"\nLocation: ({position[0]:.4f}°, {position[1]:.4f}°)"
            else:
                title = "RL Spectrogram: Propagation Loss over Time and Frequency"
            
            if receiver_elevation is not None:
                try:
                    elev = float(receiver_elevation) if isinstance(receiver_elevation, str) else receiver_elevation
                    title += f"\nReceiver Elevation: {elev:.1f} m ({abs(elev):.1f} m depth)"
                except (ValueError, TypeError):
                    title += f"\nReceiver Elevation: {receiver_elevation} m"
            self.ax.set_title(title, fontsize=11, fontweight='bold')
            
            # Configure x-axis to show timestamps
            if time_labels:
                if len(time_labels) <= 15:
                    # Show all labels if there aren't too many
                    x_ticks = np.arange(len(time_labels))
                    self.ax.set_xticks(x_ticks + 0.5)  # Center labels in cells
                    self.ax.set_xticklabels(time_labels, fontsize=9, rotation=45, ha='right')
                else:
                    # Subsample for readability
                    step = max(len(time_labels) // 10, 1)
                    x_ticks = np.arange(0, len(time_labels), step)
                    self.ax.set_xticks(x_ticks + 0.5)
                    self.ax.set_xticklabels([time_labels[i] for i in x_ticks], fontsize=9, rotation=45, ha='right')
            
            # Add colorbar
            cbar = self.figure.colorbar(im, ax=self.ax)
            cbar.set_label('Propagation Loss (dB)', fontsize=11)
            
            # Add grid for better readability
            self.ax.grid(True, alpha=0.3, linestyle='--', linewidth=0.5)
            
            self.figure.tight_layout()
            self.canvas.draw()
            
            logger.info(f"Spectrogram displayed: {n_times} time points, {n_freqs} frequencies" + 
                       (f" for {receiver_name}" if receiver_name else ""))
            
        except Exception as e:
            logger.error(f"Error displaying spectrogram: {e}")
            self.ax.clear()
            self.ax.text(0.5, 0.5, f'Error creating spectrogram:\n{str(e)}', 
                        ha='center', va='center', fontsize=10, color='red')
            self.ax.set_xlim(0, 1)
            self.ax.set_ylim(0, 1)
            self.ax.axis('off')
            self.canvas.draw()
            