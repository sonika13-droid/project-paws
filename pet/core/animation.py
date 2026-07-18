import math
import random
from PyQt6.QtCore import Qt, QPointF, QRectF
from PyQt6.QtGui import QPainter, QColor, QBrush, QPen, QPainterPath, QFont
from pet.core.brain import PetState

class PetRenderer:
    def __init__(self):
        # Cache for animations
        self.zs = []  # list of [x, y, scale, alpha, character] for Zzz animations
        self.last_z_time = 0

    def draw_pet(self, painter: QPainter, width: int, height: int, state: str, 
                 direction: int, stats, tick: int, local_mouse_pos: QPointF = None):
        """
        Draws the pet procedurally based on skin type, stats, and behavior state.
        
        Args:
            painter: The QPainter instance.
            width: Width of the widget area.
            height: Height of the widget area.
            state: The current PetState (idle, walk, etc.).
            direction: Facing direction: 1 for right, -1 for left.
            stats: The PetStats instance.
            tick: Animation tick counter (60 ticks = ~1 second).
            local_mouse_pos: Mouse position relative to the pet widget center.
        """
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        
        # Determine center and dimensions
        cx = width / 2.0
        cy = height * 0.65  # Base ground is lower in the frame
        
        # Get skin type
        skin = stats.skin.lower()
        
        # Apply scaling based on size setting
        size_scale = 1.0
        if stats.size == "small":
            size_scale = 0.75
        elif stats.size == "large":
            size_scale = 1.3
            
        painter.save()
        painter.translate(cx, cy)
        painter.scale(size_scale, size_scale)
        
        # Mirror horizontally if facing left
        if direction == -1:
            painter.scale(-1.0, 1.0)
            # Adjust mouse coordinates for flipped system
            if local_mouse_pos:
                local_mouse_pos = QPointF(-local_mouse_pos.x(), local_mouse_pos.y())
                
        # Draw shadow
        self._draw_shadow(painter, state, tick)
        
        # Delegate drawing to specific skin methods
        if skin == "dog":
            self._draw_dog(painter, state, stats, tick, local_mouse_pos)
        elif skin == "slime":
            self._draw_slime(painter, state, stats, tick, local_mouse_pos)
        elif skin == "bat":
            self._draw_bat(painter, state, stats, tick, local_mouse_pos)
        elif skin == "cockatiel":
            self._draw_cockatiel(painter, state, stats, tick, local_mouse_pos)
        else:  # default "cat"
            self._draw_cat(painter, state, stats, tick, local_mouse_pos)
            
        # Draw sleeping Zzz bubbles if sleeping
        if state == PetState.SLEEP or stats.is_sleeping:
            self._update_and_draw_zzz(painter, tick)
            
        painter.restore()

    def _draw_shadow(self, painter: QPainter, state: str, tick: int):
        painter.save()
        # Shadow changes size based on breathing/bouncing and height (falling)
        shadow_w = 70.0
        shadow_h = 10.0
        
        # Shrink shadow if falling/jumping
        h_offset = 0.0
        if state == PetState.FALLING:
            shadow_w *= 0.6
            shadow_h *= 0.6
        elif state == PetState.WALK:
            # Shadow wiggles a bit
            shadow_w += math.sin(tick * 0.15) * 4.0
        else: # IDLE/SLEEP breathing
            shadow_w += math.cos(tick * 0.08) * 2.0
            
        # Soft dark semi-transparent black
        painter.setBrush(QBrush(QColor(0, 0, 0, 40)))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(QPointF(0, 15.0), shadow_w / 2.0, shadow_h / 2.0)
        painter.restore()

    def _draw_cat(self, painter: QPainter, state: str, stats, tick: int, mouse_pos: QPointF):
        # Color definitions
        body_color = QColor("#374151")      # Sleek Charcoal Grey
        belly_color = QColor("#F3F4F6")     # Light Cream White
        inner_ear_color = QColor("#FCA5A5") # Pastel Pink
        eye_color = QColor("#A3E635")       # Radiant Lime Green
        pupil_color = QColor("#111827")     # Dark Slate Grey
        
        # Breathing / Bouncing modifiers
        bob_y = 0.0
        stretch_y = 1.0
        stretch_x = 1.0
        tail_angle = 0.0
        ear_droop = 0.0
        
        if state == PetState.SLEEP:
            bob_y = math.sin(tick * 0.05) * 1.5
            stretch_y = 0.85 + math.sin(tick * 0.05) * 0.02
            stretch_x = 1.15 - math.sin(tick * 0.05) * 0.02
            tail_angle = -10 + math.sin(tick * 0.03) * 5
            ear_droop = 8.0
        elif state == PetState.WALK:
            bob_y = -abs(math.sin(tick * 0.15)) * 4.0
            stretch_y = 1.0 + math.sin(tick * 0.15) * 0.05
            stretch_x = 1.0 - math.sin(tick * 0.15) * 0.03
            tail_angle = math.sin(tick * 0.2) * 15
        elif state == PetState.DRAGGED:
            stretch_y = 1.25
            stretch_x = 0.85
            tail_angle = math.sin(tick * 0.3) * 25
            bob_y = -10.0
        elif state == PetState.FALLING:
            stretch_y = 1.3
            stretch_x = 0.75
            tail_angle = math.sin(tick * 0.4) * 35
        elif state == PetState.CHASE_CURSOR:
            # Run/pant bounce
            bob_y = -abs(math.sin(tick * 0.25)) * 6.0
            stretch_y = 0.95 + math.sin(tick * 0.25) * 0.08
            tail_angle = math.sin(tick * 0.4) * 20
        else: # IDLE
            bob_y = math.sin(tick * 0.08) * 1.0
            stretch_y = 1.0 + math.sin(tick * 0.08) * 0.01
            tail_angle = math.sin(tick * 0.06) * 8
            
        # Draw tail
        painter.save()
        painter.translate(-22, -5 + bob_y)
        painter.rotate(180 + tail_angle)
        painter.setPen(QPen(body_color, 8, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))
        tail_path = QPainterPath()
        tail_path.moveTo(0, 0)
        # S-curve tail
        tail_path.cubicTo(-10, -5, -20, 10, -30, 0)
        painter.drawPath(tail_path)
        painter.restore()
        
        # Draw back paws (if walking)
        if state == PetState.WALK:
            paw_offset = math.sin(tick * 0.15) * 8
            painter.setBrush(QBrush(body_color))
            painter.setPen(Qt.PenStyle.NoPen)
            # Left back paw
            painter.drawEllipse(QRectF(-18 - paw_offset, 8, 8, 8))
            # Right back paw
            painter.drawEllipse(QRectF(8 + paw_offset, 8, 8, 8))

        # Draw main body
        painter.save()
        painter.translate(0, bob_y)
        painter.scale(stretch_x, stretch_y)
        
        # Body shape
        painter.setBrush(QBrush(body_color))
        painter.setPen(Qt.PenStyle.NoPen)
        # Main round body
        painter.drawEllipse(QRectF(-25, -22, 50, 35))
        # White belly patch
        painter.setBrush(QBrush(belly_color))
        painter.drawEllipse(QRectF(-14, -16, 28, 24))
        painter.restore()
        
        # Draw head
        painter.save()
        # Head bobs slightly differently
        head_bob = bob_y
        if state == PetState.WALK:
            head_bob += math.cos(tick * 0.15) * 1.5
        elif state == PetState.SLEEP:
            head_bob += bob_y * 0.8
        else:
            head_bob += bob_y * 0.5
            
        painter.translate(0, -22 + head_bob)
        
        # 1. Ears
        painter.save()
        painter.setPen(Qt.PenStyle.NoPen)
        
        # Left Ear
        painter.save()
        painter.translate(-15, -12)
        painter.rotate(-15 + ear_droop)
        left_ear = QPainterPath()
        left_ear.moveTo(0, 0)
        left_ear.lineTo(-8, -16)
        left_ear.lineTo(8, -8)
        left_ear.closeSubpath()
        painter.setBrush(QBrush(body_color))
        painter.drawPath(left_ear)
        
        # Inner left ear
        left_inner = QPainterPath()
        left_inner.moveTo(-1, -2)
        left_inner.lineTo(-6, -12)
        left_inner.lineTo(5, -7)
        left_inner.closeSubpath()
        painter.setBrush(QBrush(inner_ear_color))
        painter.drawPath(left_inner)
        painter.restore()
        
        # Right Ear
        painter.save()
        painter.translate(15, -12)
        painter.rotate(15 - ear_droop)
        right_ear = QPainterPath()
        right_ear.moveTo(0, 0)
        right_ear.lineTo(8, -16)
        right_ear.lineTo(-8, -8)
        right_ear.closeSubpath()
        painter.setBrush(QBrush(body_color))
        painter.drawPath(right_ear)
        
        # Inner right ear
        right_inner = QPainterPath()
        right_inner.moveTo(1, -2)
        right_inner.lineTo(6, -12)
        right_inner.lineTo(-5, -7)
        right_inner.closeSubpath()
        painter.setBrush(QBrush(inner_ear_color))
        painter.drawPath(right_inner)
        painter.restore()
        
        painter.restore()
        
        # 2. Main Head Shape
        painter.setBrush(QBrush(body_color))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(QRectF(-20, -16, 40, 30))
        
        # 3. Eyes
        eye_y = -3.0
        eye_spacing = 8.0
        eye_w = 9.0
        eye_h = 9.0
        
        # Eye state checks
        if state == PetState.SLEEP:
            # Curved sleeping lines
            painter.setPen(QPen(QColor("#111827"), 1.8, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
            # Left closed eye
            painter.drawArc(QRectF(-eye_spacing - eye_w, eye_y - 2, eye_w, eye_h - 2), 0, 180 * 16)
            # Right closed eye
            painter.drawArc(QRectF(eye_spacing, eye_y - 2, eye_w, eye_h - 2), 0, 180 * 16)
        elif state in [PetState.DRAGGED, PetState.FALLING]:
            # Dizzy X's or wide circles
            painter.setPen(QPen(QColor("#111827"), 2.0))
            # Draw X's
            # Left eye X
            painter.drawLine(int(-eye_spacing - eye_w + 1), int(eye_y - 2), int(-eye_spacing - 1), int(eye_y + eye_h - 4))
            painter.drawLine(int(-eye_spacing - eye_w + 1), int(eye_y + eye_h - 4), int(-eye_spacing - 1), int(eye_y - 2))
            # Right eye X
            painter.drawLine(int(eye_spacing + 1), int(eye_y - 2), int(eye_spacing + eye_w - 1), int(eye_y + eye_h - 4))
            painter.drawLine(int(eye_spacing + 1), int(eye_y + eye_h - 4), int(eye_spacing + eye_w - 1), int(eye_y - 2))
        else:
            # Normal open eyes with mouse-cursor tracking pupils
            painter.setBrush(QBrush(eye_color))
            painter.drawEllipse(QRectF(-eye_spacing - eye_w, eye_y, eye_w, eye_h))
            painter.drawEllipse(QRectF(eye_spacing, eye_y, eye_w, eye_h))
            
            # Eye Tracking logic
            pupil_dx = 0.0
            pupil_dy = 0.0
            if mouse_pos:
                # Calculate vector to mouse pos relative to pet head
                dx = mouse_pos.x()
                dy = mouse_pos.y() - (-22)
                dist = math.hypot(dx, dy)
                if dist > 0.1:
                    # Clamp pupil offset to 1.8 pixels
                    max_offset = 1.8
                    pupil_dx = (dx / dist) * max_offset
                    pupil_dy = (dy / dist) * max_offset
            
            # Blink logic: blink every 4-5 seconds (approx. 240-300 ticks) for 8 ticks
            is_blinking = (tick % 280) < 10
            
            if is_blinking:
                # White or body color overlay to show closed eye
                painter.setBrush(QBrush(body_color))
                painter.drawEllipse(QRectF(-eye_spacing - eye_w - 0.5, eye_y - 0.5, eye_w + 1, eye_h + 1))
                painter.drawEllipse(QRectF(eye_spacing - 0.5, eye_y - 0.5, eye_w + 1, eye_h + 1))
                painter.setPen(QPen(pupil_color, 1.5, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
                painter.drawLine(int(-eye_spacing - eye_w + 1), int(eye_y + eye_h/2), int(-eye_spacing - 1), int(eye_y + eye_h/2))
                painter.drawLine(int(eye_spacing + 1), int(eye_y + eye_h/2), int(eye_spacing + eye_w - 1), int(eye_y + eye_h/2))
            else:
                # Draw Pupils
                painter.setBrush(QBrush(pupil_color))
                p_w, p_h = 3.5, 5.0  # Cat slit/oval pupils
                
                # Expand pupils if happy/excited (stats.happiness > 70)
                if stats.happiness > 75.0:
                    p_w, p_h = 4.5, 4.5
                    
                painter.drawEllipse(QRectF(-eye_spacing - eye_w/2.0 - p_w/2.0 + pupil_dx, 
                                           eye_y + eye_h/2.0 - p_h/2.0 + pupil_dy, p_w, p_h))
                painter.drawEllipse(QRectF(eye_spacing + eye_w/2.0 - p_w/2.0 + pupil_dx, 
                                           eye_y + eye_h/2.0 - p_h/2.0 + pupil_dy, p_w, p_h))
                
                # Small white highlight
                painter.setBrush(QBrush(QColor("#FFFFFF")))
                painter.drawEllipse(QRectF(-eye_spacing - eye_w/2.0 - p_w/2.0 + pupil_dx - 0.8, 
                                           eye_y + eye_h/2.0 - p_h/2.0 + pupil_dy - 0.8, 1.2, 1.2))
                painter.drawEllipse(QRectF(eye_spacing + eye_w/2.0 - p_w/2.0 + pupil_dx - 0.8, 
                                           eye_y + eye_h/2.0 - p_h/2.0 + pupil_dy - 0.8, 1.2, 1.2))

        # 4. Nose & Whiskers
        painter.setBrush(QBrush(QColor("#F87171"))) # Cute pink nose
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(QRectF(-2.0, 2.0, 4.0, 2.8))
        
        # Whiskers
        painter.setPen(QPen(QColor("#E5E7EB"), 1.2)) # Soft grey whiskers
        # Left Whiskers
        painter.drawLine(-16, 2, -26, 0)
        painter.drawLine(-16, 4, -27, 4)
        # Right Whiskers
        painter.drawLine(16, 2, 26, 0)
        painter.drawLine(16, 4, 27, 4)
        
        # 5. Mouth
        painter.setPen(QPen(QColor("#111827"), 1.2, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
        if state == PetState.EATING:
            # Open mouth eating
            eat_w = 4.0 + math.sin(tick * 0.4) * 2.0
            painter.setBrush(QBrush(QColor("#FB7185")))
            painter.drawEllipse(QRectF(-eat_w/2, 4.5, eat_w, eat_w))
        else:
            # Cute w mouth
            mouth_path = QPainterPath()
            mouth_path.moveTo(-2.5, 4.5)
            mouth_path.quadTo(-1.25, 6.0, 0, 4.8)
            mouth_path.quadTo(1.25, 6.0, 2.5, 4.5)
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawPath(mouth_path)
            
        painter.restore()
        
        # Draw front paws
        painter.save()
        painter.setBrush(QBrush(body_color))
        painter.setPen(Qt.PenStyle.NoPen)
        if state == PetState.WALK:
            paw_offset = math.cos(tick * 0.15) * 8
            # Left front paw
            painter.drawEllipse(QRectF(-12 + paw_offset, bob_y + 8, 8, 8))
            # Right front paw
            painter.drawEllipse(QRectF(4 - paw_offset, bob_y + 8, 8, 8))
        elif state == PetState.SLEEP:
            # Curled up, paws hidden or simple tuck
            painter.drawEllipse(QRectF(-14, bob_y + 4, 8, 6))
            painter.drawEllipse(QRectF(6, bob_y + 4, 8, 6))
        elif state in [PetState.DRAGGED, PetState.FALLING]:
            # Flailing paws
            flail = math.sin(tick * 0.5) * 4
            painter.drawEllipse(QRectF(-16 + flail, bob_y + 10, 8, 8))
            painter.drawEllipse(QRectF(8 - flail, bob_y + 10, 8, 8))
        else:
            # IDLE standard stance
            painter.drawEllipse(QRectF(-12, bob_y + 8, 8, 8))
            painter.drawEllipse(QRectF(4, bob_y + 8, 8, 8))
        painter.restore()

    def _draw_dog(self, painter: QPainter, state: str, stats, tick: int, mouse_pos: QPointF):
        # Color definitions
        body_color = QColor("#D97706")      # Amber Brown
        belly_color = QColor("#F9FAFB")     # White belly
        ear_color = QColor("#78350F")       # Dark Chocolate Brown
        eye_color = QColor("#1F2937")       # Dark charcoal
        tongue_color = QColor("#FDA4AF")    # Light red pink
        
        # Breathing / Bouncing modifiers
        bob_y = 0.0
        stretch_y = 1.0
        stretch_x = 1.0
        tail_angle = 0.0
        ear_angle = 0.0
        
        if state == PetState.SLEEP:
            bob_y = math.sin(tick * 0.05) * 1.5
            stretch_y = 0.82 + math.sin(tick * 0.05) * 0.02
            stretch_x = 1.18 - math.sin(tick * 0.05) * 0.02
            tail_angle = -5 + math.sin(tick * 0.03) * 3
            ear_angle = 12.0
        elif state == PetState.WALK:
            bob_y = -abs(math.sin(tick * 0.15)) * 4.5
            stretch_y = 1.0 + math.sin(tick * 0.15) * 0.06
            stretch_x = 1.0 - math.sin(tick * 0.15) * 0.04
            tail_angle = math.sin(tick * 0.35) * 35  # Fast wag when walking
        elif state in [PetState.DRAGGED, PetState.FALLING]:
            stretch_y = 1.2
            stretch_x = 0.8
            tail_angle = math.sin(tick * 0.5) * 40
            bob_y = -10.0
            ear_angle = -20.0
        elif state == PetState.CHASE_CURSOR:
            bob_y = -abs(math.sin(tick * 0.25)) * 7.0
            stretch_y = 0.95 + math.sin(tick * 0.25) * 0.1
            tail_angle = math.sin(tick * 0.5) * 45  # Dog wags tail super fast!
        else: # IDLE
            bob_y = math.sin(tick * 0.08) * 1.0
            stretch_y = 1.0 + math.sin(tick * 0.08) * 0.02
            # Wag tail happy based on stats
            wag_factor = stats.happiness / 100.0
            tail_angle = math.sin(tick * 0.1 * wag_factor) * (25 * wag_factor)
            
        # Draw tail
        painter.save()
        painter.translate(-24, -4 + bob_y)
        painter.rotate(140 + tail_angle)
        painter.setBrush(QBrush(body_color))
        painter.setPen(Qt.PenStyle.NoPen)
        # Wedge tail
        dog_tail = QPainterPath()
        dog_tail.moveTo(0, -4)
        dog_tail.cubicTo(-8, -4, -16, 4, -20, 10)
        dog_tail.cubicTo(-14, 12, -6, 6, 0, 4)
        dog_tail.closeSubpath()
        painter.drawPath(dog_tail)
        painter.restore()
        
        # Draw back legs (if walking)
        if state == PetState.WALK:
            paw_offset = math.sin(tick * 0.15) * 8
            painter.setBrush(QBrush(body_color))
            painter.setPen(Qt.PenStyle.NoPen)
            painter.drawEllipse(QRectF(-18 - paw_offset, 9, 8, 8))
            painter.drawEllipse(QRectF(8 + paw_offset, 9, 8, 8))

        # Draw body
        painter.save()
        painter.translate(0, bob_y)
        painter.scale(stretch_x, stretch_y)
        
        painter.setBrush(QBrush(body_color))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(QRectF(-26, -20, 52, 34)) # Slightly longer body than cat
        
        # Belly
        painter.setBrush(QBrush(belly_color))
        painter.drawEllipse(QRectF(-15, -15, 30, 24))
        painter.restore()
        
        # Draw head
        painter.save()
        head_bob = bob_y
        if state == PetState.WALK:
            head_bob += math.cos(tick * 0.15) * 1.5
        elif state == PetState.SLEEP:
            head_bob += bob_y * 0.8
        else:
            head_bob += bob_y * 0.5
            
        painter.translate(0, -22 + head_bob)
        
        # Floppy ears (drawn behind/beside head)
        painter.save()
        painter.setBrush(QBrush(ear_color))
        painter.setPen(Qt.PenStyle.NoPen)
        
        # Left Floppy Ear
        painter.save()
        painter.translate(-16, -10)
        left_ear_bounce = ear_angle + (math.sin(tick * 0.15) * 5 if state == PetState.WALK else 0)
        painter.rotate(-10 + left_ear_bounce)
        painter.drawRoundedRect(QRectF(-6, 0, 10, 20), 5, 5)
        painter.restore()
        
        # Right Floppy Ear
        painter.save()
        painter.translate(16, -10)
        right_ear_bounce = -ear_angle + (math.cos(tick * 0.15) * 5 if state == PetState.WALK else 0)
        painter.rotate(10 + right_ear_bounce)
        painter.drawRoundedRect(QRectF(-4, 0, 10, 20), 5, 5)
        painter.restore()
        
        painter.restore()
        
        # Main Head
        painter.setBrush(QBrush(body_color))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(QRectF(-18, -14, 36, 28))
        # White snout patch
        painter.setBrush(QBrush(belly_color))
        painter.drawEllipse(QRectF(-10, -2, 20, 12))
        
        # Eyes
        eye_y = -3.0
        eye_spacing = 6.0
        eye_w = 7.0
        eye_h = 7.0
        
        if state == PetState.SLEEP:
            painter.setPen(QPen(QColor("#111827"), 1.8, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
            painter.drawArc(QRectF(-eye_spacing - eye_w, eye_y, eye_w, eye_h - 2), 0, 180 * 16)
            painter.drawArc(QRectF(eye_spacing, eye_y, eye_w, eye_h - 2), 0, 180 * 16)
        elif state in [PetState.DRAGGED, PetState.FALLING]:
            # Dizzy eyes
            painter.setPen(QPen(QColor("#111827"), 1.8))
            painter.drawLine(int(-eye_spacing - eye_w), int(eye_y), int(-eye_spacing), int(eye_y + eye_h))
            painter.drawLine(int(-eye_spacing - eye_w), int(eye_y + eye_h), int(-eye_spacing), int(eye_y))
            painter.drawLine(int(eye_spacing), int(eye_y), int(eye_spacing + eye_w), int(eye_y + eye_h))
            painter.drawLine(int(eye_spacing), int(eye_y + eye_h), int(eye_spacing + eye_w), int(eye_y))
        else:
            # Open eyes
            painter.setBrush(QBrush(eye_color))
            painter.drawEllipse(QRectF(-eye_spacing - eye_w, eye_y, eye_w, eye_h))
            painter.drawEllipse(QRectF(eye_spacing, eye_y, eye_w, eye_h))
            
            # Eye tracking
            pupil_dx, pupil_dy = 0.0, 0.0
            if mouse_pos:
                dx = mouse_pos.x()
                dy = mouse_pos.y() - (-22)
                dist = math.hypot(dx, dy)
                if dist > 0.1:
                    pupil_dx = (dx / dist) * 1.5
                    pupil_dy = (dy / dist) * 1.5
                    
            # Pupils / Highlight
            painter.setBrush(QBrush(QColor("#FFFFFF")))
            painter.drawEllipse(QRectF(-eye_spacing - eye_w/2.0 - 1.0 + pupil_dx, eye_y + eye_h/2.0 - 2.0 + pupil_dy, 2.0, 2.0))
            painter.drawEllipse(QRectF(eye_spacing + eye_w/2.0 - 1.0 + pupil_dx, eye_y + eye_h/2.0 - 2.0 + pupil_dy, 2.0, 2.0))

        # Nose
        painter.setBrush(QBrush(QColor("#111827")))
        painter.drawEllipse(QRectF(-2.5, -2.5, 5.0, 3.5))
        
        # Mouth & Tongue
        if state == PetState.EATING or state == PetState.CHASE_CURSOR or (state == PetState.IDLE and stats.happiness > 60):
            # Panting tongue!
            pant = math.sin(tick * 0.3) * 1.5 if state == PetState.CHASE_CURSOR else 0
            painter.setBrush(QBrush(tongue_color))
            painter.drawRoundedRect(QRectF(-2.5, 1.0, 5.0, 7.0 + pant), 2, 2)
            # Center tongue crease line
            painter.setPen(QPen(QColor("#E11D48"), 0.8))
            painter.drawLine(0, 1, 0, int(5 + pant))
        else:
            # Soft happy smile
            painter.setPen(QPen(QColor("#111827"), 1.2, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
            mouth_path = QPainterPath()
            mouth_path.moveTo(-2.5, 2.0)
            mouth_path.quadTo(-1.25, 3.5, 0, 2.2)
            mouth_path.quadTo(1.25, 3.5, 2.5, 2.0)
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawPath(mouth_path)
            
        painter.restore()
        
        # Draw front paws
        painter.save()
        painter.setBrush(QBrush(body_color))
        painter.setPen(Qt.PenStyle.NoPen)
        if state == PetState.WALK:
            paw_offset = math.cos(tick * 0.15) * 8
            painter.drawEllipse(QRectF(-12 + paw_offset, bob_y + 9, 8, 8))
            painter.drawEllipse(QRectF(4 - paw_offset, bob_y + 9, 8, 8))
        elif state == PetState.SLEEP:
            painter.drawEllipse(QRectF(-14, bob_y + 5, 8, 6))
            painter.drawEllipse(QRectF(6, bob_y + 5, 8, 6))
        elif state in [PetState.DRAGGED, PetState.FALLING]:
            flail = math.sin(tick * 0.5) * 4
            painter.drawEllipse(QRectF(-16 + flail, bob_y + 11, 8, 8))
            painter.drawEllipse(QRectF(8 - flail, bob_y + 11, 8, 8))
        else:
            painter.drawEllipse(QRectF(-11, bob_y + 9, 8, 8))
            painter.drawEllipse(QRectF(3, bob_y + 9, 8, 8))
        painter.restore()

    def _draw_slime(self, painter: QPainter, state: str, stats, tick: int, mouse_pos: QPointF):
        # Color definitions
        slime_color = QColor(6, 182, 212, 180)     # Translucent Cyan (Alpha 180)
        core_color = QColor(103, 232, 249, 210)    # Core highlighter cyan
        eye_color = QColor("#111827")
        blush_color = QColor(244, 63, 94, 150)     # Pink blush
        
        # Breathing / Squishing parameters
        scale_x = 1.0
        scale_y = 1.0
        y_offset = 0.0
        
        if state == PetState.SLEEP:
            scale_x = 1.15 + math.sin(tick * 0.05) * 0.04
            scale_y = 0.75 - math.sin(tick * 0.05) * 0.04
            y_offset = 5.0
        elif state == PetState.WALK:
            # Bouncing squeeze
            bounce = abs(math.sin(tick * 0.15))
            scale_x = 1.1 - bounce * 0.2
            scale_y = 0.9 + bounce * 0.3
            y_offset = -bounce * 10.0
        elif state == PetState.CHASE_CURSOR:
            # Extreme jump wiggling
            bounce = abs(math.sin(tick * 0.25))
            scale_x = 1.2 - bounce * 0.3
            scale_y = 0.8 + bounce * 0.4
            y_offset = -bounce * 15.0
        elif state in [PetState.DRAGGED, PetState.FALLING]:
            scale_x = 0.75
            scale_y = 1.3
            y_offset = -5.0
        else: # IDLE breathing
            scale_x = 1.0 + math.sin(tick * 0.07) * 0.03
            scale_y = 1.0 - math.sin(tick * 0.07) * 0.03
            
        painter.save()
        painter.translate(0, y_offset)
        painter.scale(scale_x, scale_y)
        
        # Draw Main Slime Body (using custom QPainterPath for teardrop squish)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QBrush(slime_color))
        
        body = QPainterPath()
        # Draw teardrop slime shape
        body.moveTo(0, -32)
        body.cubicTo(12, -32, 28, -16, 28, 5)
        body.cubicTo(28, 18, 15, 18, 0, 18)
        body.cubicTo(-15, 18, -28, 18, -28, 5)
        body.cubicTo(-28, -16, -12, -32, 0, -32)
        body.closeSubpath()
        painter.drawPath(body)
        
        # Inner Core
        painter.setBrush(QBrush(core_color))
        core = QPainterPath()
        core.moveTo(0, -24)
        core.cubicTo(8, -24, 18, -12, 18, 5)
        core.cubicTo(18, 12, 10, 12, 0, 12)
        core.cubicTo(-10, 12, -18, 12, -18, 5)
        core.cubicTo(-18, -12, -8, -24, 0, -24)
        core.closeSubpath()
        painter.drawPath(core)
        
        # Eyes
        eye_y = -3.0
        eye_spacing = 7.0
        eye_r = 4.5
        
        if state == PetState.SLEEP:
            painter.setPen(QPen(eye_color, 1.8, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
            painter.drawArc(QRectF(-eye_spacing - eye_r, eye_y, eye_r * 2, eye_r * 2), 0, 180 * 16)
            painter.drawArc(QRectF(eye_spacing - eye_r, eye_y, eye_r * 2, eye_r * 2), 0, 180 * 16)
        elif state in [PetState.DRAGGED, PetState.FALLING]:
            # Dizzy spiral / open eyes
            painter.setBrush(QBrush(eye_color))
            painter.drawEllipse(QPointF(-eye_spacing, eye_y + eye_r/2), eye_r, eye_r)
            painter.drawEllipse(QPointF(eye_spacing, eye_y + eye_r/2), eye_r, eye_r)
            
            # Dizzy line
            painter.setPen(QPen(QColor("#FFFFFF"), 0.8))
            painter.drawArc(QRectF(-eye_spacing - 2, eye_y, 4, 4), 0, 360 * 16)
            painter.drawArc(QRectF(eye_spacing - 2, eye_y, 4, 4), 0, 360 * 16)
        else:
            # Eyes track mouse
            painter.setBrush(QBrush(eye_color))
            painter.drawEllipse(QPointF(-eye_spacing, eye_y + eye_r/2), eye_r, eye_r)
            painter.drawEllipse(QPointF(eye_spacing, eye_y + eye_r/2), eye_r, eye_r)
            
            # Eye highlights looking at cursor
            pupil_dx, pupil_dy = 0.0, 0.0
            if mouse_pos:
                dx = mouse_pos.x()
                dy = mouse_pos.y() - (-2)
                dist = math.hypot(dx, dy)
                if dist > 0.1:
                    pupil_dx = (dx / dist) * 1.2
                    pupil_dy = (dy / dist) * 1.2
                    
            painter.setBrush(QBrush(QColor("#FFFFFF")))
            painter.drawEllipse(QRectF(-eye_spacing - 1.0 + pupil_dx, eye_y + eye_r/2 - 1.0 + pupil_dy, 2.0, 2.0))
            painter.drawEllipse(QRectF(eye_spacing - 1.0 + pupil_dx, eye_y + eye_r/2 - 1.0 + pupil_dy, 2.0, 2.0))
            
        # Blush (pink cheeks)
        painter.setBrush(QBrush(blush_color))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(QRectF(-eye_spacing - 6, eye_y + 5, 5, 3))
        painter.drawEllipse(QRectF(eye_spacing + 1, eye_y + 5, 5, 3))
        
        # Mouth
        painter.setPen(QPen(eye_color, 1.2, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        if state == PetState.EATING:
            eat_h = 3.0 + math.sin(tick * 0.4) * 2.0
            painter.setBrush(QBrush(QColor("#FB7185")))
            painter.drawEllipse(QRectF(-2.0, 2.5, 4.0, eat_h))
        else:
            # Cute smile mouth "v" or "w"
            mouth = QPainterPath()
            mouth.moveTo(-2.0, 3.5)
            mouth.quadTo(0, 5.0, 2.0, 3.5)
            painter.drawPath(mouth)
            
        painter.restore()

    def _draw_bat(self, painter: QPainter, state: str, stats, tick: int, mouse_pos: QPointF):
        # Color definitions
        body_color = QColor("#2E1065")      # Deep Dark Violet
        belly_color = QColor("#4B5563")     # Soft Grey Belly
        wing_color = QColor("#1E1B4B")      # Midnight Blue Wings
        inner_ear_color = QColor("#FDA4AF") # Pink
        eye_color = QColor("#E9D5FF")       # Soft Light Purple Eyes
        pupil_color = QColor("#111827")     # Dark Pupil
        fangs_color = QColor("#FFFFFF")     # White Fangs
        
        # Hovering/Flapping animation parameters based on state
        bob_y = 0.0
        flap_angle = 0.0
        stretch_x = 1.0
        stretch_y = 1.0
        
        if state == PetState.SLEEP:
            # When sleeping, the bat hangs/rests (no bobbing, wings folded)
            bob_y = 5.0
            flap_angle = 75.0  # Folded wings down
            stretch_x = 0.9
            stretch_y = 1.1
        elif state in [PetState.DRAGGED, PetState.FALLING]:
            # Rapid wing flailing, stretching
            flap_angle = math.sin(tick * 0.45) * 35.0
            bob_y = -8.0
            stretch_x = 0.85
            stretch_y = 1.25
        elif state == PetState.WALK:
            # Active flight bobbing and flapping
            bob_y = -10.0 + math.sin(tick * 0.15) * 6.0
            flap_angle = math.sin(tick * 0.25) * 25.0
        elif state == PetState.CHASE_CURSOR:
            # Fast chase flapping
            bob_y = -12.0 + math.sin(tick * 0.25) * 8.0
            flap_angle = math.sin(tick * 0.35) * 30.0
        else:  # IDLE
            # Gentle hover bobbing and slow flap
            bob_y = -8.0 + math.sin(tick * 0.08) * 4.0
            flap_angle = math.sin(tick * 0.08) * 12.0
            
        # Draw Wings (drawn behind/beside body, so we draw them first!)
        if state != PetState.SLEEP:
            # Left Wing
            painter.save()
            painter.translate(-12, -8 + bob_y)
            painter.rotate(flap_angle)
            painter.setBrush(QBrush(wing_color))
            painter.setPen(Qt.PenStyle.NoPen)
            
            left_wing = QPainterPath()
            left_wing.moveTo(0, 0)
            left_wing.cubicTo(-15, -15, -35, -10, -45, 5)
            left_wing.quadTo(-30, 0, -25, 8)
            left_wing.quadTo(-20, 2, -15, 6)
            left_wing.quadTo(-8, -2, 0, 0)
            left_wing.closeSubpath()
            painter.drawPath(left_wing)
            painter.restore()
            
            # Right Wing (mirrored using X scale flip)
            painter.save()
            painter.scale(-1, 1)  # Mirrors X coordinates
            painter.translate(-12, -8 + bob_y)
            painter.rotate(flap_angle)
            painter.setBrush(QBrush(wing_color))
            painter.setPen(Qt.PenStyle.NoPen)
            
            # Use same path (it gets mirrored automatically!)
            painter.drawPath(left_wing)
            painter.restore()
        else:
            # Sleeping wings wrapped around body like a cocoon/cape
            # Left folded wing
            painter.save()
            painter.translate(-10, -8 + bob_y)
            painter.rotate(flap_angle)
            painter.setBrush(QBrush(wing_color))
            painter.setPen(Qt.PenStyle.NoPen)
            
            left_wing_sleep = QPainterPath()
            left_wing_sleep.moveTo(0, 0)
            left_wing_sleep.cubicTo(-8, 5, -12, 18, -14, 25)
            left_wing_sleep.quadTo(-8, 28, 0, 25)
            left_wing_sleep.closeSubpath()
            painter.drawPath(left_wing_sleep)
            painter.restore()
            
            # Right folded wing
            painter.save()
            painter.scale(-1, 1)
            painter.translate(-10, -8 + bob_y)
            painter.rotate(flap_angle)
            painter.setBrush(QBrush(wing_color))
            painter.setPen(Qt.PenStyle.NoPen)
            painter.drawPath(left_wing_sleep)
            painter.restore()

        # Draw Main Body
        painter.save()
        painter.translate(0, bob_y)
        painter.scale(stretch_x, stretch_y)
        
        painter.setBrush(QBrush(body_color))
        painter.setPen(Qt.PenStyle.NoPen)
        # Main round body
        painter.drawEllipse(QRectF(-20, -18, 40, 28))
        
        # Soft belly patch
        painter.setBrush(QBrush(belly_color))
        painter.drawEllipse(QRectF(-11, -13, 22, 18))
        painter.restore()

        # Draw Head
        painter.save()
        head_bob = bob_y
        if state == PetState.WALK:
            head_bob += math.cos(tick * 0.15) * 1.5
        elif state == PetState.SLEEP:
            head_bob += bob_y * 0.8
        else:
            head_bob += bob_y * 0.5
            
        painter.translate(0, -18 + head_bob)

        # Draw Pointy Ears
        painter.setPen(Qt.PenStyle.NoPen)
        
        # Left Ear
        painter.save()
        painter.translate(-10, -10)
        # Pointy triangle path
        left_ear = QPainterPath()
        left_ear.moveTo(0, 0)
        left_ear.lineTo(-8, -16)
        left_ear.lineTo(4, -8)
        left_ear.closeSubpath()
        painter.setBrush(QBrush(body_color))
        painter.drawPath(left_ear)
        
        # Left Inner Ear
        left_inner = QPainterPath()
        left_inner.moveTo(-1, -1)
        left_inner.lineTo(-6, -12)
        left_inner.lineTo(2, -6)
        left_inner.closeSubpath()
        painter.setBrush(QBrush(inner_ear_color))
        painter.drawPath(left_inner)
        painter.restore()
        
        # Right Ear (mirrored)
        painter.save()
        painter.scale(-1, 1)
        painter.translate(-10, -10)
        painter.setBrush(QBrush(body_color))
        painter.drawPath(left_ear)
        painter.setBrush(QBrush(inner_ear_color))
        painter.drawPath(left_inner)
        painter.restore()

        # Main Head shape
        painter.setBrush(QBrush(body_color))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(QRectF(-15, -12, 30, 22))

        # Eyes
        eye_y = -3.0
        eye_spacing = 5.5
        eye_w = 7.0
        eye_h = 7.0
        
        if state == PetState.SLEEP:
            painter.setPen(QPen(pupil_color, 1.5, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
            painter.drawArc(QRectF(-eye_spacing - eye_w, eye_y, eye_w, eye_h - 2), 0, 180 * 16)
            painter.drawArc(QRectF(eye_spacing, eye_y, eye_w, eye_h - 2), 0, 180 * 16)
        elif state in [PetState.DRAGGED, PetState.FALLING]:
            # Dizzy X's
            painter.setPen(QPen(pupil_color, 1.8))
            painter.drawLine(int(-eye_spacing - eye_w), int(eye_y), int(-eye_spacing), int(eye_y + eye_h))
            painter.drawLine(int(-eye_spacing - eye_w), int(eye_y + eye_h), int(-eye_spacing), int(eye_y))
            painter.drawLine(int(eye_spacing), int(eye_y), int(eye_spacing + eye_w), int(eye_y + eye_h))
            painter.drawLine(int(eye_spacing), int(eye_y + eye_h), int(eye_spacing + eye_w), int(eye_y))
        else:
            # Opaque eyes
            painter.setBrush(QBrush(eye_color))
            painter.drawEllipse(QRectF(-eye_spacing - eye_w, eye_y, eye_w, eye_h))
            painter.drawEllipse(QRectF(eye_spacing, eye_y, eye_w, eye_h))
            
            # Eye cursor tracking
            pupil_dx, pupil_dy = 0.0, 0.0
            if mouse_pos:
                dx = mouse_pos.x()
                dy = mouse_pos.y() - (-18)
                dist = math.hypot(dx, dy)
                if dist > 0.1:
                    max_offset = 1.5
                    pupil_dx = (dx / dist) * max_offset
                    pupil_dy = (dy / dist) * max_offset
                    
            # Draw Pupils
            painter.setBrush(QBrush(pupil_color))
            p_size = 3.5
            painter.drawEllipse(QRectF(-eye_spacing - eye_w/2.0 - p_size/2.0 + pupil_dx, 
                                       eye_y + eye_h/2.0 - p_size/2.0 + pupil_dy, p_size, p_size))
            painter.drawEllipse(QRectF(eye_spacing + eye_w/2.0 - p_size/2.0 + pupil_dx, 
                                       eye_y + eye_h/2.0 - p_size/2.0 + pupil_dy, p_size, p_size))

        # Nose (cute dark nose)
        painter.setBrush(QBrush(pupil_color))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(QRectF(-1.5, 1.5, 3.0, 2.0))

        # Mouth & Cute Fangs
        painter.setPen(QPen(pupil_color, 1.2, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        
        mouth_path = QPainterPath()
        mouth_path.moveTo(-2.5, 3.5)
        mouth_path.quadTo(-1.25, 4.8, 0, 3.8)
        mouth_path.quadTo(1.25, 4.8, 2.5, 3.5)
        painter.drawPath(mouth_path)
        
        if state != PetState.SLEEP:
            # Draw fangs
            painter.setBrush(QBrush(fangs_color))
            painter.setPen(Qt.PenStyle.NoPen)
            
            fang_l = [QPointF(-2.5, 3.6), QPointF(-1.5, 6.5), QPointF(-0.5, 3.7)]
            fang_r = [QPointF(0.5, 3.7), QPointF(1.5, 6.5), QPointF(2.5, 3.6)]
            
            painter.drawPolygon(fang_l)
            painter.drawPolygon(fang_r)

        painter.restore()

    def _draw_cockatiel(self, painter: QPainter, state: str, stats, tick: int, mouse_pos: QPointF):
        # Color definitions
        body_color = QColor("#9CA3AF")      # Warm Grey
        belly_color = QColor("#D1D5DB")     # Light Grey Belly
        head_color = QColor("#FDE047")      # Bright Yellow Head
        cheek_color = QColor("#F97316")     # Signature Cockatiel Orange Cheeks
        beak_color = QColor("#F59E0B")      # Orange Beak
        eye_color = QColor("#111827")       # Dark Eyes
        
        # Wing flap and body bob based on state
        bob_y = 0.0
        flap = 0.0
        waddle_x = 0.0
        
        if state == PetState.SLEEP:
            bob_y = 4.0
            flap = 70.0  # wings tucked tightly
        elif state in [PetState.DRAGGED, PetState.FALLING]:
            # Flap gently on the way down, no waddle
            flap = math.sin(tick * 0.15) * 15.0
            bob_y = -3.0
        elif state == PetState.WALK:
            # Gentle waddle side to side
            waddle_x = math.sin(tick * 0.2) * 2.0
            bob_y = math.cos(tick * 0.2) * 1.5
            flap = math.sin(tick * 0.08) * 5.0
        else: # IDLE
            # Normal calm posture
            bob_y = math.sin(tick * 0.06) * 1.2
            flap = math.sin(tick * 0.06) * 3.0

        # Draw Wings (drawn behind body)
        # Left Wing
        painter.save()
        painter.translate(-14 + waddle_x, -4 + bob_y)
        painter.rotate(flap)
        painter.setBrush(QBrush(body_color))
        painter.setPen(Qt.PenStyle.NoPen)
        
        left_wing = QPainterPath()
        left_wing.moveTo(0, 0)
        left_wing.cubicTo(-10, -5, -20, 10, -18, 22)
        left_wing.quadTo(-10, 20, 0, 10)
        left_wing.closeSubpath()
        painter.drawPath(left_wing)
        
        # White cockatiel wing stripe
        painter.setBrush(QBrush(QColor("#FFFFFF")))
        white_trim = QPainterPath()
        white_trim.moveTo(-4, 2)
        white_trim.cubicTo(-10, 0, -16, 12, -14, 18)
        white_trim.quadTo(-8, 16, -4, 8)
        white_trim.closeSubpath()
        painter.drawPath(white_trim)
        painter.restore()
        
        # Right Wing (mirrored)
        painter.save()
        painter.scale(-1, 1)
        painter.translate(-14 - waddle_x, -4 + bob_y)
        painter.rotate(flap)
        painter.setBrush(QBrush(body_color))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawPath(left_wing)
        painter.setBrush(QBrush(QColor("#FFFFFF")))
        painter.drawPath(white_trim)
        painter.restore()

        # Draw Main Body
        painter.save()
        painter.translate(waddle_x, bob_y)
        painter.setBrush(QBrush(body_color))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(QRectF(-18, -16, 36, 26))
        
        # Belly patch
        painter.setBrush(QBrush(belly_color))
        painter.drawEllipse(QRectF(-10, -11, 20, 16))
        painter.restore()

        # Draw Head
        painter.save()
        head_bob = bob_y
        if state == PetState.WALK:
            head_bob += math.cos(tick * 0.2) * 1.0
        painter.translate(waddle_x, -16 + head_bob)

        # Draw Crest (yellow feathers on top of head)
        crest = QPainterPath()
        crest.moveTo(-2, -8)
        crest.cubicTo(-5, -18, -1, -24, 4, -26)
        crest.cubicTo(1, -20, 1, -14, 2, -8)
        crest.closeSubpath()
        
        painter.save()
        crest_wiggle = math.sin(tick * 0.05) * 3.0
        if state == PetState.WALK:
            crest_wiggle = math.sin(tick * 0.2) * 6.0
        painter.rotate(crest_wiggle)
        painter.setBrush(QBrush(head_color))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawPath(crest)
        painter.restore()

        # Main Head shape
        painter.setBrush(QBrush(head_color))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(QRectF(-13, -11, 26, 20))

        # Cheeks (signature cockatiel orange cheeks!)
        painter.setBrush(QBrush(cheek_color))
        painter.drawEllipse(QRectF(-11, -3, 6, 6))
        painter.drawEllipse(QRectF(5, -3, 6, 6))

        # Eyes (calm and normal expression, even when falling/dragged)
        eye_y = -3.5
        eye_spacing = 4.0
        eye_w = 4.5
        eye_h = 5.0
        
        if state == PetState.SLEEP:
            painter.setPen(QPen(eye_color, 1.2, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawArc(QRectF(-eye_spacing - eye_w, eye_y, eye_w, eye_h - 2), 0, 180 * 16)
            painter.drawArc(QRectF(eye_spacing, eye_y, eye_w, eye_h - 2), 0, 180 * 16)
        else:
            # Draw standard open eyes with no dizzy X's for normal expression
            painter.setBrush(QBrush(eye_color))
            painter.setPen(Qt.PenStyle.NoPen)
            painter.drawEllipse(QRectF(-eye_spacing - eye_w, eye_y, eye_w, eye_h))
            painter.drawEllipse(QRectF(eye_spacing, eye_y, eye_w, eye_h))
            
            # White highlights
            painter.setBrush(QBrush(QColor("#FFFFFF")))
            painter.drawEllipse(QRectF(-eye_spacing - eye_w + 1.2, eye_y + 1.2, 1.5, 1.5))
            painter.drawEllipse(QRectF(eye_spacing + 1.2, eye_y + 1.2, 1.5, 1.5))

        # Beak
        beak = QPainterPath()
        beak.moveTo(-2.5, -0.5)
        beak.lineTo(0, 4.0)
        beak.lineTo(2.5, -0.5)
        beak.closeSubpath()
        painter.setBrush(QBrush(beak_color))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawPath(beak)

        painter.restore()

    def _update_and_draw_zzz(self, painter: QPainter, tick: int):
        painter.save()
        
        # Generate new Z every 60 ticks (approx 1 second)
        current_time = tick
        if current_time - self.last_z_time > 70:
            # Spawn Z above head (head is at 0, -22 in standard coordinates)
            self.zs.append({
                "x": random.uniform(8.0, 20.0),
                "y": -35.0,
                "scale": random.uniform(0.7, 1.2),
                "alpha": 255,
                "text": random.choice(["Z", "z", "💤"])
            })
            self.last_z_time = current_time
            
        # Draw and update existing Zs
        active_zs = []
        for z in self.zs:
            # Draw
            font = QFont("Arial", int(10 * z["scale"]))
            font.setBold(True)
            painter.setFont(font)
            painter.setPen(QColor(147, 197, 253, int(z["alpha"]))) # Soft sky blue Zzz
            
            # Wiggle X and float Y
            draw_x = z["x"] + math.sin(tick * 0.08 + z["y"]) * 4
            painter.drawText(int(draw_x), int(z["y"]), z["text"])
            
            # Update
            z["y"] -= 0.6          # Float up
            z["alpha"] -= 2.2      # Fade out
            
            if z["alpha"] > 0 and z["y"] > -120:
                active_zs.append(z)
                
        self.zs = active_zs
        painter.restore()
