# Motion Sensor

An Arduino PIR motion detector that switches from a red LED (idle) to a green LED when motion is detected.

![Motion sensor demo](images/motion_sensor.jpg)

## Pin Map

| Component | Arduino Pin |
|-----------|-------------|
| PIR Signal | 2 |
| Red LED | 8 |
| Green LED | 9 |

## Behavior

| State | Red LED | Green LED |
|-------|---------|-----------|
| No motion | On | Off |
| Motion detected | Off | On |

The PIR needs ~15 s to calibrate at startup.
