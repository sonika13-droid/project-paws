import time

class PetStats:
    def __init__(self, name="Luna", skin="cat", size="medium"):
        self.name = name
        self.skin = skin
        self.size = size  # "small", "medium", "large"
        
        # Stats are 0-100, where 100 is best/fully satisfied and 0 is worst/needs attention.
        self.hunger = 80.0      # 100 = completely full, 0 = starving
        self.energy = 80.0      # 100 = fully energetic, 0 = exhausted
        self.happiness = 70.0   # 100 = extremely happy/playful, 0 = bored/sad
        self.affection = 50.0   # 100 = loves you, 0 = neglected
        
        self.is_sleeping = False
        self.last_wake_up_time = 0.0
        self.last_updated = time.time()

    def update(self, current_time=None):
        """Update stats based on time elapsed since last_updated."""
        if current_time is None:
            current_time = time.time()
        
        elapsed_seconds = current_time - self.last_updated
        if elapsed_seconds <= 0:
            self.last_updated = current_time
            return
            
        elapsed_minutes = elapsed_seconds / 60.0
        
        # Stat decay rates per minute
        if self.is_sleeping:
            # Recharges energy, but hunger decays and happiness decays slowly
            self.energy = min(100.0, self.energy + 8.0 * elapsed_minutes)
            self.hunger = max(0.0, self.hunger - 1.0 * elapsed_minutes)
            self.happiness = max(20.0, self.happiness - 0.5 * elapsed_minutes)  # doesn't get fully bored while sleeping
            self.affection = max(0.0, self.affection - 0.1 * elapsed_minutes)
        else:
            # Active decay
            self.energy = max(0.0, self.energy - 1.2 * elapsed_minutes)
            self.hunger = max(0.0, self.hunger - 2.0 * elapsed_minutes)
            self.happiness = max(0.0, self.happiness - 2.5 * elapsed_minutes)
            self.affection = max(0.0, self.affection - 0.4 * elapsed_minutes)
            
        self.last_updated = current_time

    def feed(self, amount=20.0):
        """Feed the pet, increasing hunger (fullness) and affection."""
        self.update()
        if self.is_sleeping:
            return False  # Can't feed while sleeping
            
        self.hunger = min(100.0, self.hunger + amount)
        self.affection = min(100.0, self.affection + amount * 0.5)
        self.energy = min(100.0, self.energy + amount * 0.25)
        return True

    def play(self, amount=25.0):
        """Play with the pet, increasing happiness and decaying energy."""
        self.update()
        if self.is_sleeping:
            return False  # Can't play while sleeping
            
        self.happiness = min(100.0, self.happiness + amount)
        self.energy = max(0.0, self.energy - amount * 0.3)
        self.affection = min(100.0, self.affection + amount * 0.2)
        return True

    def pet(self, amount=10.0):
        """Pet the companion, increasing affection and happiness slightly."""
        self.update()
        if self.is_sleeping:
            # Petting while sleeping might give small affection or wake them up depending on sleep level
            self.affection = min(100.0, self.affection + amount * 0.3)
            return True
            
        self.affection = min(100.0, self.affection + amount)
        self.happiness = min(100.0, self.happiness + amount * 0.3)
        return True

    def set_sleep(self, sleep_state: bool):
        """Toggle sleep mode."""
        self.update()
        if self.is_sleeping and not sleep_state:
            self.last_wake_up_time = time.time()
        self.is_sleeping = sleep_state

    def to_dict(self):
        """Convert stats to a dictionary for saving."""
        return {
            "name": self.name,
            "skin": self.skin,
            "size": self.size,
            "hunger": self.hunger,
            "energy": self.energy,
            "happiness": self.happiness,
            "affection": self.affection,
            "is_sleeping": self.is_sleeping,
            "last_updated": self.last_updated
        }

    def from_dict(self, data):
        """Load stats from a dictionary and calculate offline decay."""
        self.name = data.get("name", self.name)
        self.skin = data.get("skin", self.skin)
        self.size = data.get("size", self.size)
        self.hunger = data.get("hunger", self.hunger)
        self.energy = data.get("energy", self.energy)
        self.happiness = data.get("happiness", self.happiness)
        self.affection = data.get("affection", self.affection)
        self.is_sleeping = data.get("is_sleeping", self.is_sleeping)
        
        # Calculate offline progress/decay
        saved_time = data.get("last_updated", time.time())
        current_time = time.time()
        
        # Cap offline decay to a maximum of 12 hours to not punish the user too much
        max_offline_seconds = 12 * 3600
        if current_time - saved_time > max_offline_seconds:
            saved_time = current_time - max_offline_seconds
            
        self.last_updated = saved_time
        self.update(current_time)
