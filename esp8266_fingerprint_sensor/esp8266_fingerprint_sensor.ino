/*
 * ESP8266 + R307 Fingerprint Sensor for Payment System
 * 
 * Hardware Connections:
 * ESP8266 NodeMCU -> R307 Fingerprint Sensor
 * 3.3V -> VCC (Red wire)
 * GND -> GND (Black wire)
 * D2 (GPIO5) -> TX (Yellow wire)
 * D1 (GPIO4) -> RX (Green wire)
 * 
 * Note: R307 operates at 3.3V, which is perfect for ESP8266
 * Some R307 modules might work with 5V, but 3.3V is safer
 * 
 * LED Status (Built-in LED):
 * ON - Ready for commands
 * FAST BLINK - Processing fingerprint operation
 * SLOW BLINK - Error state
 * OFF - Sensor error/not ready
 */

#include <Adafruit_Fingerprint.h>
#include <SoftwareSerial.h>

// Pin definitions for ESP8266 NodeMCU
#define FINGERPRINT_RX D1  // D2 - Connect to R307 TX (White)
#define FINGERPRINT_TX D2  // D1 - Connect to R307 RX (Green)
#define LED_PIN LED_BUILTIN  // Built-in LED

// Create software serial for fingerprint sensor
SoftwareSerial fingerprintSerial(FINGERPRINT_TX, FINGERPRINT_RX);
Adafruit_Fingerprint finger = Adafruit_Fingerprint(&fingerprintSerial);

// Global variables
uint8_t enrollId = 1;  // Start enrolling from ID 1
bool sensorReady = false;

void setup() {
  // Initialize serial communications
  Serial.begin(9600);
  fingerprintSerial.begin(57600);
  
  // Setup LED pin
  pinMode(LED_PIN, OUTPUT);
  digitalWrite(LED_PIN, HIGH); // Turn on LED (ready state)
  
  Serial.println("ESP8266 Fingerprint Sensor Starting...");
  
  // Initialize fingerprint sensor
  if (initializeSensor()) {
    sensorReady = true;
    Serial.println("SENSOR_READY");
    digitalWrite(LED_PIN, LOW); // LED ON indicates ready
  } else {
    Serial.println("SENSOR_ERROR");
    blinkLED(1000); // Slow blink for error
  }
}

void loop() {
  // Check for commands from Python
  if (Serial.available()) {
    String command = Serial.readStringUntil('\n');
    command.trim();
    
    if (!sensorReady) {
      Serial.println("SENSOR_NOT_READY");
      return;
    }
    
    if (command == "SCAN_FINGERPRINT") {
      scanFingerprint();
    } else if (command == "ENROLL_FINGERPRINT") {
      enrollFingerprint();
    } else if (command == "DELETE_ALL") {
      deleteAllFingerprints();
    } else if (command == "GET_COUNT") {
      getTemplateCount();
    } else {
      Serial.println("UNKNOWN_COMMAND");
    }
  }
  
  delay(100); // Small delay to prevent overwhelming the system
}

bool initializeSensor() {
  Serial.println("Initializing R307 fingerprint sensor...");
  
  // Try to establish communication with sensor
  if (finger.verifyPassword()) {
    Serial.println("Found fingerprint sensor!");
  } else {
    Serial.println("Did not find fingerprint sensor :(");
    return false;
  }
  
  // Get sensor parameters
  finger.getParameters();
  Serial.print("Status: 0x"); Serial.println(finger.status_reg, HEX);
  Serial.print("Sys ID: 0x"); Serial.println(finger.system_id, HEX);
  Serial.print("Capacity: "); Serial.println(finger.capacity);
  Serial.print("Security level: "); Serial.println(finger.security_level);
  Serial.print("Device address: "); Serial.println(finger.device_addr, HEX);
  Serial.print("Packet length: "); Serial.println(finger.packet_len);
  Serial.print("Baud rate: "); Serial.println(finger.baud_rate);
  
  return true;
}

void scanFingerprint() {
  Serial.println("SCAN_START");
  digitalWrite(LED_PIN, HIGH); // Turn off LED during scan
  
  // Wait for finger to be placed
  int timeout = 0;
  while (finger.getImage() != FINGERPRINT_OK) {
    delay(100);
    timeout++;
    if (timeout > 100) { // 10 second timeout
      Serial.println("SCAN_TIMEOUT");
      digitalWrite(LED_PIN, LOW);
      return;
    }
    
    // Fast blink during waiting
    if (timeout % 5 == 0) {
      digitalWrite(LED_PIN, !digitalRead(LED_PIN));
    }
  }
  
  Serial.println("FINGER_DETECTED");
  
  // Convert image to template
  uint8_t p = finger.image2Tz();
  if (p != FINGERPRINT_OK) {
    Serial.println("CONVERSION_ERROR");
    digitalWrite(LED_PIN, LOW);
    return;
  }
  
  // Search for match
  p = finger.fingerFastSearch();
  if (p == FINGERPRINT_OK) {
    // Found a match
    Serial.print("FINGERPRINT_DATA:");
    Serial.print("ID_");
    Serial.println(finger.fingerID);
  } else if (p == FINGERPRINT_NOTFOUND) {
    Serial.println("NO_MATCH_FOUND");
  } else {
    Serial.println("SCAN_FAILED");
  }
  
  digitalWrite(LED_PIN, LOW); // LED back to ready state
}

void enrollFingerprint() {
  Serial.println("ENROLLMENT_START");
  
  // Find available slot
  int id = findNextAvailableId();
  if (id == -1) {
    Serial.println("ENROLLMENT_FAILED:STORAGE_FULL");
    return;
  }
  
  Serial.print("ENROLL_ID:");
  Serial.println(id);
  
  // Step 1: First fingerprint capture
  Serial.println("PLACE_FINGER");
  if (!waitForFingerAndCapture()) {
    Serial.println("ENROLLMENT_FAILED:FIRST_CAPTURE_FAILED");
    return;
  }
  
  uint8_t p = finger.image2Tz(1);
  if (p != FINGERPRINT_OK) {
    Serial.println("ENROLLMENT_FAILED:FIRST_CONVERSION_FAILED");
    return;
  }
  
  Serial.println("REMOVE_FINGER");
  delay(2000);
  
  // Wait for finger to be removed
  while (finger.getImage() == FINGERPRINT_OK) {
    delay(100);
  }
  
  // Step 2: Second fingerprint capture
  Serial.println("PLACE_AGAIN");
  if (!waitForFingerAndCapture()) {
    Serial.println("ENROLLMENT_FAILED:SECOND_CAPTURE_FAILED");
    return;
  }
  
  p = finger.image2Tz(2);
  if (p != FINGERPRINT_OK) {
    Serial.println("ENROLLMENT_FAILED:SECOND_CONVERSION_FAILED");
    return;
  }
  
  // Create model
  p = finger.createModel();
  if (p == FINGERPRINT_OK) {
    Serial.println("PRINTS_MATCHED");
  } else if (p == FINGERPRINT_PACKETRECIEVEERR) {
    Serial.println("ENROLLMENT_FAILED:COMMUNICATION_ERROR");
    return;
  } else if (p == FINGERPRINT_ENROLLMISMATCH) {
    Serial.println("ENROLLMENT_FAILED:PRINTS_DID_NOT_MATCH");
    return;
  } else {
    Serial.println("ENROLLMENT_FAILED:UNKNOWN_ERROR");
    return;
  }
  
  // Store model
  p = finger.storeModel(id);
  if (p == FINGERPRINT_OK) {
    Serial.print("ENROLLMENT_COMPLETE:ID_");
    Serial.println(id);
    digitalWrite(LED_PIN, LOW);
  } else {
    Serial.println("ENROLLMENT_FAILED:STORAGE_ERROR");
  }
}

bool waitForFingerAndCapture() {
  digitalWrite(LED_PIN, HIGH); // Turn off LED during operation
  
  int timeout = 0;
  while (finger.getImage() != FINGERPRINT_OK) {
    delay(100);
    timeout++;
    if (timeout > 200) { // 20 second timeout
      digitalWrite(LED_PIN, LOW);
      return false;
    }
    
    // Fast blink during waiting
    if (timeout % 5 == 0) {
      digitalWrite(LED_PIN, !digitalRead(LED_PIN));
    }
  }
  
  return true;
}

int findNextAvailableId() {
  // Check slots 1 to 127 (R307 capacity)
  for (int i = 1; i <= 127; i++) {
    uint8_t p = finger.loadModel(i);
    if (p == FINGERPRINT_PACKETRECIEVEERR) {
      continue; // Try next slot
    } else if (p != FINGERPRINT_OK) {
      return i; // Found available slot
    }
  }
  return -1; // No available slots
}

void deleteAllFingerprints() {
  Serial.println("DELETE_ALL_START");
  
  uint8_t p = finger.emptyDatabase();
  if (p == FINGERPRINT_OK) {
    Serial.println("DELETE_ALL_SUCCESS");
  } else {
    Serial.println("DELETE_ALL_FAILED");
  }
}

void getTemplateCount() {
  finger.getTemplateCount();
  Serial.print("TEMPLATE_COUNT:");
  Serial.println(finger.templateCount);
}

void blinkLED(int interval) {
  static unsigned long lastBlink = 0;
  static bool ledState = false;
  
  if (millis() - lastBlink >= interval) {
    ledState = !ledState;
    digitalWrite(LED_PIN, ledState ? LOW : HIGH); // Inverted logic for NodeMCU
    lastBlink = millis();
  }
}

/*
 * HARDWARE SETUP INSTRUCTIONS:
 * 
 * 1. ESP8266 NodeMCU Pin Connections:
 *    - 3.3V pin -> R307 VCC (Red wire)
 *    - GND pin -> R307 GND (Black wire) 
 *    - D1 (GPIO5) -> R307 TX (White wire)
 *    - D2 (GPIO4) -> R307 RX (Green wire)
 * 
 * 2. R307 Sensor Wiring:
 *    Most R307 sensors use this color coding:
 *    - Red: VCC (3.3V)
 *    - Black: GND
 *    - White: TX (Transmit from sensor)
 *    - Green: RX (Receive to sensor)
 *    - Yellow: WAKE (not used, can leave disconnected)
 *    - Blue: Not used
 * 
 * 3. Power Requirements:
 *    - R307 typically works with 3.3V (some variants need 5V)
 *    - Current consumption: ~50-120mA during operation
 *    - ESP8266 can provide sufficient current from 3.3V pin
 * 
 * 4. Software Serial Configuration:
 *    - R307 default baud rate: 57600
 *    - Communication protocol: TTL Serial
 *    - Data bits: 8, Stop bits: 1, Parity: None
 * 
 * 5. Testing the Connection:
 *    - Upload this code to ESP8266
 *    - Open Serial Monitor at 9600 baud
 *    - You should see "SENSOR_READY" if connection is successful
 *    - Built-in LED should turn ON when ready
 * 
 * 6. Troubleshooting:
 *    - If you see "SENSOR_ERROR", check wiring
 *    - Try swapping TX/RX connections if no communication
 *    - Some R307 modules need 5V instead of 3.3V
 *    - Ensure good power supply connection
 * 
 * 7. Python Integration:
 *    - This Arduino code communicates with the Python fingerprint_sensor.py
 *    - Commands: SCAN_FINGERPRINT, ENROLL_FINGERPRINT, DELETE_ALL, GET_COUNT
 *    - Responses are sent back to Python via Serial
 */
