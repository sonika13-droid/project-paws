import time
import random
# pyrefly: ignore [missing-import]
from PyQt6.QtCore import QObject, pyqtSignal, QTimer
from pet.core.stats import PetStats
from pet.core.brain import PetBrain, PetState
from pet.core.save import load_pet, save_pet

# ─── Skin-specific phrase banks ───────────────────────────────────────────
PHRASES = {
    "cat": {
        "happy": [
            "Purrr... I love you! 🐱", "Mrrrow~", "*purrs loudly*",
            "Meow! Everything is purrfect!", "*kneads happily*", "Nya~ ♡"
        ],
        "hungry": [
            "Meow... I'm hungry.", "*rubs against your leg*", "Mew? Food?",
            "*tummy rumbles* Meow!", "Feed me, human!"
        ],
        "bored": [
            "*swats at nothing*", "Mrow... play with me?", "*stares at wall*",
            "Meow. So bored.", "*chases own tail*"
        ],
        "sleepy": [
            "Mrrr... yawn.", "*curls into a ball*", "Zzz... purr...",
            "Meow... bedtime.", "*slow blinks*"
        ],
        "pet": ["*purrs*", "Purrr~ That's the spot!", "Mrrow~ ♡", "*slow blinks at you*"],
        "feed": "Nom nom! Meow! 🐟",
        "play": "Mrow! Chase time! 🐱",
        "sleep_pet": "Purrr... Zzz...",
        "goodnight": "Mrrr... night night. 🌙",
        "goodmorning": "*stretches* Meow! Good morning!",
    },
    "dog": {
        "happy": [
            "Woof! I love you! 🐶", "*tail wagging intensifies*", "Arf arf!",
            "*happy whining* Rrrr~", "Bork bork! Best day ever!", "*licks your face*"
        ],
        "hungry": [
            "*happy whining* I'm hungry...", "Woof! Treat? 🦴", "*sad puppy eyes*",
            "*drools* Food please!", "Arf... tummy empty."
        ],
        "bored": [
            "*drops ball at your feet*", "Woof... play? 🎾", "*rolls over*",
            "Awoo... so bored.", "*chews on shoe*"
        ],
        "sleepy": [
            "*yawns big* Woof...", "*circles three times*", "*happy whining* sleepy puppy.",
            "*rests head on paws*", "Woof... bedtime?"
        ],
        "pet": ["*happy whining* Rrr~!", "Woof! More belly rubs!", "*tail goes crazy*", "*happy whining* Woof!"],
        "feed": "WOOF! Yummy treat! 🦴",
        "play": "ARF ARF! Let's go! 🎾",
        "sleep_pet": "*snore* Woof... Zzz...",
        "goodnight": "*circles, plops down* Night woof! 🌙",
        "goodmorning": "*tail wagging* WOOF! Morning!",
    },
    "slime": {
        "happy": [
            "*bloop bloop* 💚", "*jiggles happily*", "Squish~ ♡",
            "*rhythmic pulsing* Bloop!", "*bounces with joy*", "*glows brighter*"
        ],
        "hungry": [
            "*deflates slightly* Bloop...", "*absorbs nearby crumbs*", "Squish... hungry.",
            "*turns pale* Need food...", "*gurgles*"
        ],
        "bored": [
            "*stretches into weird shapes*", "Bloop... bored.", "*splits and merges*",
            "*oozes around aimlessly*", "*bubbles sadly*"
        ],
        "sleepy": [
            "*flattens out* Bloop...", "*stops jiggling*", "*dims glow* Zzz...",
            "*becomes still puddle*", "Squish... sleepy."
        ],
        "pet": ["*wobbles happily*", "*rhythmic pulsing* Squish~", "*jiggles*", "*rhythmic pulsing* Glow~"],
        "feed": "*ABSORB* Bloop bloop! 🍪",
        "play": "*bounces excitedly* Bloop! 💚",
        "sleep_pet": "*rhythmic pulsing* Zzz...",
        "goodnight": "*flattens into puddle* Bloop... 🌙",
        "goodmorning": "*reforms* BLOOP! Morning! 💚",
    },
    "bat": {
        "happy": [
            "*soft chirps* Eee eee! 🦇", "*clicks happily*", "Squeak~ ♡",
            "*flutters excitedly*", "*ultrasonic chittering*", "Eee! Eee!"
        ],
        "hungry": [
            "*sad squeak* Eee...", "*hangs upside down sadly*", "Squeak... hungry.",
            "*echolocates for food*", "*soft clicks* feed me?"
        ],
        "bored": [
            "*swoops in circles*", "Eee... bored.", "*hangs upside down*",
            "*clicks at shadows*", "*wraps wings around self*"
        ],
        "sleepy": [
            "*wraps in wings* Eee...", "*hangs upside down* Zzz.", "Squeak... sleepy.",
            "*folds wings tight*", "*soft clicking* Night..."
        ],
        "pet": ["*soft chirps* Eee~!", "*nuzzles with nose*", "*happy squeaking*", "*soft clicks*"],
        "feed": "SQUEAK! Yummy! 🦇",
        "play": "*SWOOSH* Eee eee! Chase! 🦇",
        "sleep_pet": "*soft chirps* Eee... Zzz...",
        "goodnight": "*wraps in wings* Eee... night. 🌙",
        "goodmorning": "*unfurls wings* SQUEAK! Evening!",
    },
    "cockatiel": {
        "happy": [
            "♪ Fweeee~ ♪", "*melodic whistling* 🎵", "*head bobs* Chirp chirp!",
            "*wolf whistles*", "Tweet tweet~ ♡", "*sings a little tune* ♪♪"
        ],
        "hungry": [
            "*loud FLOCK CALL* SQUAWK!", "*pecks at your hand*", "Chirp! Seed? 🌾",
            "*taps beak* Feed me!", "*screams politely* CHIRP!"
        ],
        "bored": [
            "*head tilts* Chirp?", "*bangs beak on perch*", "*screams for attention*",
            "SQUAWK! Play with me!", "*fluffs up grumpily*"
        ],
        "sleepy": [
            "*grinds beak* Click click...", "*fluffs into ball*", "Chirp... sleepy birb.",
            "*tucks head under wing*", "*soft grinding* Night..."
        ],
        "pet": ["*melodic whistling* ♪♪", "♪ Fweeet! ♪", "*crest goes UP*", "*melodic whistling* ♪ Fwee fwoo ♪"],
        "feed": "CHIRP! Yummy seed! 🌾",
        "play": "♪ FWEEE! ♪ Fly time! 🦜",
        "sleep_pet": "*melodic whistling* Zzz...",
        "goodnight": "*fluffs up* Chirp... night birb. 🌙",
        "goodmorning": "*SUNRISE SCREAM* SQUAWK! MORNING! ☀️",
    },
}

def _get_phrases(skin: str) -> dict:
    """Return the phrase dict for a given skin, falling back to cat."""
    return PHRASES.get(skin.lower(), PHRASES["cat"])


class PetController(QObject):
    # Signals to communicate changes to the UI
    state_changed = pyqtSignal(str)
    stats_updated = pyqtSignal()
    say_bubble = pyqtSignal(str)  # Spawns a speech bubble with a message

    def __init__(self):
        super().__init__()
        # Load pet stats
        self.stats = load_pet()
        # Initialize brain
        self.brain = PetBrain(self.stats)
        
        # Tracks active food item falling: (x, y, vy)
        self.active_food = None
        
        # Last times
        self.last_save_time = time.time()
        self.last_stats_decay = time.time()
        self.last_thought_time = time.time()

    def _phrases(self) -> dict:
        return _get_phrases(self.stats.skin)

    def set_state(self, state):
        self.brain.set_state(state)
        self.state_changed.emit(state)

    def get_state(self):
        return self.brain.state

    def feed_pet(self, amount=20.0):
        if self.stats.is_sleeping:
            self.say_bubble.emit("Zzz... (sleeping)")
            return False
        success = self.stats.feed(amount)
        if success:
            self.set_state(PetState.EATING)
            self.stats_updated.emit()
            self.say_bubble.emit(self._phrases()["feed"])
        return success

    def play_with_pet(self, amount=25.0):
        if self.stats.is_sleeping:
            self.say_bubble.emit("Shh... I'm sleeping.")
            return False
        success = self.stats.play(amount)
        if success:
            self.set_state(PetState.CHASE_CURSOR)
            self.stats_updated.emit()
            self.say_bubble.emit(self._phrases()["play"])
        return success

    def pet_companion(self):
        # Petting works even if sleeping (but triggers sleeping text)
        self.stats.pet()
        self.stats_updated.emit()
        if self.stats.is_sleeping:
            self.say_bubble.emit(self._phrases()["sleep_pet"])
        else:
            self.say_bubble.emit(random.choice(self._phrases()["pet"]))

    def toggle_sleep(self):
        new_sleep_state = not self.stats.is_sleeping
        self.stats.set_sleep(new_sleep_state)
        if new_sleep_state:
            self.set_state(PetState.SLEEP)
            self.say_bubble.emit(self._phrases()["goodnight"])
        else:
            self.set_state(PetState.IDLE)
            self.say_bubble.emit(self._phrases()["goodmorning"])
        self.stats_updated.emit()

    def update_ticks(self):
        """Called periodically (e.g., every 50ms / 20Hz or 1s) to update logic."""
        current_time = time.time()
        
        # 1. Update stats decay (every 3 seconds)
        if current_time - self.last_stats_decay >= 3.0:
            self.stats.update(current_time)
            self.last_stats_decay = current_time
            self.stats_updated.emit()
            
        # 2. Tick brain FSM
        self.brain.tick()
        
        # 3. Random thoughts (every 20-30 seconds, 10% chance)
        if current_time - self.last_thought_time >= 25.0:
            self.last_thought_time = current_time
            if not self.stats.is_sleeping and self.brain.state not in [PetState.DRAGGED, PetState.FALLING, PetState.EATING]:
                if random.random() < 0.35:
                    self.speak_random_thought()

        # 4. Autosave every 30 seconds
        if current_time - self.last_save_time >= 30.0:
            self.save()
            self.last_save_time = current_time

    def speak_random_thought(self):
        p = self._phrases()
        # Choose phrase bank based on most urgent need
        if self.stats.is_sleeping:
            self.say_bubble.emit("Zzz...")
        elif self.stats.hunger < 35.0:
            self.say_bubble.emit(random.choice(p["hungry"]))
        elif self.stats.energy < 25.0:
            self.say_bubble.emit(random.choice(p["sleepy"]))
        elif self.stats.happiness < 40.0:
            self.say_bubble.emit(random.choice(p["bored"]))
        else:
            self.say_bubble.emit(random.choice(p["happy"]))

    def save(self):
        """Autosave the pet's state."""
        self.stats.update()  # ensure timestamps match
        save_pet(self.stats)

    def shutdown(self):
        """Call on exit to save state."""
        self.save()

