// Minimal Arduino API for running SpectraFeed firmware on a PC.
// Only what hardware/head/head.ino uses. Time is virtual: delay() advances a counter and never sleeps.
#pragma once

#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>

typedef unsigned char byte;
#define F(text) (text)

namespace sim {
struct Stop {};                    // thrown by delay() when the run's time budget is spent
extern unsigned long now_ms, stop_after_ms;
int serial_available();
int serial_read();
}  // namespace sim

inline void delay(unsigned long ms) {
  sim::now_ms += ms;
  if (sim::stop_after_ms && sim::now_ms >= sim::stop_after_ms) throw sim::Stop{};
}
inline unsigned long millis() { return sim::now_ms; }

class HardwareSerial {
 public:
  void begin(unsigned long) {}
  int available() { return sim::serial_available(); }
  int read() { return sim::serial_read(); }
  void print(const char *s) { std::fputs(s, stdout); }
  void print(char c) { std::fputc(c, stdout); }
  void print(unsigned int v) { std::printf("%u", v); }
  void print(int v) { std::printf("%d", v); }
  void print(unsigned long v) { std::printf("%lu", v); }
  void println() { std::fputs("\r\n", stdout); }  // Arduino println ends lines with CR LF
  void println(const char *s) { print(s); println(); }
};

class TwoWire {
 public:
  void begin() {}
};

extern HardwareSerial Serial;
extern TwoWire Wire;
