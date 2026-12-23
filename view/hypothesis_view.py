"""
Hypothesis View for Unified Diagnosis System

This module implements the hypothesis view, displaying the ranked list of
possible diagnostic hypotheses with confidence levels and status indicators.

It shows results from TWO sources:
- LLM (IA) hypotheses — ranked list from the LLM service
- CommonKADS (Motor de Reglas) hypotheses — rules-based diagnostic results
"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QTableWidget, 
    QTableWidgetItem, QPushButton, QHBoxLayout, QHeaderView,
    QGroupBox, QTextEdit, QSplitter
)
from PyQt6.QtCore import Qt, pyqtSignal


class HypothesisView(QWidget):
    """View that displays the ranking of diagnostic hypotheses"""
    
    # Signal to navigate back to symptoms page
    navigate_to_symptoms = pyqtSignal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(700, 600)
        self._setup_ui()
    
    def _setup_ui(self):
        layout = QVBoxLayout()
        
        # Title
        title = QLabel("Posibles Causas del Problema")
        title.setStyleSheet("font-size: 14px; font-weight: bold;")
        layout.addWidget(title)
        
        # Use a splitter to allow resizing between the two sections
        splitter = QSplitter(Qt.Orientation.Vertical)
        
        # ── LLM Hypotheses Section ──
        llm_group = QGroupBox("Hipótesis LLM (Inteligencia Artificial)")
        llm_layout = QVBoxLayout()
        
        self.table = QTableWidget()
        self.table.setColumnCount(3)
        self.table.setHorizontalHeaderLabels(["Causa", "Confianza", "Estado"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.setAlternatingRowColors(True)
        llm_layout.addWidget(self.table)
        
        self._llm_group = llm_group
        llm_group.setLayout(llm_layout)
        splitter.addWidget(llm_group)
        
        # ── CommonKADS Results Section ──
        ck_group = QGroupBox("Resultados CommonKADS (Motor de Reglas)")
        self._ck_group = ck_group  # Save for focus_commonkads_section
        ck_layout = QVBoxLayout()
        
        # CommonKADS hypotheses table
        self.ck_table = QTableWidget()
        self.ck_table.setColumnCount(3)
        self.ck_table.setHorizontalHeaderLabels(["Hipótesis", "Confianza", "Prioridad"])
        self.ck_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.ck_table.setAlternatingRowColors(True)
        self.ck_table.setMaximumHeight(150)
        ck_layout.addWidget(self.ck_table)
        
        # Applied rules
        ck_rules_label = QLabel("Reglas aplicadas:")
        ck_rules_label.setStyleSheet("font-weight: bold; margin-top: 4px;")
        ck_layout.addWidget(ck_rules_label)
        
        self.ck_rules_edit = QTextEdit()
        self.ck_rules_edit.setReadOnly(True)
        self.ck_rules_edit.setMaximumHeight(80)
        self.ck_rules_edit.setPlaceholderText("No hay reglas aplicadas todavía...")
        ck_layout.addWidget(self.ck_rules_edit)
        
        # Explanation
        ck_explain_label = QLabel("Explicación:")
        ck_explain_label.setStyleSheet("font-weight: bold;")
        ck_layout.addWidget(ck_explain_label)
        
        self.ck_explanation_edit = QTextEdit()
        self.ck_explanation_edit.setReadOnly(True)
        self.ck_explanation_edit.setMaximumHeight(60)
        self.ck_explanation_edit.setPlaceholderText("Sin explicación CommonKADS todavía...")
        ck_layout.addWidget(self.ck_explanation_edit)
        
        # Recommendations
        ck_rec_label = QLabel("Recomendaciones:")
        ck_rec_label.setStyleSheet("font-weight: bold;")
        ck_layout.addWidget(ck_rec_label)
        
        self.ck_rec_edit = QTextEdit()
        self.ck_rec_edit.setReadOnly(True)
        self.ck_rec_edit.setMaximumHeight(60)
        self.ck_rec_edit.setPlaceholderText("Sin recomendaciones CommonKADS todavía...")
        ck_layout.addWidget(self.ck_rec_edit)
        
        # Overall confidence
        self.ck_confidence_label = QLabel("Confianza general: —")
        self.ck_confidence_label.setStyleSheet("font-weight: bold; color: #1976D2;")
        ck_layout.addWidget(self.ck_confidence_label)
        
        ck_group.setLayout(ck_layout)
        splitter.addWidget(ck_group)
        
        # Set initial sizes for the splitter
        splitter.setSizes([300, 300])
        
        # Save reference so we can adjust sizes when focusing CommonKADS section
        self._splitter = splitter
        
        layout.addWidget(splitter)
        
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
    
    def set_hypotheses(self, hypotheses: list, simulated: bool = False):
        """
        Display the LLM hypotheses in the table. If they are simulated because
        Ollama did not answer, the title says so.
        Expects a list of Hypothesis (dataclass) objects.
        """
        self._llm_group.setTitle(
            "Hipótesis simuladas (Ollama no disponible, sin IA)" if simulated
            else "Hipótesis LLM (Inteligencia Artificial)"
        )
        self.table.setRowCount(0)
        
        if not hypotheses:
            self.table.setRowCount(1)
            self.table.setItem(0, 0, QTableWidgetItem("Sin hipótesis"))
            self.table.setItem(0, 1, QTableWidgetItem("-"))
            self.table.setItem(0, 2, QTableWidgetItem("-"))
            return
        
        # Sort by confidence (highest to lowest)
        sorted_hypotheses = sorted(hypotheses, key=lambda h: h.confidence, reverse=True)
        
        for hypothesis in sorted_hypotheses:
            row = self.table.rowCount()
            self.table.insertRow(row)
            
            # Name
            self.table.setItem(row, 0, QTableWidgetItem(hypothesis.name))
            
            # Confidence (percentage)
            confidence_item = QTableWidgetItem(f"{hypothesis.confidence * 100:.1f}%")
            confidence_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(row, 1, confidence_item)
            
            # Status with color
            state_item = QTableWidgetItem(hypothesis.status)
            state_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            
            # Color according to status
            if hypothesis.status == "Probable":
                state_item.setBackground(Qt.GlobalColor.darkGreen)
            elif hypothesis.status == "Posible":
                state_item.setBackground(Qt.GlobalColor.darkYellow)
            else:
                state_item.setBackground(Qt.GlobalColor.darkRed)
            
            self.table.setItem(row, 2, state_item)
    
    def focus_commonkads_section(self):
        """Adjust the splitter to emphasize the CommonKADS results section."""
        if hasattr(self, '_splitter'):
            self._splitter.setSizes([150, 500])
        if hasattr(self, '_ck_group'):
            self._ck_group.setStyleSheet("""
                QGroupBox {
                    font-weight: bold;
                    border: 2px solid #2196F3;
                    border-radius: 6px;
                    margin-top: 10px;
                    padding-top: 16px;
                }
                QGroupBox::title {
                    color: #1565C0;
                }
            """)
    
    def update_commonkads_results(self, result: dict):
        """
        Display CommonKADS diagnostic results.
        
        Expects a dict with keys:
        - applied_rules: list of dicts with rule_id, rule_name, confidence
        - inferred_hypotheses: list of dicts with hypothesis_id, hypothesis_name, confidence, priority
        - confidence: float (overall confidence)
        - recommendations: list of str
        - explanation: str
        """
        # ── Hypotheses Table ──
        self.ck_table.setRowCount(0)
        
        inferred = result.get("inferred_hypotheses", [])
        if not inferred:
            self.ck_table.setRowCount(1)
            self.ck_table.setItem(0, 0, QTableWidgetItem("Sin hipótesis CommonKADS"))
            self.ck_table.setItem(0, 1, QTableWidgetItem("-"))
            self.ck_table.setItem(0, 2, QTableWidgetItem("-"))
        else:
            for hyp in inferred:
                row = self.ck_table.rowCount()
                self.ck_table.insertRow(row)
                
                # Name — handle both dict and object formats
                if isinstance(hyp, dict):
                    name = hyp.get("hypothesis_name", hyp.get("name", "Desconocido"))
                    conf_val = hyp.get("confidence", 0.0)
                    priority = hyp.get("priority", "medium")
                elif hasattr(hyp, "name"):
                    # Handle dataclass/object format
                    name = getattr(hyp, "name", "Desconocido")
                    conf_val = getattr(hyp, "confidence", 0.0)
                    priority_val = getattr(hyp, "priority", None)
                    priority = priority_val.value if hasattr(priority_val, "value") else "medium"
                else:
                    name = str(hyp)
                    conf_val = 0.0
                    priority = "medium"
                
                # Name
                name_item = QTableWidgetItem(name)
                self.ck_table.setItem(row, 0, name_item)
                
                # Confidence
                try:
                    conf_pct = float(conf_val) * 100
                except (TypeError, ValueError):
                    conf_pct = 0.0
                conf_item = QTableWidgetItem(f"{conf_pct:.1f}%")
                conf_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.ck_table.setItem(row, 1, conf_item)
                
                # Priority with color
                priority_item = QTableWidgetItem(priority.capitalize())
                priority_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                
                priority_colors = {
                    "critical": Qt.GlobalColor.darkRed,
                    "high": Qt.GlobalColor.darkGreen,
                    "medium": Qt.GlobalColor.darkYellow,
                    "low": Qt.GlobalColor.gray,
                }
                color = priority_colors.get(priority.lower(), Qt.GlobalColor.gray)
                priority_item.setBackground(color)
                priority_item.setForeground(Qt.GlobalColor.white)
                
                self.ck_table.setItem(row, 2, priority_item)
        
        # ── Applied Rules ──
        applied_rules = result.get("applied_rules", [])
        if applied_rules:
            rule_lines = []
            for r in applied_rules:
                if isinstance(r, dict):
                    name = r.get("rule_name", r.get("name", "Sin nombre"))
                    conf = r.get("confidence", 0)
                    rule_lines.append(f"• {name} (confianza: {conf * 100:.0f}%)")
                else:
                    # Handle plain string rule names (defensive)
                    rule_lines.append(f"• {r}")
            rules_text = "\n".join(rule_lines)
        else:
            rules_text = "No se aplicaron reglas diagnósticas."
        self.ck_rules_edit.setPlainText(rules_text)
        
        # ── Explanation ──
        explanation = result.get("explanation", "")
        self.ck_explanation_edit.setPlainText(explanation if explanation else "Sin explicación disponible.")
        
        # ── Recommendations ──
        recommendations = result.get("recommendations", [])
        if recommendations:
            rec_text = "\n".join(f"• {rec}" for rec in recommendations)
        else:
            rec_text = "Sin recomendaciones."
        self.ck_rec_edit.setPlainText(rec_text)
        
        # ── Overall Confidence ──
        confidence = result.get("confidence", 0.0)
        if confidence > 0:
            self.ck_confidence_label.setText(f"Confianza general: {confidence * 100:.1f}%")
            # Color based on confidence level
            if confidence >= 0.8:
                self.ck_confidence_label.setStyleSheet("font-weight: bold; color: #2E7D32;")
            elif confidence >= 0.5:
                self.ck_confidence_label.setStyleSheet("font-weight: bold; color: #F57F17;")
            else:
                self.ck_confidence_label.setStyleSheet("font-weight: bold; color: #C62828;")
        else:
            self.ck_confidence_label.setText("Confianza general: —")
            self.ck_confidence_label.setStyleSheet("font-weight: bold; color: #757575;")

__all__ = ['HypothesisView']