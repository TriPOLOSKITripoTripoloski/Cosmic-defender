import arcade
import os
from constants import *


class SoundManager:
    def __init__(self):
        self.sounds = {}
        self.music_player = None
        self.music_playing = False

    def load_sounds(self):
        try:
            if os.path.exists(os.path.join(SOUNDS_PATH, SOUND_BG_MUSIC)):
                self.sounds[SOUND_BG_MUSIC] = arcade.load_sound(os.path.join(SOUNDS_PATH, SOUND_BG_MUSIC))
            if os.path.exists(os.path.join(SOUNDS_PATH, SOUND_SHOOT)):
                self.sounds[SOUND_SHOOT] = arcade.load_sound(os.path.join(SOUNDS_PATH, SOUND_SHOOT))
            if os.path.exists(os.path.join(SOUNDS_PATH, SOUND_EXPLOSION)):
                self.sounds[SOUND_EXPLOSION] = arcade.load_sound(os.path.join(SOUNDS_PATH, SOUND_EXPLOSION))
            if os.path.exists(os.path.join(SOUNDS_PATH, SOUND_BONUS)):
                self.sounds[SOUND_BONUS] = arcade.load_sound(os.path.join(SOUNDS_PATH, SOUND_BONUS))
            if os.path.exists(os.path.join(SOUNDS_PATH, SOUND_DAMAGE)):
                self.sounds[SOUND_DAMAGE] = arcade.load_sound(os.path.join(SOUNDS_PATH, SOUND_DAMAGE))
        except:
            pass

    def play_music(self, loop=False):
        # Останавливаем предыдущую музыку перед запуском новой
        self.stop_music()

        if SOUND_BG_MUSIC in self.sounds:
            self.music_player = arcade.play_sound(self.sounds[SOUND_BG_MUSIC], SOUND_MUSIC_VOLUME, loop)
            self.music_playing = True

    def stop_music(self):
        if self.music_player:
            try:
                arcade.stop_sound(self.music_player)
            except:
                pass
            self.music_playing = False
            self.music_player = None

    def play_sound(self, sound_name, volume=SOUND_EFFECTS_VOLUME):
        if sound_name in self.sounds:
            arcade.play_sound(self.sounds[sound_name], volume)