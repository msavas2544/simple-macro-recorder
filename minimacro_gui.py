import tkinter as tk
from tkinter import messagebox
import threading
import time
from pynput import mouse, keyboard

class MacroRecorder:
    def __init__(self):
        self.events = []
        self.recording = False
        self.start_time = None
        self.mouse_listener = None
        self.keyboard_listener = None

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

    def stop_recording(self):
        self.recording = False
        if self.mouse_listener:
            self.mouse_listener.stop()
        if self.keyboard_listener:
            self.keyboard_listener.stop()

    def play(self):
        if not self.events:
            return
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

class MacroApp:
    def __init__(self, root):
        self.root = root
        self.root.title('MiniMacro')
        self.recorder = MacroRecorder()
        self.is_recording = False

        self.status_label = tk.Label(root, text='Durum: Hazır')
        self.status_label.pack(pady=10)

        self.record_btn = tk.Button(root, text='Kaydı Başlat', width=20, command=self.toggle_recording)
        self.record_btn.pack(pady=5)

        self.play_btn = tk.Button(root, text='Makroyu Oynat', width=20, command=self.play_macro)
        self.play_btn.pack(pady=5)

        self.quit_btn = tk.Button(root, text='Çıkış', width=20, command=root.quit)
        self.quit_btn.pack(pady=5)

    def toggle_recording(self):
        if not self.is_recording:
            self.is_recording = True
            self.status_label.config(text='Durum: Kayıt Başladı')
            self.record_btn.config(text='Kaydı Durdur')
            threading.Thread(target=self.start_recording_thread, daemon=True).start()
        else:
            self.is_recording = False
            self.status_label.config(text='Durum: Kayıt Durduruldu')
            self.record_btn.config(text='Kaydı Başlat')
            self.recorder.stop_recording()

    def start_recording_thread(self):
        self.recorder.start_recording()

    def play_macro(self):
        if not self.recorder.events:
            messagebox.showinfo('Uyarı', 'Önce bir makro kaydedin!')
            return
        self.status_label.config(text='Durum: Makro Oynatılıyor')
        threading.Thread(target=self.play_thread, daemon=True).start()

    def play_thread(self):
        self.recorder.play()
        self.status_label.config(text='Durum: Hazır')

if __name__ == '__main__':
    root = tk.Tk()
    app = MacroApp(root)
    root.mainloop()
