---
title: Computed torque control of the Dexter 6 Pro
one_liner: A model of the lab's 6-DOF arm in Simscape Multibody, built from its CAD export, with computed torque control in MATLAB and Simulink.
short: Model-based torque control of a 6-DOF arm, tested in Simulink.
status: simulation
period: July 2026 to August 2026
areas: [control, manipulation]
contexts: [bridge]
featured: false
order: 7
platform: Dexter 6 Pro, modeled in Simscape Multibody
tools: [MATLAB, Simulink, Simscape Multibody, SOLIDWORKS, URDF]
role: Exported the robot model, implemented the controller and wrote the workflow manual.
experience_note: Modeled the arm in Simscape Multibody and implemented computed torque control.
pipeline:
  - SOLIDWORKS model of the arm
  - URDF export
  - Simscape Multibody model
  - Computed torque controller in MATLAB and Simulink
---

## What it does

Computed torque control uses the arm's dynamic model to calculate the joint torques needed to follow a trajectory. The model cancels the nonlinear dynamics, and feedback corrects the remaining position and velocity error.

## What I built

- The URDF of the arm, exported from SOLIDWORKS.
- The Simscape Multibody model made from that export.
- The controller, implemented in MATLAB and Simulink.
- A step-by-step manual, from CAD to controller, written so the workflow can be repeated on other robots.

## Limits

The controller was tested only in simulation, in MATLAB Simulink. It has not run on the real arm.
