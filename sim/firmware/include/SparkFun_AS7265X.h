// Stand-in for the SparkFun AS7265x library, backed by the optical model in host_main.cpp.
// Only the calls head.ino makes are provided.
#pragma once
#include "arduino_shim.h"

#define AS7265X_GAIN_1X 0
#define AS7265X_GAIN_37X 1
#define AS7265X_GAIN_16X 2
#define AS7265X_GAIN_64X 3

#define AS7265X_LED_CURRENT_LIMIT_12_5MA 0
#define AS7265X_LED_CURRENT_LIMIT_25MA 1
#define AS7265X_LED_CURRENT_LIMIT_50MA 2
#define AS7265X_LED_CURRENT_LIMIT_100MA 3

#define AS7265x_LED_WHITE 0
#define AS7265x_LED_IR 1
#define AS7265x_LED_UV 2

namespace sim {
bool sensor_present();
void sensor_configure(int gain, int cycles);
void sensor_led(int device, bool on);
void sensor_led_current(int device, int code);
void sensor_measure(unsigned long now);
uint16_t sensor_count(int channel);  // 0..5 = T U V W K L
}  // namespace sim

class AS7265X {
 public:
  bool begin() { return sim::sensor_present(); }
  void disableIndicator() {}
  void setGain(int g) { gain_ = g; sim::sensor_configure(gain_, cycles_); }
  void setIntegrationCycles(int c) { cycles_ = c; sim::sensor_configure(gain_, cycles_); }
  void setBulbCurrent(int code, int device) { sim::sensor_led_current(device, code); }
  void enableBulb(int device) { sim::sensor_led(device, true); }
  void disableBulb(int device) { sim::sensor_led(device, false); }
  void takeMeasurements() {
    // In the library's one-shot mode all three dies integrate, then data are read back.
    delay((unsigned long)(cycles_ * 2.8 * 2));
    sim::sensor_measure(millis());
  }
  uint16_t getT() { return sim::sensor_count(0); }
  uint16_t getU() { return sim::sensor_count(1); }
  uint16_t getV() { return sim::sensor_count(2); }
  uint16_t getW() { return sim::sensor_count(3); }
  uint16_t getK() { return sim::sensor_count(4); }
  uint16_t getL() { return sim::sensor_count(5); }

 private:
  int gain_ = AS7265X_GAIN_64X;
  int cycles_ = 50;
};
