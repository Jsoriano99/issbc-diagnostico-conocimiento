"""
Justification View for Unified Diagnosis System

This module implements the justification view, displaying the diagnostic
reasoning and explanation for the final diagnosis.
"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QTextEdit, 
    QPushButton, QHBoxLayout, QListWidget, QGroupBox, QGridLayout
)
from PyQt6.QtCore import pyqtSignal


class JustificationView(QWidget):
    """View that displays the justification of the diagnosis"""
    
    # Signal to navigate back to symptoms page
    navigate_to_symptoms = pyqtSignal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(600, 500)
        self._setup_ui()
    
    def _setup_ui(self):
        layout = QVBoxLayout()
        
        # Title
        title = QLabel("Justificación del Diagnóstico")
        title.setStyleSheet("font-size: 14px; font-weight: bold;")
        layout.addWidget(title)
        
        # Explanation
        explain_group = QGroupBox("Explicación")
        explain_layout = QVBoxLayout()
        
        self.explanation_edit = QTextEdit()
        self.explanation_edit.setReadOnly(True)
        self.explanation_edit.setPlaceholderText(
            "El sistema no ha generado una justificación todavía.\n"
            "Seleccione síntomas y ejecute el diagnóstico."
        )
        explain_layout.addWidget(self.explanation_edit)
        
        explain_group.setLayout(explain_layout)
        layout.addWidget(explain_group)
        
        # Symptoms that influenced the diagnosis
        symptoms_group = QGroupBox("Síntomas que Influyeron")
        symptoms_layout = QVBoxLayout()
        
        self.symptoms_list = QListWidget()
        symptoms_layout.addWidget(self.symptoms_list)
        
        symptoms_group.setLayout(symptoms_layout)
        layout.addWidget(symptoms_group)
        
        # References (PDFs or Web)
        references_group = QGroupBox("Referencias")
        references_layout = QVBoxLayout()
        
        self.references_list = QListWidget()
        self.references_list.setMaximumHeight(100)
        references_layout.addWidget(self.references_list)
        
        references_group.setLayout(references_layout)
        layout.addWidget(references_group)
        
        # Button to navigate back
        btn_layout = QHBoxLayout()
        btn_back = QPushButton("← Volver a Síntomas")
        btn_back.setStyleSheet("""
            QPushButton {
                background-color: #757575;
                color: white;
                font-weight: bold;
                padding: 8px 16px;
                border-radius: 4px;
            }
            QPushButton:hover { background-color: #616161; }
        """)
        btn_back.clicked.connect(self.navigate_to_symptoms.emit)
        btn_layout.addWidget(btn_back)
        btn_layout.addStretch()
        layout.addLayout(btn_layout)
        
        self.setLayout(layout)
    
    def set_justification(self, justification: str, symptoms: list, references: list):
        """
        Display the justification.
        
        Args:
            justification: Text of justification
            symptoms: List of symptoms selected
            references: List of references (paths URLs of PDFs/web)
        """
        # Explanation
        if justification:
            self.explanation_edit.setPlainText(justification)
        else:
            self.explanation_edit.setPlainText(
                "No hay justificación disponible."
            )
        
        # Symptoms that influenced
        self.symptoms_list.clear()
        for symptom in symptoms:
            self.symptoms_list.addItem(f"• {symptom}")
        
        # References
        self.references_list.clear()
        if references:
            for ref in references:
                self.references_list.addItem(ref)
        else:
            self.references_list.addItem("Sin referencias disponibles")

__all__ = ['JustificationView']
