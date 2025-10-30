#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

// Настройки дисплея
#define SCREEN_WIDTH 128
#define SCREEN_HEIGHT 32
#define OLED_RESET -1

Adafruit_SSD1306 display(SCREEN_WIDTH, SCREEN_HEIGHT, &Wire, OLED_RESET);

void setup() {
  Serial.begin(9600);
  
  // Инициализация дисплея
  if(!display.begin(SSD1306_SWITCHCAPVCC, 0x3C)) {
    // Если адрес 0x3C не работает, попробуйте 0x3D
    for(;;); // Бесконечный цикл при ошибке
  }
  
  // Начальный экран
  display.clearDisplay();
  display.setTextColor(SSD1306_WHITE);
  display.setTextSize(2);
  display.setCursor(0, 0);
  display.println("Ready...");
  display.display();
  delay(1000);
}

void loop() {
  if (Serial.available() > 0) {
    String wpmString = Serial.readStringUntil('\n');
    wpmString.trim();
    
    // Очистка дисплея
    display.clearDisplay();
    
    // Заголовок
    display.setTextSize(1);
    display.setCursor(0, 0);
    display.println("Typing Speed");
    
    // Разделительная линия
    display.drawLine(0, 10, 128, 10, SSD1306_WHITE);
    
    // Значение WPM
    display.setTextSize(2);
    display.setCursor(0, 15);
    
    // Центрирование текста
    int16_t x, y;
    uint16_t w, h;
    display.getTextBounds(wpmString, 0, 0, &x, &y, &w, &h);
    display.setCursor((128 - w) / 2, 15);
    
    display.println(wpmString);
    
    // Единица измерения
    display.setTextSize(2);
    display.setCursor(display.getCursorX() + 5, display.getCursorY() - 8);
    display.println("WPM");
    
    display.display();
  }
}
