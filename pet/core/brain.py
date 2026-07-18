import random
import time

class PetState:
    IDLE = "idle"
    WALK = "walk"
    SLEEP = "sleep"
    CHASE_CURSOR = "chase_cursor"
    DRAGGED = "dragged"
    FALLING = "falling"
    EATING = "eating"

class PetBrain:
    def __init__(self, stats):
        self.stats = stats
        self.state = PetState.IDLE
        self.state_start_time = time.time()
        self.state_duration = random.uniform(3.0, 8.0)
        
        self.walk_direction = 1  # 1 = right, -1 = left
        self.food_target_x = None
        self.food_target_y = None

    def set_state(self, new_state):
        if self.state == new_state:
            return
        self.state = new_state
        self.state_start_time = time.time()
        
        # Determine randomized durations for new states
        if new_state == PetState.IDLE:
            self.state_duration = random.uniform(4.0, 10.0)
        elif new_state == PetState.WALK:
            self.state_duration = random.uniform(5.0, 12.0)
            self.walk_direction = random.choice([-1, 1])
        elif new_state == PetState.CHASE_CURSOR:
            self.state_duration = random.uniform(8.0, 15.0)
        elif new_state == PetState.SLEEP:
            self.state_duration = 999999.0  # Stays sleeping until woken up or energy is 100
        elif new_state == PetState.EATING:
            self.state_duration = 5.0  # Time to walk and eat
        else:
            self.state_duration = 0.0

    def tick(self):
        """Called every brain update (e.g. every 1 second) to decide state transitions."""
        current_time = time.time()
        elapsed = current_time - self.state_start_time
        
        # Override behavior if pet is sleeping
        if self.stats.is_sleeping:
            if self.state != PetState.SLEEP:
                self.set_state(PetState.SLEEP)
            
            # Wake up automatically if fully rested (energy >= 100)
            if self.stats.energy >= 100.0:
                self.stats.set_sleep(False)
                self.set_state(PetState.IDLE)
            return

        # Handle other state updates
        if self.state == PetState.SLEEP:
            # If stats say not sleeping but we are in sleep state, transition to idle
            if not self.stats.is_sleeping:
                self.set_state(PetState.IDLE)
            return

        # If dragged or falling, states are managed externally by UI physics
        if self.state in [PetState.DRAGGED, PetState.FALLING]:
            return

        # If eating, wait until finished eating or food is gone
        if self.state == PetState.EATING:
            if self.food_target_x is None:
                self.set_state(PetState.IDLE)
            return

        # Auto sleep if energy is critically low (< 10)
        if self.stats.energy < 10.0:
            # Grace period: do not force sleep within 30 seconds of manual wake up
            last_wake = getattr(self.stats, "last_wake_up_time", 0.0)
            if time.time() - last_wake > 30.0:
                self.stats.set_sleep(True)
                self.set_state(PetState.SLEEP)
                return

        # Normal state transitions after state duration expires
        if elapsed >= self.state_duration:
            # Decide what to do next
            choices = [PetState.IDLE, PetState.WALK]
            weights = [0.4, 0.6]  # Default weights
            
            # If pet is bored (happiness < 40), it is more likely to walk or chase cursor
            if self.stats.happiness < 40.0:
                choices.append(PetState.CHASE_CURSOR)
                weights = [0.2, 0.5, 0.3]
            # If pet is happy and has high energy, it might chase cursor just for fun
            elif self.stats.energy > 60.0 and self.stats.happiness > 65.0:
                choices.append(PetState.CHASE_CURSOR)
                weights = [0.3, 0.4, 0.3]
                
            next_state = random.choices(choices, weights=weights, k=1)[0]
            self.set_state(next_state)

    def trigger_food(self, food_x, food_y):
        """Set eating target if pet is not sleeping or dragged."""
        if self.state in [PetState.SLEEP, PetState.DRAGGED]:
            return False
        self.food_target_x = food_x
        self.food_target_y = food_y
        self.set_state(PetState.EATING)
        return True

    def clear_food(self):
        self.food_target_x = None
        self.food_target_y = None
        if self.state == PetState.EATING:
            self.set_state(PetState.IDLE)
