const int trigPin = 9;
const int echoPin = 10;
const int greenPin = 5;
const int yellowPin = 6;
const int redPin = 7;
const int buzzerPin = 8;

void setup() {
  pinMode(trigPin, OUTPUT);
  pinMode(echoPin, INPUT);
  pinMode(greenPin, OUTPUT);
  pinMode(yellowPin, OUTPUT);
  pinMode(redPin, OUTPUT);
  pinMode(buzzerPin, OUTPUT);
  Serial.begin(9600);
}

void loop() {
  digitalWrite(trigPin, LOW);
  delayMicroseconds(2);
  digitalWrite(trigPin, HIGH);
  delayMicroseconds(10);
  digitalWrite(trigPin, LOW);

  long duration = pulseIn(echoPin, HIGH);
  int distance = duration * 0.034 / 2;

  digitalWrite(greenPin, LOW);
  digitalWrite(yellowPin, LOW);
  digitalWrite(redPin, LOW);
  noTone(buzzerPin);

  if (distance > 0 && distance < 20) {
    digitalWrite(redPin, HIGH);
    tone(buzzerPin, 1000); // Fast beep/continuous tone
  } else if (distance >= 20 && distance < 50) {
    digitalWrite(yellowPin, HIGH);
    tone(buzzerPin, 500);
  } else if (distance >= 50 && distance < 100) {
    digitalWrite(greenPin, HIGH);
  }

  delay(100);
}
