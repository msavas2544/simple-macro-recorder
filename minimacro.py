# Basit Python Makro Kaydedici
# Klavye ve fare hareketlerini kaydeder ve oynatır.
# Virüs olarak algılanmaması için sadece temel kütüphaneler ve popüler ek paketler kullanılır.

import time
from pynput import mouse, keyboard
import threading

class MacroRecorder:
    def __init__(self):
        self.events = []
        self.recording = False
        self.start_time = None

    def on_click(self, x, y, button, pressed):
        if self.recording:
            self.events.append((time.time() - self.start_time, 'mouse', x, y, button.name, pressed))

    def on_press(self, key):
        if self.recording:
            try:
                k = key.char
            except AttributeError:
                k = str(key)
            self.events.append((time.time() - self.start_time, 'key', k, True))

    def on_release(self, key):
        if self.recording:
            try:
                k = key.char
            except AttributeError:
                k = str(key)
            self.events.append((time.time() - self.start_time, 'key', k, False))

    def start_recording(self):
        self.events = []
        self.recording = True
        self.start_time = time.time()
        self.mouse_listener = mouse.Listener(on_click=self.on_click)
        self.keyboard_listener = keyboard.Listener(on_press=self.on_press, on_release=self.on_release)
        self.mouse_listener.start()
        self.keyboard_listener.start()
        print('Kayıt başladı. Durdurmak için Enter basın.')
        input()
        self.stop_recording()

    def stop_recording(self):
        self.recording = False
        self.mouse_listener.stop()
        self.keyboard_listener.stop()
        print('Kayıt durdu.')

    def play(self):
        print('Makro oynatılıyor...')
        last_time = 0
        mouse_controller = mouse.Controller()
        keyboard_controller = keyboard.Controller()
        for event in self.events:
            t, etype, *data = event
            time.sleep(t - last_time)
            last_time = t
            if etype == 'mouse':
                x, y, button, pressed = data
                mouse_controller.position = (x, y)
                btn = getattr(mouse.Button, button)
                if pressed:
                    mouse_controller.press(btn)
                else:
                    mouse_controller.release(btn)
            elif etype == 'key':
                k, pressed = data
                try:
                    if len(k) == 1:
                        if pressed:
                            keyboard_controller.press(k)
                        else:
                            keyboard_controller.release(k)
                    else:
                        key_obj = getattr(keyboard.Key, k.replace('Key.', ''))
                        if pressed:
                            keyboard_controller.press(key_obj)
                        else:
                            keyboard_controller.release(key_obj)
                except Exception:
                    pass
        print('Makro oynatıldı.')

if __name__ == '__main__':
    recorder = MacroRecorder()
    while True:
        print('\n1. Kayıt Başlat')
        print('2. Makro Oynat')
        print('3. Çıkış')
        secim = input('Seçiminiz: ')
        if secim == '1':
            recorder.start_recording()
        elif secim == '2':
            recorder.play()
        elif secim == '3':
            break
        else:
            print('Geçersiz seçim.')
