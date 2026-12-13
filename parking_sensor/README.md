# Parking Sensor

An Arduino ultrasonic parking sensor that lights a green/yellow/red LED and sounds a buzzer as an object gets closer.

![Parking sensor demo](images/parking_sensor.jpg)

## Pin Map

| Component | Arduino Pin |
|-----------|-------------|
| HC-SR04 Trig | 9 |
| HC-SR04 Echo | 10 |
| Green LED | 5 |
| Yellow LED | 6 |
| Red LED | 7 |
| Buzzer | 8 |

## Behavior

| Distance | LED | Buzzer |
|----------|-----|--------|
| < 20 cm | Red | 1000 Hz |
| 20–50 cm | Yellow | 500 Hz |
| 50–100 cm | Green | Off |
| > 100 cm | Off | Off |

## Usage

Open `parking_sensor.ino` in the Arduino IDE, upload to an Uno, and wire as per the pin map.
