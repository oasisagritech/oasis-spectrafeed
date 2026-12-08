// Runs hardware/head/head.ino unchanged on a PC, with the AS7265x Triad replaced by a simple
// optical model: two onboard LEDs light either the white reference tile or the hay sample,
// six channels (730-940 nm) integrate the reflected light, and the counts are clipped at 65535.
//
//   spectrafeed_host --commands dws
//   spectrafeed_host --commands dws --sample 0.35,0.36,0.37,0.38,0.36,0.30 --ambient 50
//   spectrafeed_host --absent-ms 7000
//
// Output is exactly what the Pico would print on USB serial.

#include <deque>
#ifdef _WIN32
#include <fcntl.h>
#include <io.h>
#endif
#include <random>
#include <vector>

#include "arduino_shim.h"
#include "SparkFun_AS7265X.h"

HardwareSerial Serial;
TwoWire Wire;

namespace sim {
unsigned long now_ms = 0, stop_after_ms = 0;

const double CHANNEL_NM[6] = {730, 760, 810, 860, 900, 940};

struct Scenario {
  bool present = true;
  double brightness = 1.0;       // overall optical throughput; 1.0 puts the white tile near 30% of full scale
  double ambient = 0.0;          // stray light reaching the sensor through the hood, counts at 16x gain
  double ambient_s = 0.0;        // extra stray light only while the sample is read (hood lifted, room changed)
  double white_reflectance = 0.98;
  double sample[6] = {0.42, 0.43, 0.44, 0.45, 0.43, 0.38};  // assumed dry hay reflectance
  double dark_counts = 20.0;     // electronic offset
  double noise_counts = 2.0;     // read noise, 1 SD
  unsigned seed = 1;
  std::deque<char> input;
  int idle_loops = 2;
} sc;

std::mt19937 rng;
bool led_on[3] = {false, false, false};
int led_code[3] = {0, 0, 0};
int gain_code = AS7265X_GAIN_64X;
int cycles = 50;
uint16_t last[6] = {0};
char current_command = 0;

int serial_available() { return (int)sc.input.size(); }
int serial_read() {
  if (sc.input.empty()) return -1;
  char c = sc.input.front();
  sc.input.pop_front();
  current_command = c;
  return c;
}

bool sensor_present() { return sc.present; }
void sensor_configure(int g, int c) { gain_code = g; cycles = c; }
void sensor_led(int device, bool on) { led_on[device] = on; }
void sensor_led_current(int device, int code) { led_code[device] = code; }

// Relative irradiance of each LED at the six channels. The white LED is a phosphor type whose
// output falls steeply beyond 700 nm; the IR LED peaks at 875 nm. Shapes are assumptions
// (see sim/README.md); only their ratios matter here.
double led_light(int ch) {
  double nm = CHANNEL_NM[ch];
  double white = 0.30 * std::exp(-(nm - 650.0) / 45.0);
  double d = nm - 875.0, w = 20.0;  // IR LED: FWHM about 40 nm, with a Lorentzian tail
  double ir = 0.9 * std::exp(-0.5 * (d / 17.0) * (d / 17.0)) + 0.1 / (1.0 + (d / w) * (d / w));
  double current = 1.0 + led_code[AS7265x_LED_WHITE];  // 12.5 mA = 1, 25 mA = 2 ...
  return (led_on[AS7265x_LED_WHITE] ? white * current : 0.0) +
         (led_on[AS7265x_LED_IR] ? ir * (1.0 + led_code[AS7265x_LED_IR]) : 0.0);
}

double gain_factor() {
  const double g[4] = {1.0, 3.7, 16.0, 64.0};
  return g[gain_code] / 16.0;
}

void sensor_measure(unsigned long) {
  // Box-Muller on mt19937 so Windows and Linux draw the same numbers (std::normal_distribution does not).
  auto noise = [](std::mt19937 &g) {
    double u1 = (g() + 1.0) / 4294967297.0, u2 = (g() + 1.0) / 4294967297.0;
    return sc.noise_counts * std::sqrt(-2.0 * std::log(u1)) * std::cos(6.283185307179586 * u2);
  };
  double scale = sc.brightness * 21000.0 * gain_factor() * (cycles / 49.0);
  for (int ch = 0; ch < 6; ++ch) {
    double target = current_command == 'w' ? sc.white_reflectance
                  : current_command == 's' ? sc.sample[ch] : 0.0;
    double stray = sc.ambient * gain_factor() * (cycles / 49.0) +
                   (current_command == 's' ? sc.ambient_s * gain_factor() * (cycles / 49.0) : 0.0);
    double counts = sc.dark_counts + scale * led_light(ch) * target + stray + noise(rng);
    last[ch] = (uint16_t)std::max(0.0, std::min(65535.0, std::round(counts)));
  }
}

uint16_t sensor_count(int ch) { return last[ch]; }
}  // namespace sim

// The firmware itself, unchanged.
#include "../../hardware/head/head.ino"

static void parse_list(const std::string &text, double *out) {
  size_t start = 0;
  for (int i = 0; i < 6; ++i) {
    size_t comma = text.find(',', start);
    out[i] = std::atof(text.substr(start, comma - start).c_str());
    start = comma + 1;
  }
}

int main(int argc, char **argv) {
  using sim::sc;
  for (int i = 1; i + 1 < argc; i += 2) {
    std::string flag = argv[i], value = argv[i + 1];
    if (flag == "--commands") for (char c : value) sc.input.push_back(c);
    else if (flag == "--sample") parse_list(value, sc.sample);
    else if (flag == "--white") sc.white_reflectance = std::atof(value.c_str());
    else if (flag == "--brightness") sc.brightness = std::atof(value.c_str());
    else if (flag == "--ambient") sc.ambient = std::atof(value.c_str());
    else if (flag == "--ambient-sample") sc.ambient_s = std::atof(value.c_str());
    else if (flag == "--seed") sc.seed = (unsigned)std::atoi(value.c_str());
    else if (flag == "--absent-ms") { sc.present = false; sim::stop_after_ms = std::atol(value.c_str()); }
    else { std::fprintf(stderr, "unknown option %s\n", flag.c_str()); return 2; }
  }
#ifdef _WIN32
  _setmode(_fileno(stdout), _O_BINARY);  // send CR LF exactly as the Pico does
#endif
  sim::rng.seed(sc.seed);
  try {
    setup();  // without a sensor this never returns; the time budget stops it
    while (!sc.input.empty() || sc.idle_loops-- > 0) loop();
  } catch (const sim::Stop &) {
  }
  std::fflush(stdout);
  std::fprintf(stderr, "virtual time %lu ms\n", sim::now_ms);
  return 0;
}
