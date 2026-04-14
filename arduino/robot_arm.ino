#include <Servo.h>

// ---------------- SERVOS ----------------
Servo base, shoulder, elbow, pitch, roll, gripper;

// ---------------- PINS ----------------
int BASE_PIN = 3;
int SHOULDER_PIN = 5;
int ELBOW_PIN = 6;
int PITCH_PIN = 9;
int ROLL_PIN = 10;
int GRIPPER_PIN = 11;

// ---------------- CALIBRATION ----------------
int BASE_HOME = 130;
int SHOULDER_ZERO = 42;
int ELBOW_ZERO = 75;
int PITCH_ZERO = 0;
int ROLL_ZERO = 80;

// ---------------- CURRENT POSITIONS ----------------
int basePos = BASE_HOME;
int shoulderPos = SHOULDER_ZERO;
int elbowPos = ELBOW_ZERO;
int pitchPos = PITCH_ZERO;
int rollPos = ROLL_ZERO;
int gripperPos = 150;

// ---------------- SMOOTH MOVE FUNCTION ----------------
void moveSmooth(Servo &s, int &current, int target) {
  int step = (target > current) ? 1 : -1;

  while (current != target) {
    current += step;
    s.write(current);
    delay(10);   // ↑ increase for smoother motion
  }
}

// ---------------- SETUP ----------------
void setup() {
  Serial.begin(9600);

  base.attach(BASE_PIN);
  shoulder.attach(SHOULDER_PIN);
  elbow.attach(ELBOW_PIN);
  pitch.attach(PITCH_PIN);
  roll.attach(ROLL_PIN);
  gripper.attach(GRIPPER_PIN);

  base.write(basePos);
  shoulder.write(shoulderPos);
  elbow.write(elbowPos);
  pitch.write(pitchPos);
  roll.write(rollPos);
  gripper.write(gripperPos);

  Serial.println("READY");
}

// ---------------- LOOP ----------------
void loop() {
  if (Serial.available()) {

    int b = Serial.parseInt();
    int s = Serial.parseInt();
    int e = Serial.parseInt();
    int p = Serial.parseInt();
    int r = Serial.parseInt();
    int g = Serial.parseInt();

    if (Serial.read() == '\n') {

      moveSmooth(base,     basePos,     b);
      moveSmooth(shoulder, shoulderPos, SHOULDER_ZERO + s);
      moveSmooth(elbow,    elbowPos,    ELBOW_ZERO + e);
      moveSmooth(pitch,    pitchPos,    PITCH_ZERO + p);
      moveSmooth(roll,     rollPos,     ROLL_ZERO + r);
      moveSmooth(gripper,  gripperPos,  g);
    }
  }
}
