# Dump Truck Carry-Back Detection System

## Overview

A computer-vision-based system designed to detect residual material
(carry-back) remaining inside a mining dump truck after the dumping
operation.

The system combines YOLO-based image segmentation, threshold-based
decision making, Python control logic, and an Arduino-based hardware
controller to automate the detection and response process.

## System Architecture

Camera
   ↓
YOLO Segmentation
   ↓
Residue Analysis
   ↓
Coverage + Largest Blob
   ↓
Threshold Decision
   ↓
Python Main Controller
   ↓
Arduino
   ↓
Linear Actuator / Scraper

## Project Components

### Arduino Controller

`arduino/dump_truck_controller.ino`

Controls the hardware operations of the system, including the linear
actuator, stepper motors, and MPU6050-based inclination measurement.

It also communicates with the Python controller through serial
commands.

### Threshold Analysis

`python/threshold_analysis.py`

Processes test images using the YOLO segmentation model and calculates:

- Residue pixels
- Coverage percentage
- Largest detected blob
- Detection confidence
- Scrape / No Scrape decision

The analysis results are saved for evaluation.

### Main Controller

`python/dump_controller.py`

The main program coordinates the complete process.

It:

1. Initializes the YOLO model.
2. Detects the camera.
3. Communicates with the Arduino.
4. Analyzes the dump truck bed using image segmentation.
5. Calculates residue coverage and largest blob size.
6. Compares the results with predefined thresholds.
7. Commands the Arduino to perform the required operation.
8. Rechecks the bed after scraping when necessary.

## Technologies Used

- Python
- Arduino
- YOLO
- Ultralytics
- OpenCV
- NumPy
- Pandas
- PySerial
- MPU6050
- Stepper Motor
- Linear Actuator
- Computer Vision

## Detection Logic

The system uses two main parameters for carry-back detection:

- Residue coverage percentage
- Largest detected blob size

If either parameter exceeds its corresponding threshold, the system
determines that residual material is present and initiates the
scraping operation.

## Workflow

1. The system checks the dump truck bed.
2. Initial material presence is determined.
3. The bed is raised.
4. The dumping operation is allowed to proceed.
5. The camera captures the bed after dumping.
6. YOLO segmentation identifies remaining material.
7. Residue coverage and blob size are calculated.
8. The values are compared with the defined thresholds.
9. If carry-back is detected, the scraper is activated.
10. The system checks the bed again.
11. Once the bed is clean, the bed is lowered and the process ends.

## Future Improvements

- Improve robustness under different lighting conditions.
- Improve model accuracy with a larger and more diverse dataset.
- Optimize the system for real-time deployment.
- Deploy the computer-vision system on an edge computing platform.
- Integrate the system with industrial mining equipment.