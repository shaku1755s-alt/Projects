// Pin Definitions
const int PIR_PIN = 2;   // PIR Sensor Signal Pin
const int RED_LED = 8;   // Red LED Pin
const int GREEN_LED = 9; // Green LED Pin

void setup() {
  pinMode(PIR_PIN, INPUT);
  pinMode(RED_LED, OUTPUT);
  pinMode(GREEN_LED, OUTPUT);

  // Initialize: Red ON, Green OFF
  digitalWrite(RED_LED, HIGH);
  digitalWrite(GREEN_LED, LOW);
  
  // Allow time for PIR sensor to calibrate (approx 10-15 seconds)
  delay(15000); 
}

void loop() {
  int motionDetected = digitalRead(PIR_PIN);

  if (motionDetected == HIGH) {
    // Motion detected -> Turn Green ON, Red OFF
    digitalWrite(RED_LED, LOW);
    digitalWrite(GREEN_LED, HIGH);
  } else {
    // No motion -> Turn Red ON, Green OFF
    digitalWrite(RED_LED, HIGH);
    digitalWrite(GREEN_LED, LOW);
  }

  delay(100); // Short delay for stability
}
