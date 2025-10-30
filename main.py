import serial
import time
import keyboard
import sys


class TypingSpeedMonitor:
    def __init__(self, port='COM3', baudrate=9600):
        self.port = port
        self.baudrate = baudrate
        self.start_time = None
        self.char_count = 0
        self.typing_active = False
        self.arduino = None
        self.last_update_time = 0
        self.update_interval = 1.0

    def connect_arduino(self):
        """Подключение к Arduino"""
        try:
            self.arduino = serial.Serial(self.port, self.baudrate, timeout=1)
            time.sleep(2)
            print(f"✅ Подключено к Arduino на {self.port}")
            return True
        except Exception as e:
            print(f"❌ Ошибка подключения: {e}")
            self.arduino = None
            return False

    def calculate_wpm(self):
        """Расчет скорости печати (WPM)"""
        if not self.start_time or self.char_count == 0:
            return 0

        elapsed_time = time.time() - self.start_time
        minutes = elapsed_time / 60.0

        if minutes > 0:
            wpm = (self.char_count / 5) / minutes
            return max(0, round(wpm))
        return 0

    def send_to_display(self, wpm):
        """Отправка скорости на дисплей"""
        if self.arduino and self.arduino.is_open:
            try:
                self.arduino.write(f"{wpm}\n".encode())
                print(f"📊 Скорость: {wpm} WPM")
            except Exception as e:
                print(f"❌ Ошибка отправки: {e}")
        else:
            print(f"📊 Скорость: {wpm} WPM (эмуляция)")

    def start_typing_session(self):
        """Начало сессии печати"""
        self.start_time = time.time()
        self.char_count = 0
        self.typing_active = True
        self.last_update_time = time.time()
        print("🎯 Сессия печати начата...")

    def on_key_event(self, event):
        """Обработка нажатия клавиш"""
        if not self.typing_active:
            self.start_typing_session()

        # Считаем только печатные символы
        if (event.event_type == keyboard.KEY_DOWN and
                event.name and
                len(event.name) == 1 and
                event.name.isprintable() and
                event.name not in [' ', '\t', '\n', '\r']):

            self.char_count += 1

            # Обновляем с интервалом
            current_time = time.time()
            if current_time - self.last_update_time >= self.update_interval:
                wpm = self.calculate_wpm()
                self.send_to_display(wpm)
                self.last_update_time = current_time

    def reset_session(self):
        """Сброс сессии"""
        print("🔄 Сброс сессии")
        self.start_time = None
        self.char_count = 0
        self.typing_active = False
        self.send_to_display(0)

    def start_monitoring(self):
        """Запуск мониторинга"""
        print("\n" + "=" * 40)
        print("🎮 МОНИТОРИНГ СКОРОСТИ ПЕЧАТИ")
        print("=" * 40)
        print("Начинайте печатать в любом приложении...")
        print("F2 - Сброс | F12 - Выход")
        print("=" * 40)

        # Регистрация обработчиков
        keyboard.hook(self.on_key_event)
        keyboard.add_hotkey('f2', self.reset_session)
        keyboard.add_hotkey('f12', self.stop_monitoring)

        self.send_to_display(0)
        print("Мониторинг запущен! Начните печатать...")

        # Главный цикл
        try:
            while True:
                time.sleep(0.1)
                # Автосброс после 30 сек неактивности
                if (self.typing_active and self.start_time and
                        time.time() - self.start_time > 30 and self.char_count == 0):
                    self.reset_session()
        except KeyboardInterrupt:
            self.stop_monitoring()

    def stop_monitoring(self):
        """Остановка программы"""
        print("\n🛑 Остановка мониторинга...")
        keyboard.unhook_all()
        if self.arduino:
            self.arduino.close()
        sys.exit(0)


def find_arduino_port():
    """Поиск порта Arduino"""
    try:
        import serial.tools.list_ports
        ports = [p.device for p in serial.tools.list_ports.comports()
                 if any(keyword in p.description.upper() for keyword in
                        ['ARDUINO', 'CH340', 'CP2102', 'USB SERIAL'])]
        return ports[0] if ports else None
    except:
        return None


if __name__ == "__main__":
    print("🚀 Запуск мониторинга скорости печати...")

    # Поиск Arduino
    port = find_arduino_port()
    if not port:
        print("🔍 Arduino не найден автоматически")
        port = input("Введите порт (или Enter для эмуляции): ").strip() or None

    # Создание монитора
    monitor = TypingSpeedMonitor(port=port) if port else TypingSpeedMonitor()

    # Подключение к Arduino
    if port and not monitor.connect_arduino():
        print("⚠️ Работаем в режиме эмуляции")

    # Запуск
    monitor.start_monitoring()