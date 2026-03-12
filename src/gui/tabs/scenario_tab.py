from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, 
                             QGroupBox, QLabel, QLineEdit, QPushButton)
from PyQt6.QtCore import pyqtSignal


class ScenarioTab(QWidget):
    """Scenario setup tab with basic scenario information"""
    
    # Signals
    scenario_loaded = pyqtSignal(str)  # Emits scenario name when loaded
    save_config_requested = pyqtSignal()
    load_config_requested = pyqtSignal()
    
    def __init__(self):
        super().__init__()
        self.init_ui()
        
    def init_ui(self):
        """Initialize the scenario tab UI"""
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        
        # Scenario form
        scenario_group = QGroupBox("Scenario Setup")
        scenario_layout = QGridLayout(scenario_group)
        
        scenario_layout.addWidget(QLabel("Scenario Name:"), 0, 0)
        self.scenario_name_edit = QLineEdit()
        self.scenario_name_edit.setPlaceholderText("Enter scenario name...")
        scenario_layout.addWidget(self.scenario_name_edit, 0, 1)
        
        scenario_layout.addWidget(QLabel("Description:"), 1, 0)
        self.scenario_desc_edit = QLineEdit()
        self.scenario_desc_edit.setPlaceholderText("Enter description...")
        scenario_layout.addWidget(self.scenario_desc_edit, 1, 1)
        
        layout.addWidget(scenario_group)

        # Scenario config controls
        config_controls = QHBoxLayout()
        self.save_config_btn = QPushButton("Save Scenario Config")
        self.save_config_btn.setStyleSheet("""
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
        self.load_config_btn = QPushButton("Load Scenario Config")
        self.load_config_btn.setStyleSheet("""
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
        config_controls.addWidget(self.save_config_btn)
        config_controls.addWidget(self.load_config_btn)
        config_controls.addStretch()
        layout.addLayout(config_controls)
        
        # Simple scenario info
        info_group = QGroupBox("Scenario Information")
        info_layout = QVBoxLayout(info_group)
        
        info_text = QLabel("""
        <h3>Scenario Setup</h3>
        <p>Configure your acoustic propagation scenario by:</p>
        <ul>
        <li>Setting up vessel parameters in the <b>Vessel</b> tab</li>
        <li>Configuring environmental conditions in the <b>Environment</b> tab</li>
        <li>Running propagation models in the <b>Simulation</b> tab</li>
        <li>Viewing results in the <b>Results</b> tab</li>
        </ul>
        """)
        info_text.setWordWrap(True)
        info_layout.addWidget(info_text)
        layout.addWidget(info_group)
        
        # Connect signals
        self.scenario_name_edit.textChanged.connect(self.on_scenario_name_changed)
        self.save_config_btn.clicked.connect(self.save_config_requested.emit)
        self.load_config_btn.clicked.connect(self.load_config_requested.emit)
        
    def on_scenario_name_changed(self, name):
        """Handle scenario name change"""
        if name.strip():
            self.scenario_loaded.emit(name.strip())

    def get_scenario_data(self):
        """Return current scenario metadata"""
        return {
            'name': self.scenario_name_edit.text().strip(),
            'description': self.scenario_desc_edit.text().strip()
        }

    def set_scenario_data(self, data: dict):
        """Populate scenario fields from data"""
        if not data:
            return
        if 'name' in data:
            self.scenario_name_edit.setText(data['name'])
        if 'description' in data:
            self.scenario_desc_edit.setText(data['description'])