// ===== Pathfinders race bot + gripper arm: ELRS (CRSF), BTS7960 chips and 74HC244 on the board, 4x MG995, PCB v5.2 (also fits v5.0 and v5.1) =====
// Libraries: AlfredoCRSF, ESP32Servo
//
// CH4 arm switch   : off = everything stopped (within 0.5 s when the arm is fitted)
// CH5 mode switch  : low = DRIVE, high = ARM (wheels stop, sticks move the arm)
// CH6 invert switch: high when the bot is upside down (race setup, no arm)
// CH7 gripper      : low = open, high = closed (ARM mode only)
//
// DRIVE: same feel as before. CH1 steer, CH2 throttle, CH3 sensitivity, CH10 steering weight.
// ARM  : CH1 = base left/right, CH2 = shoulder, CH3 = elbow. Let go and the arm holds still.
//        CH3 must rest in the middle for the elbow. If yours stays where you leave it, move CH_ELBOW.
//
// LED: red = no radio, blue = disarmed, green = drive, purple = drive inverted, yellow = arm mode

#include <AlfredoCRSF.h>
#include <HardwareSerial.h>
#include <ESP32Servo.h>

const bool ARM_FITTED = true;             // false for races

const int ELRS_RX_PIN = 16, ELRS_TX_PIN = 17;
const uint32_t CRSF_BAUD = 420000;

const int R_RPWM = 33, R_LPWM = 32;       // right BTS
const int L_RPWM = 25, L_LPWM = 26;       // left BTS
const int BTS_EN = 13;                    // enables all four BTS7960 chips. Low for a moment resets one that shut down hot
const int LED_R = 18, LED_G = 19, LED_B = 21;

const float LEFT_TRIM = 1.00, RIGHT_TRIM = 1.00;   // lower the faster side, e.g. 0.96

const int CH_STEER = 1, CH_THROTTLE = 2, CH_SENS = 3, CH_ARM = 4, CH_MODE = 5, CH_INVERT = 6, CH_GRIP = 7;
const int TUNING_CHANNEL = 10;
const int CH_BASE = 1, CH_SHOULDER = 2, CH_ELBOW = 3;
const int ON_THRESHOLD = 1700, ARM_THRESHOLD = 1500;

// ---- Arm joints. Limits come from the 3D model, in degrees of the arm itself ----
// base: 0 = straight ahead. shoulder and elbow: measured from level, 90 = straight up, minus = pointing down.
// mid is the pose where the servo sits at 90. Power each servo to 90 first, THEN push its horn on in that pose.
// dir: if a joint moves the wrong way with the horn OFF, change its 1 to -1.
struct Joint { int pin; float minDeg, maxDeg, mid, degPerSec; int dir; float pos; };
Joint base     = {23, -45,  45,   0,   45, 1,   0};
Joint shoulder = {22,  40, 105,  72.5, 35, 1,  72.5};
Joint elbow    = { 4, -65,  25, -20,   35, 1, -20};
Joint grip     = {27, -15,  15,   0,   60, 1, -15};   // jaws only have 30 degrees of travel in total
const float GRIP_OPEN = -15, GRIP_CLOSED = 10;        // stop just as the cube is held, do not stall the servo
const float ELBOW_GAP_MIN = 30, ELBOW_GAP_MAX = 150;  // shoulder minus elbow, keeps the links from folding flat
const float ARM_SPEED = 0.40;                         // wheel power cap while the arm is fitted, so it does not tip
const float ARM_RAMP = 0.80;                          // wheel power change per second with the arm fitted: full to stop in 0.5 s

AlfredoCRSF crsf;
Servo sBase, sShoulder, sElbow, sGrip;
bool servosOn = false;
float currentSteeringWeight = 0.6;

void drivePins(int fwd, int rev, float v) {
  int pwm = (int)(constrain(v, -1.0f, 1.0f) * 255);
  analogWrite(fwd, pwm > 0 ? pwm : 0);
  analogWrite(rev, pwm < 0 ? -pwm : 0);
}
void setLeft(float v)  { drivePins(L_RPWM, L_LPWM, v * LEFT_TRIM); }
void setRight(float v) { drivePins(R_RPWM, R_LPWM, v * RIGHT_TRIM); }
void allOff()          { setLeft(0); setRight(0); }

// With the arm fitted the bot is front heavy, and a sudden stop could lift the back wheels.
// So power changes gradually, also when disarming or losing the radio. Races are not affected.
float nowLeft = 0, nowRight = 0;
void driveTo(float left, float right, float dt) {
  if (ARM_FITTED) {
    float step = ARM_RAMP * dt;
    nowLeft  += constrain(left  - nowLeft,  -step, step);
    nowRight += constrain(right - nowRight, -step, step);
  } else {
    nowLeft = left; nowRight = right;
  }
  setLeft(nowLeft); setRight(nowRight);
}
void resetDrivers() { digitalWrite(BTS_EN, LOW); delayMicroseconds(100); digitalWrite(BTS_EN, HIGH); }
void led(bool r, bool g, bool b) { digitalWrite(LED_R, r); digitalWrite(LED_G, g); digitalWrite(LED_B, b); }

float stick(int ch) {                      // -1..1 with a small dead zone
  float v = constrain((crsf.getChannel(ch) - 1500) / 500.0f, -1.0f, 1.0f);
  return fabsf(v) < 0.06f ? 0.0f : v;
}

int servoDeg(const Joint &j) { return (int)lroundf(90 + j.dir * (j.pos - j.mid)); }
void writeServos() {
  sBase.write(servoDeg(base)); sShoulder.write(servoDeg(shoulder));
  sElbow.write(servoDeg(elbow)); sGrip.write(servoDeg(grip));
}
void attachServos() {                      // first pulse is the start pose, so keep hands clear
  Servo *s[] = {&sBase, &sShoulder, &sElbow, &sGrip};
  int pins[] = {base.pin, shoulder.pin, elbow.pin, grip.pin};
  for (int i = 0; i < 4; i++) { s[i]->setPeriodHertz(50); s[i]->attach(pins[i], 500, 2400); }
  servosOn = true;
  writeServos();
}
void jog(Joint &j, float cmd, float dt) { j.pos = constrain(j.pos + cmd * j.degPerSec * dt, j.minDeg, j.maxDeg); }
void moveTo(Joint &j, float target, float dt) {
  float step = j.degPerSec * dt;
  target = constrain(target, j.minDeg, j.maxDeg);
  j.pos += constrain(target - j.pos, -step, step);
}

bool gapOk() { float g = shoulder.pos - elbow.pos; return g >= ELBOW_GAP_MIN && g <= ELBOW_GAP_MAX; }

void runArm(float dt) {
  if (!servosOn) attachServos();
  jog(base, stick(CH_BASE), dt);
  float s0 = shoulder.pos, e0 = elbow.pos;
  jog(shoulder, stick(CH_SHOULDER), dt);
  if (!gapOk()) shoulder.pos = s0;
  jog(elbow, stick(CH_ELBOW), dt);
  if (!gapOk()) elbow.pos = e0;
  moveTo(grip, crsf.getChannel(CH_GRIP) > ON_THRESHOLD ? GRIP_CLOSED : GRIP_OPEN, dt);
  writeServos();
}

void runDrive(bool inverted, float dt) {
  float throttle = constrain((crsf.getChannel(CH_THROTTLE) - 1500) / 500.0f, -1.0f, 1.0f);
  float steering = constrain((crsf.getChannel(CH_STEER)    - 1500) / 500.0f, -1.0f, 1.0f);
  steering *= constrain(map(crsf.getChannel(CH_SENS), 1000, 2000, 60, 100) / 100.0f, 0.6f, 1.0f);
  steering *= (1.0f - fabsf(throttle)) + 0.5f;
  float rawTuning = constrain((float)crsf.getChannel(TUNING_CHANNEL), 1000.0f, 2000.0f);
  currentSteeringWeight = max((rawTuning - 1000.0f) / 1000.0f, 0.1f);
  if (inverted) throttle = -throttle;      // on its back, only forward/reverse swap
  float turn = steering * currentSteeringWeight;
  float cap = ARM_FITTED ? ARM_SPEED : 1.0f;
  driveTo(constrain(throttle + turn, -1.0f, 1.0f) * cap, constrain(throttle - turn, -1.0f, 1.0f) * cap, dt);
}

void setup() {
  const int pins[] = {BTS_EN, R_RPWM, R_LPWM, L_RPWM, L_LPWM, LED_R, LED_G, LED_B};
  for (int p : pins) { pinMode(p, OUTPUT); digitalWrite(p, LOW); }
  allOff();
  Serial.begin(115200);
  Serial2.begin(CRSF_BAUD, SERIAL_8N1, ELRS_RX_PIN, ELRS_TX_PIN);
  crsf.begin(Serial2);
}

void loop() {
  static uint32_t last = millis();
  crsf.update();
  uint32_t now = millis();
  float dt = min((now - last) / 1000.0f, 0.05f);
  last = now;

  bool linked   = crsf.isLinkUp();
  bool armed    = linked && crsf.getChannel(CH_ARM) >= ARM_THRESHOLD;
  bool armMode  = armed && ARM_FITTED && crsf.getChannel(CH_MODE) > ON_THRESHOLD;
  bool inverted = !armMode && crsf.getChannel(CH_INVERT) > ON_THRESHOLD;

  static bool wasArmed = false;
  if (armed && !wasArmed) resetDrivers();             // if a side goes dead from heat: disarm, let it cool, arm again
  wasArmed = armed;

  if (!linked)       led(1, 0, 0);
  else if (!armed)   led(0, 0, 1);
  else if (armMode)  led(1, 1, 0);
  else if (inverted) led(1, 0, 1);
  else               led(0, 1, 0);

  if (!armed)  { driveTo(0, 0, dt); return; }       // wheels stop; the arm holds its last position
  if (armMode) { driveTo(0, 0, dt); runArm(dt); return; }
  runDrive(inverted, dt);
}
