---
title: Robot-to-human object handover
one_liner: The Dexter 6 Pro picks up a small object and hands it to a person, using a depth camera to find the object and the hand. Built and tested in simulation and on the real arm.
short: A 6-DOF arm finds an open hand with a depth camera and brings an object to it.
clip: clips/handover.mp4
thumb: thumbs/robot-to-human-handover.jpg
status: ongoing
period: September 2026 to present
areas: [manipulation, perception]
contexts: [fyp]
featured: true
order: 2
platform: Dexter 6 Pro with an Intel RealSense D435i depth camera
tools: [ROS 2 Humble, Gazebo Fortress, MoveIt 2, MoveIt Task Constructor, MoveIt Servo, Ruckig, ros2_control, AprilTag, MediaPipe, C++, Python]
role: Team lead of the final year project. I am responsible for perception and handover, and implemented the pipeline in simulation and on the arm.
hero: handover/handover_real_arm.jpg
hero_alt: Dexter 6 Pro placing an orange cube into a person's open hand
hero_caption: The Dexter 6 Pro handing over a cube on the real arm.
video: handover/handover_demo.mp4
video_caption: The handover in simulation and on the real arm.
pipeline:
  - RealSense D435i camera
  - AprilTag finds the box and MediaPipe finds the hand, depth gives both positions
  - A registry keeps the latest detections in the robot frame
  - A manager node chooses the box and the handover target
  - MoveIt Task Constructor plans the pick and the handover
  - Dexter 6 Pro
pipeline_note: Simplified view of the data and command flow.
---

## What it does

This is the handover part of a coffee-serving robot that my final year project team is building, operated from a touch panel on a Jetson Orin Nano. For now the arm hands over a tagged test box instead of a cup. The D435i camera finds the box by the AprilTag on it, and MediaPipe detects the person's hand. The depth image gives the position of both. The arm picks up the box and brings it to the hand, with the motion planned by MoveIt Task Constructor (MTC).

## What I built

- A Gazebo simulation of the setup, where the simulated camera publishes the same topics as the real RealSense. This let me develop the whole pipeline in simulation first and then run it on the arm.
- The camera-to-robot calibration, so detections are expressed in the robot's frame.
- The perception nodes for the box and the hand, with positions taken from the depth image. Both publish in one common detection format, and a registry node keeps the latest detections.
- A manager node that chooses which box and which handover target to use, and refreshes the planning scene before each pick.
- The pick and the handover as one MTC task, for a hand that stays still.
- A dynamic version that follows a moving hand, using hand tracking, MoveIt Servo and Ruckig to limit jerk. I tested it on the real arm.
- A workaround for the gripper in simulation: Gazebo Fortress did not support its mimic joints, so the coupled joints are commanded directly.

![The hardware setup: depth camera, Dexter 6 Pro, computer and the box with its AprilTag](media/handover/handover_hardware.png)

![The handover setup in Gazebo](media/handover/gazebo_world.png)

## Result

The pipeline runs end to end in simulation and on the real arm. The video on this page shows both.

## Limits

The handover only works when the hand is inside the arm's reach. If the hand is too far away, the arm runs into a singularity. Holding the gripper pointing down during the handover also reduces the usable workspace.

## What I want to investigate next

The robot's motion and behavior are largely predefined, while people offer their hands in many different ways. I want to explore learning-based methods, including vision-language-action (VLA) models, for awkward hand poses, varied object placement and people who are not yet ready to receive.
