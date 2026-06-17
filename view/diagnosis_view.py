"""
Diagnosis View for Unified Diagnosis System

This module implements the diagnosis view, displaying the final diagnostic
results with confidence levels and recommendations.
"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QTextEdit, 
    QPushButton, QHBoxLayout, QProgressBar
)
from PyQt6.QtCore import Qt, pyqtSignal


class DiagnosisView(QWidget):
    """View that displays the final diagnosis"""
    
    # Signal to navigate back to symptoms page
    navigate_to_symptoms = pyqtSignal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(500, 400)
        self._setup_ui()
    
    def _setup_ui(self):
        layout = QVBoxLayout()
        
        # Title of the diagnosis
        title = QLabel("Diagnóstico Final")
        title.setStyleSheet("font-size: 16px; font-weight: bold;")
        layout.addWidget(title)
        
        # Main result
        self.result_label = QLabel("Sin diagnóstico")
        self.result_label.setStyleSheet(
            "font-size: 24px; font-weight: bold; color: #2E7D32;"
            "padding: 10px; background: #E8F5E9; border-radius: 5px;"
        )
        self.result_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.result_label)
        
        # Confidence level
        confidence_layout = QHBoxLayout()
        confidence_layout.addWidget(QLabel("Nivel de confianza:"))
        self.confidence_bar = QProgressBar()
        self.confidence_bar.setRange(0, 100)
        self.confidence_bar.setValue(0)
        self.confidence_bar.setStyleSheet("""
            QProgressBar {
                border-radius: 5px;
                text-align: center;
            }
            QProgressBar::chunk {
                background-color: #4CAF50;
            }
        """)
        confidence_layout.addWidget(self.confidence_bar)
        layout.addLayout(confidence_layout)
        
        # Recommendations
        rec_label = QLabel("Recomendaciones:")
        rec_label.setStyleSheet("font-weight: bold;")
        layout.addWidget(rec_label)
        
        self.recommendations_edit = QTextEdit()
        self.recommendations_edit.setReadOnly(True)
        self.recommendations_edit.setMaximumHeight(150)
        layout.addWidget(self.recommendations_edit)
        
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
    
    def set_diagnosis(self, diagnosis):
        """
        Display the diagnosis.
        Expects a Diagnosis (dataclass) or None
        """
        if diagnosis is None:
            self.result_label.setText("Sin diagnóstico")
            self.result_label.setStyleSheet(
                "font-size: 24px; font-weight: bold; color: #757575;"
                "padding: 10px; background: #F5F5F5; border-radius: 5px;"
            )
            self.confidence_bar.setValue(0)
            self.recommendations_edit.setPlainText("")
            return
        
        # Result
        self.result_label.setText(diagnosis.name)
        self.result_label.setStyleSheet(
            "font-size: 24px; font-weight: bold; color: #2E7D32;"
            "padding: 10px; background: #E8F5E9; border-radius: 5px;"
        )
        
        # Confidence
        confidence_percent = int(diagnosis.confidence * 100)
        self.confidence_bar.setValue(confidence_percent)
        
        # Recommendations
        if diagnosis.recommendations:
            recommendations_text = "\n".join(f"• {rec}" for rec in diagnosis.recommendations)
        else:
            recommendations_text = "No hay recomendaciones específicas."
        self.recommendations_edit.setPlainText(recommendations_text)

__all__ = ['DiagnosisView']
