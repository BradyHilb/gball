"""
Main window for GBA5 acoustic simulation application with tabbed interface.
"""

from PyQt6.QtWidgets import QMainWindow, QWidget, QVBoxLayout, QLabel, QTabWidget, QFileDialog, QMessageBox
from PyQt6.QtCore import Qt

from .tabs import ScenarioTab, VesselTab, EnvironmentTab, SimulationTab, ResultsTab
from src.utils.logger import setup_logger
from src.utils.scenario_config import build_scenario_config, save_scenario_config, load_scenario_config

logger = setup_logger(__name__)


class MainWindow(QMainWindow):
    """Main application window with tabbed interface"""
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle("GBA5 Acoustic Simulation Tool")
        self.setGeometry(100, 100, 1200, 800)
        
        self.init_ui()
        self.setup_connections()
        
    def init_ui(self):
        """Initialize the main window UI"""
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Main layout
        main_layout = QVBoxLayout(central_widget)
        main_layout.setSpacing(15)
        main_layout.setContentsMargins(15, 15, 15, 15)
        
        # Title
        title_label = QLabel(" GBA5 Underwater Acoustic Propagation Tool")
        title_label.setProperty("class", "title")
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(title_label)
        
        # Create tab widget
        self.tab_widget = QTabWidget()
        self.tab_widget.setStyleSheet("""
            QTabWidget::pane {
                border: 1px solid #6495ED;
                background-color: white;
            }
            QTabBar::tab {
                background-color: white;
                border: 1px solid #6495ED;
                padding: 10px 20px;
                margin-right: 2px;
                color: black;
                font-weight: bold;
                font-size: 11pt;
            }
            QTabBar::tab:selected {
                background-color: #006699;
                color: white;
            }
            QTabBar::tab:hover {
                background-color: #87CEEB;
                color: black;
            }
        """)
        
        # Create tabs
        self.create_tabs()
        main_layout.addWidget(self.tab_widget)
        
    def create_tabs(self):
        """Create and add all tabs to the tab widget"""
        # Scenario tab
        self.scenario_tab = ScenarioTab()
        self.tab_widget.addTab(self.scenario_tab, "Scenario")
        
        # Vessel tab
        self.vessel_tab = VesselTab()
        self.tab_widget.addTab(self.vessel_tab, "Vessel")
        
        # Environment tab
        self.environment_tab = EnvironmentTab()
        self.tab_widget.addTab(self.environment_tab, "Environment")
        
        # Simulation tab
        self.simulation_tab = SimulationTab()
        self.tab_widget.addTab(self.simulation_tab, "Simulation")
        
        # Results tab
        self.results_tab = ResultsTab()
        self.tab_widget.addTab(self.results_tab, "Results")
        
    def setup_connections(self):
        """Connect signals between tabs and components"""
        # Scenario to other tabs connections
        self.scenario_tab.scenario_loaded.connect(self.on_scenario_loaded)
        self.scenario_tab.save_config_requested.connect(self.save_scenario_config)
        self.scenario_tab.load_config_requested.connect(self.load_scenario_config)
        
        # Vessel tab connections
        self.vessel_tab.vessel_updated.connect(self.on_vessel_updated)
        
        # Environment tab connections
        self.environment_tab.environment_updated.connect(self.on_environment_updated)
        
        # Simulation tab connections
        self.simulation_tab.propagation_computed.connect(self.on_propagation_computed)
        
        
    def on_scenario_loaded(self, scenario_name):
        """Handle scenario loaded signal"""
        logger.info(f"Scenario loaded: {scenario_name}")
        
    def on_vessel_updated(self, vessel_data):
        """Handle vessel update signal"""
        logger.info(f"Vessel updated: {vessel_data}")
        
        # Pass all vessel tracks to environment tab
        if 'tracks' in vessel_data:
            self.environment_tab.update_vessel_tracks(vessel_data['tracks'])
        elif 'route_points' in vessel_data:
            # Legacy support for single route
            if vessel_data['route_points']:
                self.environment_tab.update_vessel_route(vessel_data['route_points'])
            else:
                self.environment_tab.update_vessel_tracks([])

        # Update simulation tab with full vessel data (including speed and route)
        self.simulation_tab.set_vessel_data(vessel_data)
        
    def on_environment_updated(self, env_data):
        """Handle environment update signal"""
        logger.info(f"Environment updated: {env_data}")
        sensors = env_data.get('sensors', [])
        if sensors is not None:
            self.simulation_tab.set_sensor_positions(sensors)
        
        
    def on_propagation_computed(self, results):
        """Handle propagation computation results"""
        logger.info(f"Propagation computed: {results}")
        
        # Update results tab with detailed propagation results
        self.results_tab.update_propagation_results(results)
        if 'inputs' in results:
            self.results_tab.set_simulation_inputs(results['inputs'])

    def gather_scenario_data(self):
        """Collect configuration data from all tabs"""
        scenario = self.scenario_tab.get_scenario_data()
        vessel = self.vessel_tab.get_vessel_config()
        environment = self.environment_tab.get_environment_config()
        simulation = self.simulation_tab.get_simulation_config()
        return scenario, vessel, environment, simulation

    def save_scenario_config(self):
        """Save current scenario configuration to file"""
        filename, _ = QFileDialog.getSaveFileName(
            self,
            "Save Scenario Configuration",
            "scenario_config.json",
            "Scenario Config (*.json)"
        )
        if not filename:
            return
        try:
            scenario, vessel, env, sim = self.gather_scenario_data()
            config = build_scenario_config(scenario, vessel, env, sim)
            save_scenario_config(filename, config)
            QMessageBox.information(self, "Scenario Saved", f"Scenario configuration saved to:\n{filename}")
            logger.info(f"Scenario configuration saved: {filename}")
        except Exception as e:
            QMessageBox.critical(self, "Save Error", f"Failed to save scenario:\n{e}")
            logger.error(f"Error saving scenario configuration: {e}")

    def load_scenario_config(self):
        """Load scenario configuration from file"""
        filename, _ = QFileDialog.getOpenFileName(
            self,
            "Load Scenario Configuration",
            "",
            "Scenario Config (*.json)"
        )
        if not filename:
            return
        try:
            config = load_scenario_config(filename)
            scenario = config.get('scenario', {})
            vessel = config.get('vessel', {})
            environment = config.get('environment', {})
            simulation = config.get('simulation', {})

            self.scenario_tab.set_scenario_data(scenario)
            self.vessel_tab.update_vessel_data(vessel)
            self.environment_tab.apply_environment_config(environment)
            self.simulation_tab.apply_simulation_config(simulation)

            # Ensure downstream components are updated
            self.environment_tab.update_environment_data(environment)
            self.simulation_tab.set_sensor_positions(environment.get('sensors', []))
            self.vessel_tab.emit_vessel_update()
            self.results_tab.clear_results()

            QMessageBox.information(self, "Scenario Loaded", f"Scenario configuration loaded from:\n{filename}")
            logger.info(f"Scenario configuration loaded: {filename}")
        except Exception as e:
            QMessageBox.critical(self, "Load Error", f"Failed to load scenario:\n{e}")
            logger.error(f"Error loading scenario configuration: {e}")
        