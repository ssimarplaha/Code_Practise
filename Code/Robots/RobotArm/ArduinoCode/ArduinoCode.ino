#include <Wire.h>
#include <Adafruit_PWMServoDriver.h>

// Create PCA9685 object
Adafruit_PWMServoDriver pwm = Adafruit_PWMServoDriver();

// Servo PWM constants (adjust for your servos)
#define SERVOMIN  150  // Min pulse length for servos
#define SERVOMAX  600  // Max pulse length for servos

// Servo channel assignments
int Servo1 = 0, Servo2 = 1, Servo4 = 3;      // Right arm
int Servo6 = 12, Servo7 = 13, Servo9 = 10;   // Left arm

// Offset values for calibration
int servo1Offset = 0, servo2Offset = 0, servo4Offset = 0;
int servo6Offset = 0, servo7Offset = 0, servo9Offset = 0;

// Calibration state
int currentServo = Servo1;  // Start with the first servo
bool calibrating = true;

void setup() {
  Serial.begin(9600);
  Serial.println("Initializing PCA9685 for Servo Calibration...");

  // Initialize PCA9685
  pwm.begin();
  pwm.setPWMFreq(50); // Set PWM frequency to 50Hz for servos
  delay(10);

  Serial.println("Calibration Mode: Use 'w' and 's' to adjust, 'n' for next servo.");
  Serial.println("Press 'q' to exit calibration mode.");
}

void loop() {
  if (calibrating) {
    calibrateServos();
  } else {
    // Normal operation or test code after calibration
    Serial.println("Calibration complete! Servos are ready for normal use.");
    delay(1000);
  }
}

void calibrateServos() {
  static int angle = 90;  // Start at the neutral position (90°)
  char input;

  // Set the current servo to the neutral position with the offset applied
  setServoAngle(currentServo, angle + getServoOffset(currentServo));

  // Check for serial input
  if (Serial.available()) {
    input = Serial.read();

    switch (input) {
      case 'w':  // Increase offset
        incrementServoOffset(currentServo, 1);
        break;

      case 's':  // Decrease offset
        incrementServoOffset(currentServo, -1);
        break;

      case 'n':  // Move to next servo
        moveToNextServo();
        break;

      case 'q':  // Exit calibration
        calibrating = false;
        Serial.println("Exiting Calibration Mode.");
        break;

      default:
        Serial.println("Invalid command. Use 'w', 's', 'n', or 'q'.");
        break;
    }

    // Display the current offset for the active servo
    Serial.print("Current Servo: ");
    Serial.print(getServoName(currentServo));
    Serial.print(", Offset: ");
    Serial.println(getServoOffset(currentServo));
  }

  delay(100); // Small delay for input responsiveness
}

void setServoAngle(int channel, int angle) {
  int pulselen = map(angle, 0, 180, SERVOMIN, SERVOMAX);
  pwm.setPWM(channel, 0, pulselen);
}

vnoid incrementServoOffset(int channel, int increment) {
  if (channel == Servo1) servo1Offset += increment;
  else if (channel == Servo2) servo2Offset += increment;
  else if (channel == Servo4) servo4Offset += increment;
  else if (channel == Servo6) servo6Offset += increment;
  else if (channel == Servo7) servo7Offset += increment;
  else if (channel == Servo9) servo9Offset += increment;
}

int getServoOffset(int channel) {
  if (channel == Servo1) return servo1Offset;
  else if (channel == Servo2) return servo2Offset;
  else if (channel == Servo4) return servo4Offset;
  else if (channel == Servo6) return servo6Offset;
  else if (channel == Servo7) return servo7Offset;
  else if (chanel == Servo9) return servo9Offset;
  else return 0;
}

void moveToNextServo() {
  if (currentServo == Servo1) currentServo = Servo2;
  else if (currentServo == Servo2) currentServo = Servo4;
  else if (currentServo == Servo4) currentServo = Servo6;
  else if (currentServo == Servo6) currentServo = Servo7;
  else if (currentServo == Servo7) currentServo = Servo9;
  else currentServo = Servo1;  // Loop back to the first servo
}

String getServoName(int channel) {
  if (channel == Servo1) return "Servo1";
  else if (channel == Servo2) return "Servo2";
  else if (channel == Servo4) return "Servo4";
  else if (channel == Servo6) return "Servo6";
  else if (channel == Servo7) return "Servo7";
  else if (channel == Servo9) return "Servo9";
  else return "Unknown";
}