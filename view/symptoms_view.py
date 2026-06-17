"""
Symptoms View for Unified Diagnosis System

This module implements the symptoms input view, allowing users to select
and configure symptoms for diagnosis. This is the primary entry point
for the diagnostic process.
"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QGroupBox, QCheckBox, 
    QComboBox, QLabel, QPushButton, QHBoxLayout, QGridLayout
)
from PyQt6.QtCore import pyqtSignal


class SymptomsView(QWidget):
    """
    View for entering symptoms and configuring diagnosis parameters.
    
    This view allows users to:
    - Select symptoms from a comprehensive list
    - Configure diagnosis mode (Local/Web)
    - Choose knowledge model
    - Trigger diagnosis evaluation
    - View CommonKADS results explicitly
    """
    
    # Signals for communicating with the controller
    symptoms_changed = pyqtSignal(list)
    evaluate_hypotheses_clicked = pyqtSignal()
    diagnose_clicked = pyqtSignal()
    show_justification_clicked = pyqtSignal()
    show_pdfs_clicked = pyqtSignal()
    show_web_sources_clicked = pyqtSignal()
    mode_changed = pyqtSignal(str)
    knowledge_model_changed = pyqtSignal(str)
    show_commonkads_clicked = pyqtSignal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Entrada de Síntomas y Observables")
        self.setMinimumSize(500, 650)
        self._setup_ui()
    
    def _setup_ui(self):
        layout = QVBoxLayout()
        
        # === Group: Symptoms ===
        symptoms_group = QGroupBox("Seleccione los Síntomas")
        symptoms_layout = QGridLayout()
        
        self.symptom_checkboxes = {}
        symptoms = [
            "No enciende", "Pantalla azul (BSOD)", "Reinicio inesperado",
            "Sin conexión a internet", "Lentitud general", "Ruido extraño (ventiladores/disco)",
            "Sobrecalentamiento", "Error al iniciar aplicaciones",
            "Pantalla negra", "Sonido de pitido al iniciar",
            "Disco duro no detectado", "USB no funciona"
        ]
        
        # Create checkboxes in 2-column grid
        for i, symptom in enumerate(symptoms):
            cb = QCheckBox(symptom)
            cb.toggled.connect(lambda checked, s=symptom: self._on_symptom_toggled(checked, s))
            self.symptom_checkboxes[symptom] = cb
            symptoms_layout.addWidget(cb, i // 2, i % 2)
        
        symptoms_group.setLayout(symptoms_layout)
        layout.addWidget(symptoms_group)
        
        # === Group: Configuration ===
        config_group = QGroupBox("Configuración")
        config_layout = QHBoxLayout()
        
        # Knowledge model
        config_layout.addWidget(QLabel("Modelo:"))
        self.knowledge_combo = QComboBox()
        self.knowledge_combo.addItems(["General", "Hardware", "Software", "Redes"])
        self.knowledge_combo.currentTextChanged.connect(
            lambda text: self.knowledge_model_changed.emit(text)
        )
        config_layout.addWidget(self.knowledge_combo)
        
        # Mode of operation
        config_layout.addWidget(QLabel("Modo:"))
        self.mode_combo = QComboBox()
        self.mode_combo.addItems(["Local", "Web"])
        self.mode_combo.currentTextChanged.connect(
            lambda text: self.mode_changed.emit(text)
        )
        config_layout.addWidget(self.mode_combo)
        
        config_group.setLayout(config_layout)
        layout.addWidget(config_group)
        
        # === Action Buttons ===
        buttons_layout = QGridLayout()
        
        btn_evaluate = QPushButton("Evaluar Hipótesis")
        btn_evaluate.setStyleSheet("""
            QPushButton {
                background-color: #1976D2;
                color: white;
                font-weight: bold;
                padding: 10px;
                border-radius: 6px;
            }
            QPushButton:hover { background-color: #1565C0; }
        """)
        btn_evaluate.clicked.connect(self.evaluate_hypotheses_clicked.emit)
        buttons_layout.addWidget(btn_evaluate, 0, 0)
        
        btn_diagnose = QPushButton("Diagnosticar")
        btn_diagnose.setStyleSheet("""
            QPushButton {
                background-color: #388E3C;
                color: white;
                font-weight: bold;
                padding: 10px;
                border-radius: 6px;
            }
            QPushButton:hover { background-color: #2E7D32; }
        """)
        btn_diagnose.clicked.connect(self.diagnose_clicked.emit)
        buttons_layout.addWidget(btn_diagnose, 0, 1)
        
        btn_commonkads = QPushButton("Ver CommonKADS")
        btn_commonkads.setStyleSheet("""
            QPushButton {
                background-color: #7B1FA2;
                color: white;
                font-weight: bold;
                padding: 10px;
                border-radius: 6px;
            }
            QPushButton:hover { background-color: #6A1B9A; }
        """)
        btn_commonkads.clicked.connect(self.show_commonkads_clicked.emit)
        buttons_layout.addWidget(btn_commonkads, 1, 0)
        
        btn_justify = QPushButton("Ver Justificación")
        btn_justify.clicked.connect(self.show_justification_clicked.emit)
        buttons_layout.addWidget(btn_justify, 1, 1)
        
        btn_pdfs = QPushButton("Gestión de PDFs")
        btn_pdfs.clicked.connect(self.show_pdfs_clicked.emit)
        buttons_layout.addWidget(btn_pdfs, 2, 0)
        
        btn_web = QPushButton("Fuentes Web")
        btn_web.clicked.connect(self.show_web_sources_clicked.emit)
        buttons_layout.addWidget(btn_web, 2, 1)
        
        layout.addLayout(buttons_layout)
        
        self.setLayout(layout)
    
    def _on_symptom_toggled(self, checked: bool, symptom: str):
        """Handle the toggling of a symptom checkbox"""
        symptoms = self.get_selected_symptoms()
        self.symptoms_changed.emit(symptoms)
    
    def get_selected_symptoms(self) -> list:
        """Get the list of selected symptoms"""
        selected = []
        for symptom, cb in self.symptom_checkboxes.items():
            if cb.isChecked():
                selected.append(symptom)
        return selected
    
    def set_selected_symptoms(self, symptoms: list):
        """Select the given symptoms"""
        for symptom, cb in self.symptom_checkboxes.items():
            cb.setChecked(symptom in symptoms)
    
    def set_mode(self, mode: str):
        """Set the mode"""
        self.mode_combo.setCurrentText(mode)
    
    def set_knowledge_model(self, model: str):
        """Set the knowledge model"""
        self.knowledge_combo.setCurrentText(model)
    
    def show_error(self, message: str):
        """Show an error message"""
        from PyQt6.QtWidgets import QMessageBox
        QMessageBox.warning(self, "Error", message)
    
    def show_info(self, message: str):
        """Show an information message"""
        from PyQt6.QtWidgets import QMessageBox
        QMessageBox.information(self, "Información", message)

__all__ = ['SymptomsView']