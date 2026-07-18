from PyQt6.QtCore import Qt, QRectF, pyqtSignal
from PyQt6.QtWidgets import (QWidget, QDialog, QVBoxLayout, QHBoxLayout, 
                             QLabel, QProgressBar, QPushButton, QLineEdit, 
                             QComboBox, QRadioButton, QButtonGroup)
from PyQt6.QtGui import QPainter, QColor, QBrush, QPen, QFont, QMouseEvent
from pet.core.stats import PetStats

class StatsDashboard(QWidget):
    def __init__(self, stats: PetStats, parent=None):
        super().__init__(parent, Qt.WindowType.FramelessWindowHint | 
                                 Qt.WindowType.WindowStaysOnTopHint | 
                                 Qt.WindowType.Tool)
        self.stats = stats
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        
        self.resize(260, 240)
        self.init_ui()

    def init_ui(self):
        # Glassmorphic layout
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(12)
        
        # Header layout
        header_layout = QHBoxLayout()
        self.title_label = QLabel(f"{self.stats.name}'s Stats", self)
        title_font = QFont("Outfit", 12)
        title_font.setBold(True)
        self.title_label.setFont(title_font)
        self.title_label.setStyleSheet("color: #FFFFFF; background: transparent;")
        header_layout.addWidget(self.title_label)
        
        # Close button
        close_btn = QPushButton("✕", self)
        close_btn.setFixedSize(24, 24)
        close_btn.setStyleSheet("""
            QPushButton {
                background: rgba(255, 255, 255, 0.1);
                color: #9CA3AF;
                border: None;
                border-radius: 12px;
                font-weight: bold;
            }
            QPushButton:hover {
                background: rgba(239, 68, 68, 0.6);
                color: #FFFFFF;
            }
        """)
        close_btn.clicked.connect(self.close)
        header_layout.addWidget(close_btn)
        
        layout.addLayout(header_layout)
        
        # Progress Bars for stats
        self.bar_fullness = self._create_stat_row(layout, "Fullness", "#F97316") # Orange
        self.bar_energy = self._create_stat_row(layout, "Energy", "#EAB308")     # Yellow
        self.bar_happiness = self._create_stat_row(layout, "Happiness", "#22C55E") # Green
        self.bar_affection = self._create_stat_row(layout, "Affection", "#F43F5E") # Pink
        
        # Initial stats load
        self.update_stats()

    def _create_stat_row(self, layout, label_text, color_hex):
        row_layout = QHBoxLayout()
        
        # Label
        lbl = QLabel(label_text, self)
        lbl_font = QFont("Outfit", 9)
        lbl.setFont(lbl_font)
        lbl.setMinimumWidth(75)
        lbl.setStyleSheet("color: #E5E7EB; background: transparent;")
        row_layout.addWidget(lbl)
        
        # Progress Bar
        bar = QProgressBar(self)
        bar.setRange(0, 100)
        bar.setTextVisible(True)
        bar.setFormat("%v%")
        bar.setFont(QFont("Outfit", 8, QFont.Weight.Bold))
        bar.setFixedHeight(14)
        bar.setStyleSheet(f"""
            QProgressBar {{
                border: none;
                border-radius: 7px;
                background-color: rgba(255, 255, 255, 0.08);
                color: #FFFFFF;
                text-align: center;
            }}
            QProgressBar::chunk {{
                background-color: {color_hex};
                border-radius: 7px;
            }}
        """)
        row_layout.addWidget(bar)
        
        layout.addLayout(row_layout)
        return bar

    def update_stats(self):
        # Refresh title in case name changed
        self.title_label.setText(f"{self.stats.name}'s Stats")
        # Update progress bar values
        self.bar_fullness.setValue(int(self.stats.hunger))
        self.bar_energy.setValue(int(self.stats.energy))
        self.bar_happiness.setValue(int(self.stats.happiness))
        self.bar_affection.setValue(int(self.stats.affection))

    def paintEvent(self, event):
        # Translucent glassmorphic background paint
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        
        w = self.width()
        h = self.height()
        
        # Main panel
        rect = QRectF(2, 2, w - 4, h - 4)
        painter.setBrush(QBrush(QColor(17, 24, 39, 220))) # Dark charcoal semi-transparent
        painter.setPen(QPen(QColor(255, 255, 255, 30), 1.5)) # Subtle light border
        painter.drawRoundedRect(rect, 16.0, 16.0)
        
        # Subtle internal glow outline
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(QPen(QColor(255, 255, 255, 10), 1.0))
        painter.drawRoundedRect(QRectF(4, 4, w - 8, h - 8), 14.0, 14.0)

    # Click outside or lose focus auto-closes the dashboard
    def leaveEvent(self, event):
        # Optional: auto close when mouse exits dashboard area
        pass
        
    def mousePressEvent(self, event: QMouseEvent):
        # Enable dragging the dashboard
        if event.button() == Qt.MouseButton.LeftButton:
            self.drag_position = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            event.accept()

    def mouseMoveEvent(self, event: QMouseEvent):
        if event.buttons() == Qt.MouseButton.LeftButton:
            self.move(event.globalPosition().toPoint() - self.drag_position)
            event.accept()


class SettingsDialog(QDialog):
    def __init__(self, stats: PetStats, parent=None):
        super().__init__(parent, Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint)
        self.stats = stats
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        
        self.resize(300, 260)
        self.init_ui()

    def init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(14)
        
        # Header
        title = QLabel("Pet Settings", self)
        title_font = QFont("Outfit", 12, QFont.Weight.Bold)
        title.setFont(title_font)
        title.setStyleSheet("color: #FFFFFF; background: transparent;")
        main_layout.addWidget(title)
        
        # 1. Name Input
        name_layout = QHBoxLayout()
        name_lbl = QLabel("Name:", self)
        name_lbl.setStyleSheet("color: #E5E7EB; background: transparent;")
        name_lbl.setFont(QFont("Outfit", 9))
        self.name_edit = QLineEdit(self.stats.name, self)
        self.name_edit.setStyleSheet("""
            QLineEdit {
                background: rgba(255, 255, 255, 0.08);
                color: #FFFFFF;
                border: 1px solid rgba(255, 255, 255, 0.2);
                border-radius: 4px;
                padding: 4px 8px;
            }
            QLineEdit:focus {
                border: 1px solid #3B82F6;
            }
        """)
        name_layout.addWidget(name_lbl)
        name_layout.addWidget(self.name_edit)
        main_layout.addLayout(name_layout)
        
        # 2. Skin Selection
        skin_layout = QHBoxLayout()
        skin_lbl = QLabel("Skin:", self)
        skin_lbl.setStyleSheet("color: #E5E7EB; background: transparent;")
        skin_lbl.setFont(QFont("Outfit", 9))
        self.skin_combo = QComboBox(self)
        self.skin_combo.addItems(["Cat", "Dog", "Slime", "Bat", "Cockatiel"])
        self.skin_combo.setCurrentText(self.stats.skin.capitalize())
        self.skin_combo.setStyleSheet("""
            QComboBox {
                background: rgba(255, 255, 255, 0.08);
                color: #FFFFFF;
                border: 1px solid rgba(255, 255, 255, 0.2);
                border-radius: 4px;
                padding: 4px 8px;
            }
        """)
        skin_layout.addWidget(skin_lbl)
        skin_layout.addWidget(self.skin_combo)
        main_layout.addLayout(skin_layout)
        
        # 3. Size Selection
        size_layout = QHBoxLayout()
        size_lbl = QLabel("Size:", self)
        size_lbl.setStyleSheet("color: #E5E7EB; background: transparent;")
        size_lbl.setFont(QFont("Outfit", 9))
        
        self.size_group = QButtonGroup(self)
        self.radio_small = QRadioButton("Small", self)
        self.radio_med = QRadioButton("Med", self)
        self.radio_large = QRadioButton("Large", self)
        
        for rb in [self.radio_small, self.radio_med, self.radio_large]:
            rb.setStyleSheet("color: #E5E7EB; background: transparent;")
            size_layout.addWidget(rb)
            self.size_group.addButton(rb)
            
        if self.stats.size == "small":
            self.radio_small.setChecked(True)
        elif self.stats.size == "large":
            self.radio_large.setChecked(True)
        else:
            self.radio_med.setChecked(True)
            
        main_layout.addLayout(size_layout)
        
        # 4. Buttons Layout
        btn_layout = QHBoxLayout()
        
        cancel_btn = QPushButton("Cancel", self)
        cancel_btn.setStyleSheet("""
            QPushButton {
                background: rgba(255, 255, 255, 0.1);
                color: #E5E7EB;
                border: none;
                border-radius: 6px;
                padding: 6px 12px;
                font-weight: bold;
            }
            QPushButton:hover {
                background: rgba(255, 255, 255, 0.2);
            }
        """)
        cancel_btn.clicked.connect(self.reject)
        
        save_btn = QPushButton("Save", self)
        save_btn.setStyleSheet("""
            QPushButton {
                background: #3B82F6;
                color: #FFFFFF;
                border: none;
                border-radius: 6px;
                padding: 6px 16px;
                font-weight: bold;
            }
            QPushButton:hover {
                background: #2563EB;
            }
        """)
        save_btn.clicked.connect(self.save_settings)
        
        btn_layout.addWidget(cancel_btn)
        btn_layout.addWidget(save_btn)
        main_layout.addLayout(btn_layout)

    def save_settings(self):
        # Update name
        new_name = self.name_edit.text().strip()
        if new_name:
            self.stats.name = new_name
            
        # Update skin
        self.stats.skin = self.skin_combo.currentText().lower()
        
        # Update size
        if self.radio_small.isChecked():
            self.stats.size = "small"
        elif self.radio_large.isChecked():
            self.stats.size = "large"
        else:
            self.stats.size = "medium"
            
        self.accept()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        w, h = self.width(), self.height()
        
        rect = QRectF(2, 2, w - 4, h - 4)
        painter.setBrush(QBrush(QColor(24, 30, 43, 235))) # Sleek dark slate
        painter.setPen(QPen(QColor(255, 255, 255, 25), 1.5))
        painter.drawRoundedRect(rect, 14.0, 14.0)

    def mousePressEvent(self, event: QMouseEvent):
        if event.button() == Qt.MouseButton.LeftButton:
            self.drag_position = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            event.accept()

    def mouseMoveEvent(self, event: QMouseEvent):
        if event.buttons() == Qt.MouseButton.LeftButton:
            self.move(event.globalPosition().toPoint() - self.drag_position)
            event.accept()
