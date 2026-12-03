#include <SparkFun_AS7265X.h>

AS7265X sensor;
void setup() {
  Serial.begin(115200);
  Wire.begin();
  if (!sensor.begin()) {
    while (true) { Serial.println("Sensor unavailable"); delay(2000); }
  }
  sensor.disableIndicator();
  sensor.setGain(AS7265X_GAIN_16X);
  sensor.setIntegrationCycles(49);
  sensor.setBulbCurrent(AS7265X_LED_CURRENT_LIMIT_12_5MA, AS7265x_LED_IR);
  sensor.setBulbCurrent(AS7265X_LED_CURRENT_LIMIT_12_5MA, AS7265x_LED_WHITE);
}

void loop() {
  if (!Serial.available()) return;
  char command = Serial.read();
  if (command != 'd' && command != 'w' && command != 's') return;
  sensor.disableBulb(AS7265x_LED_UV);
  if (command != 'd') {
    sensor.enableBulb(AS7265x_LED_IR);
    sensor.enableBulb(AS7265x_LED_WHITE);
  }
  delay(100);
  sensor.takeMeasurements();
  sensor.disableBulb(AS7265x_LED_WHITE);
  sensor.disableBulb(AS7265x_LED_IR);
  uint16_t counts[] = {sensor.getT(), sensor.getU(), sensor.getV(),
                       sensor.getW(), sensor.getK(), sensor.getL()};
  Serial.print(command);
  for (uint16_t count : counts) {
    Serial.print(',');
    Serial.print(count);
  }
  Serial.println();
}
