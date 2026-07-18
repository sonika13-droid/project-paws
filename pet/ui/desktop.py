import time
import math
from PyQt6.QtCore import Qt, QTimer, QPoint, QRect, QPointF, QRectF
from PyQt6.QtWidgets import QWidget, QMenu, QDialog
from PyQt6.QtGui import QPainter, QCursor, QMouseEvent, QAction, QIcon, QColor, QBrush
from pet.core.brain import PetState
from pet.core.pet import PetController
from pet.core.animation import PetRenderer
from pet.ui.bubble import SpeechBubble
from pet.ui.menu import StatsDashboard, SettingsDialog

class DesktopPet(QWidget):
    def __init__(self, controller: PetController):
        super().__init__(None, Qt.WindowType.FramelessWindowHint | 
                               Qt.WindowType.WindowStaysOnTopHint | 
                               Qt.WindowType.Tool)
        
        self.controller = controller
        self.renderer = PetRenderer()
        
        # Transparent overlay window setup
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        
        # Sizing: standard pet frame size (adjustable based on scaling, we give enough head room for Zzz)
        self.base_width = 150
        self.base_height = 150
        self.resize(self.base_width, self.base_height)
        
        # Physics state
        self.vx = 0.0
        self.vy = 0.0
        self.gravity = 0.7
        self.elasticity = 0.35  # bounce damping
        
        # Movement speeds
        self.walk_speed = 1.2
        self.chase_speed = 2.0
        
        # Dragging states
        self.is_dragging = False
        self.drag_start_pos = QPoint()
        
        # Animation ticks
        self.tick = 0
        
        # Spawn position: Bottom right of screen, right above taskbar
        self._snap_to_bottom_right()
        
        # Sub-widgets
        self.bubble = SpeechBubble()
        self.dashboard = None
        
        # Hook up controller signals
        self.controller.say_bubble.connect(self.show_thought)
        self.controller.stats_updated.connect(self.on_stats_updated)
        
        # Food falling animation state
        self.food_active = False
        self.food_y = -30.0
        self.food_speed = 3.0
        self.food_x = 0.0
        
        # Timers
        # Frame rate render timer: 60 FPS (~16ms)
        self.render_timer = QTimer(self)
        self.render_timer.timeout.connect(self.on_render_tick)
        self.render_timer.start(16)
        
        # Physics and logic update timer: 30 FPS (~33ms)
        self.physics_timer = QTimer(self)
        self.physics_timer.timeout.connect(self.on_physics_tick)
        self.physics_timer.start(33)
        
        # Show window
        self.show()
        
        # Initial greeting thought
        QTimer.singleShot(1000, lambda: self.show_thought(f"Hi! I'm {self.controller.stats.name}! Click me!"))

    def get_ground_y(self, geom):
        # Keeps operations/patrolling 20 logical pixels above the taskbar
        return geom.y() + geom.height() - self.height() - 20

    def _snap_to_bottom_right(self):
        screen = self.screen()
        geom = screen.availableGeometry()
        x = geom.x() + geom.width() - self.width() - 50
        y = self.get_ground_y(geom)
        self.move(x, y)

    def on_render_tick(self):
        self.tick += 1
        self.update()  # Trigger paintEvent
        
        # Keep speech bubble and dashboard anchored to pet if visible
        if self.bubble.isVisible():
            self.bubble.reposition_above(self.geometry())
            
        # Call controller to update time stats ticks
        self.controller.update_ticks()

    def on_physics_tick(self):
        state = self.controller.get_state()
        geom = self.screen().availableGeometry()
        
        # Current dimensions (scaled)
        pw = self.width()
        ph = self.height()
        
        px = self.x()
        py = self.y()
        
        # Food falling physics update
        if self.food_active:
            self.food_y += self.food_speed
            # Check collision with pet mouth (approx local y is -10 to 10)
            if self.food_y >= 20.0:
                self.food_active = False
                self.controller.feed_pet()
                
        # Trigger falling logic if pet is in the air but not in DRAGGED, FALLING or CHASE_CURSOR states
        ground_y = self.get_ground_y(geom)
        if state not in [PetState.DRAGGED, PetState.FALLING, PetState.CHASE_CURSOR] and py < ground_y - 10:
            self.controller.set_state(PetState.FALLING)
            self.vy = 0.0
            return
        
        # Gravity / Falling State Physics
        if state == PetState.FALLING:
            skin = self.controller.stats.skin.lower()
            current_gravity = 0.18 if skin == "cockatiel" else self.gravity
            self.vy += current_gravity
            
            # Cockatiel terminal velocity cap for gentle floating/gliding
            if skin == "cockatiel":
                self.vy = min(self.vy, 3.0)
                
            py += self.vy
            
            # Ground (taskbar) collision detection
            ground_y = self.get_ground_y(geom)
            if py >= ground_y:
                py = ground_y
                
                # Check for bounce (cockatiel floats down calmly, doesn't bounce hard)
                if skin != "cockatiel" and abs(self.vy) > 2.5:
                    self.vy = -self.vy * self.elasticity
                    # Small squeak/squish thought
                    self.show_thought("*thud*")
                else:
                    self.vy = 0.0
                    self.controller.set_state(PetState.IDLE)
            
            # Side boundaries check while falling
            if px < geom.x():
                px = geom.x()
            elif px > geom.x() + geom.width() - pw:
                px = geom.x() + geom.width() - pw
                
            self.move(int(px), int(py))
            return
            
        if state == PetState.DRAGGED:
            return  # Position handled by mouse dragging events
            
        # Idle / sleep states - check screen bottom alignment
        if state == PetState.SLEEP or self.controller.stats.is_sleeping:
            # Sleep stays grounded
            ground_y = self.get_ground_y(geom)
            if py != ground_y:
                self.move(px, ground_y)
            return

        # Walk Patrol State Physics
        if state == PetState.WALK:
            direction = self.controller.brain.walk_direction
            px += self.walk_speed * direction
            
            # Boundary check - turn around
            left_limit = geom.x()
            right_limit = geom.x() + geom.width() - pw
            
            if px <= left_limit:
                px = left_limit
                self.controller.brain.walk_direction = 1
            elif px >= right_limit:
                px = right_limit
                self.controller.brain.walk_direction = -1
                
            # Keep grounded
            ground_y = self.get_ground_y(geom)
            self.move(int(px), int(ground_y))
            return
            
        # Chase Cursor State Physics
        if state == PetState.CHASE_CURSOR:
            cursor_pos = QCursor.pos()
            pet_center_x = px + pw/2.0
            pet_center_y = py + ph/2.0
            
            dx = cursor_pos.x() - pet_center_x
            
            # Walk towards cursor horizontally
            if abs(dx) > 15:
                direction = 1 if dx > 0 else -1
                self.controller.brain.walk_direction = direction
                px += self.chase_speed * direction
                
                # Boundary check
                left_limit = geom.x()
                right_limit = geom.x() + geom.width() - pw
                px = max(left_limit, min(px, right_limit))
                
            # Fly towards cursor vertically if bat or cockatiel!
            skin = self.controller.stats.skin.lower()
            can_fly = (skin in ["bat", "cockatiel"])
            
            if can_fly:
                dy = cursor_pos.y() - pet_center_y
                if abs(dy) > 15:
                    y_direction = 1 if dy > 0 else -1
                    py += self.chase_speed * y_direction
                    
                    # Boundary check vertically
                    top_limit = geom.y()
                    bottom_limit = self.get_ground_y(geom)
                    py = max(top_limit, min(py, bottom_limit))
            else:
                ground_y = self.get_ground_y(geom)
                py = ground_y
                
            # Move pet window
            self.move(int(px), int(py))
            return

        # Eating State: walk towards falling food if active
        if state == PetState.EATING:
            ground_y = self.get_ground_y(geom)
            if py != ground_y:
                self.move(px, ground_y)
            return

        # Idle state - ensure grounded
        ground_y = self.get_ground_y(geom)
        if py != ground_y:
            self.move(px, ground_y)

    def paintEvent(self, event):
        if self.tick % 60 == 0:
            print(f"[PAINT] paintEvent called, tick={self.tick}", flush=True)
        painter = QPainter(self)
        
        # Local mouse coordinates for eye-tracking
        cursor_pos = QCursor.pos()
        local_mouse_pos = self.mapFromGlobal(cursor_pos)
        # Shift relative to the drawing center
        cx = self.width() / 2.0
        cy = self.height() * 0.65
        adjusted_mouse = QPointF(local_mouse_pos.x() - cx, local_mouse_pos.y() - cy)
        
        # Draw falling food (cookie) if active
        if self.food_active:
            self._draw_food(painter)
            
        # Draw the pet
        self.renderer.draw_pet(
            painter, 
            self.width(), 
            self.height(), 
            self.controller.get_state(),
            self.controller.brain.walk_direction,
            self.controller.stats,
            self.tick,
            adjusted_mouse
        )

    def _draw_food(self, painter: QPainter):
        painter.save()
        # Draw a cute little cookie/cookie chip at food_x, food_y
        painter.translate(self.width()/2.0 + self.food_x, self.height()*0.65 + self.food_y)
        
        # Cookie body
        painter.setBrush(QBrush(QColor("#D97706"))) # Cookie gold brown
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(QPointF(0, 0), 6, 6)
        
        # Choc chips
        painter.setBrush(QBrush(QColor("#451A03"))) # Dark choc
        painter.drawEllipse(QRectF(-3, -2, 2, 2))
        painter.drawEllipse(QRectF(1, -3, 1.8, 1.8))
        painter.drawEllipse(QRectF(-1, 2, 2, 1.8))
        painter.drawEllipse(QRectF(2, 1, 1.8, 1.8))
        
        painter.restore()

    def show_thought(self, message: str):
        self.bubble.show_message(message)
        self.bubble.reposition_above(self.geometry())

    def on_stats_updated(self):
        # Refresh dashboard if open
        if self.dashboard and self.dashboard.isVisible():
            self.dashboard.update_stats()

    # Mouse events for dragging
    def mousePressEvent(self, event: QMouseEvent):
        if event.button() == Qt.MouseButton.LeftButton:
            self.is_dragging = True
            self.drag_start_pos = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            self.drag_click_pos = event.globalPosition().toPoint()
            self.controller.set_state(PetState.DRAGGED)
            self.vy = 0.0
            event.accept()

    def mouseMoveEvent(self, event: QMouseEvent):
        if self.is_dragging and event.buttons() == Qt.MouseButton.LeftButton:
            new_pos = event.globalPosition().toPoint() - self.drag_start_pos
            self.move(new_pos)
            event.accept()

    def mouseReleaseEvent(self, event: QMouseEvent):
        if event.button() == Qt.MouseButton.LeftButton and self.is_dragging:
            self.is_dragging = False
            
            # Check if released close to press position (interpret as petting click)
            release_pos = event.globalPosition().toPoint()
            distance = (release_pos - self.drag_click_pos).manhattanLength()
            
            if distance < 5:
                self.controller.pet_companion()
                if not self.controller.stats.is_sleeping:
                    self.controller.set_state(PetState.IDLE)
                else:
                    self.controller.set_state(PetState.SLEEP)
            else:
                # Check if released in air to activate gravity
                geom = self.screen().availableGeometry()
                ground_y = self.get_ground_y(geom)
                
                if self.y() < ground_y - 10:
                    self.controller.set_state(PetState.FALLING)
                else:
                    self.move(self.x(), ground_y)
                    if not self.controller.stats.is_sleeping:
                        self.controller.set_state(PetState.IDLE)
                    else:
                        self.controller.set_state(PetState.SLEEP)
            event.accept()

    def contextMenuEvent(self, event):
        context_menu = QMenu(self)
        context_menu.setStyleSheet("""
            QMenu {
                background-color: #1F2937;
                color: #F9FAFB;
                border: 1px solid rgba(255, 255, 255, 0.15);
                border-radius: 8px;
                padding: 4px;
            }
            QMenu::item {
                padding: 6px 20px;
                border-radius: 4px;
            }
            QMenu::item:selected {
                background-color: #3B82F6;
            }
        """)
        
        # Interactions
        action_feed = QAction("Feed Cookie 🍪", self)
        action_feed.triggered.connect(self.trigger_food_drop)
        context_menu.addAction(action_feed)
        
        action_play = QAction("Play Laser Tag 🔦", self)
        action_play.triggered.connect(lambda: self.controller.play_with_pet())
        context_menu.addAction(action_play)
        
        action_pet = QAction("Pet Pet 🖐️", self)
        action_pet.triggered.connect(lambda: self.controller.pet_companion())
        context_menu.addAction(action_pet)
        
        # Sleep toggle text
        sleep_txt = "Wake Up ☀️" if self.controller.stats.is_sleeping else "Put to Sleep 🌙"
        action_sleep = QAction(sleep_txt, self)
        action_sleep.triggered.connect(self.controller.toggle_sleep)
        context_menu.addAction(action_sleep)
        
        context_menu.addSeparator()
        
        # UI overlays
        action_stats = QAction("Stats Dashboard 📊", self)
        action_stats.triggered.connect(self.open_dashboard)
        context_menu.addAction(action_stats)
        
        action_settings = QAction("Settings ⚙️", self)
        action_settings.triggered.connect(self.open_settings)
        context_menu.addAction(action_settings)
        
        context_menu.addSeparator()
        
        action_exit = QAction("Exit App 🚪", self)
        action_exit.triggered.connect(self.close_app)
        context_menu.addAction(action_exit)
        
        context_menu.exec(event.globalPos())

    def trigger_food_drop(self):
        if self.controller.stats.is_sleeping:
            self.show_thought("Zzz... (sleeping)")
            return
        if self.food_active:
            return # one cookie at a time
            
        self.food_active = True
        self.food_y = -100.0  # Fall from higher up
        # Spawn food horizontally randomized near center
        self.food_x = 0.0
        
        self.controller.set_state(PetState.EATING)
        self.show_thought("Ooh! Food! 🍪")

    def open_dashboard(self):
        # Open or bring to front the stats overlay
        if not self.dashboard:
            self.dashboard = StatsDashboard(self.controller.stats)
            
        # Position right beside the pet
        geom = self.geometry()
        db_x = geom.x() - self.dashboard.width() - 10
        # If hits left side of screen, position on the right side
        if db_x < self.screen().availableGeometry().x():
            db_x = geom.x() + geom.width() + 10
            
        self.dashboard.move(db_x, geom.y() + geom.height() - self.dashboard.height())
        self.dashboard.show()
        self.dashboard.activateWindow()

    def open_settings(self):
        settings_dialog = SettingsDialog(self.controller.stats, self)
        # Position settings in the center of the screen
        screen_geom = self.screen().availableGeometry()
        s_x = int(screen_geom.x() + (screen_geom.width() - settings_dialog.width()) / 2)
        s_y = int(screen_geom.y() + (screen_geom.height() - settings_dialog.height()) / 2)
        settings_dialog.move(s_x, s_y)
        
        if settings_dialog.exec() == QDialog.DialogCode.Accepted:
            # Settings saved, reload size/skin and save state
            size_scale = 1.0
            if self.controller.stats.size == "small":
                size_scale = 0.75
            elif self.controller.stats.size == "large":
                size_scale = 1.3
                
            self.resize(int(self.base_width * size_scale), int(self.base_height * size_scale))
            self.controller.save()
            self.controller.stats_updated.emit()
            self.show_thought("Settings updated! ✨")

    def close_app(self):
        self.bubble.close()
        if self.dashboard:
            self.dashboard.close()
        self.controller.shutdown()
        self.close()
        # Force terminate QApp loop
        from PyQt6.QtWidgets import QApplication
        QApplication.quit()
