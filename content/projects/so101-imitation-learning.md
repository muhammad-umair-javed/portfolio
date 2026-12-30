---
title: Imitation learning on the SO101 arm
one_liner: A low-cost arm that learns pick and place from teleoperated demonstrations, using an ACT policy and a single top camera.
short: A low-cost arm learns pick and place from demonstrations with an ACT policy.
clip: clips/so101.mp4
thumb: thumbs/so101-imitation-learning.jpg
status: complete
areas: [learning, manipulation]
contexts: []
featured: true
order: 1
platform: SO101, an open-source arm built from 3D printed parts, with a leader arm for teleoperation
tools: [ACT (Action Chunking with Transformers), Imitation learning, Teleoperation, Python]
role: Built and configured the arms, collected the demonstrations, then trained and evaluated the policy on hardware.
hero: so101/so101.jpg
hero_alt: The orange SO101 arm holding a dark block above a round white tray
hero_caption: The SO101 arm placing a block into a tray.
video: so101/so101_pick_and_place.mp4
video_caption: Pick and place on the SO101 arm.
pipeline:
  - Leader arm, moved by hand
  - Follower arm copies the motion while the top camera records
  - Demonstration dataset
  - ACT policy training
  - Policy runs on the real arm
---

## What it does

The arm learns to pick and place an object from demonstrations instead of a hand-written motion plan. I move a leader arm, the SO101 follows, and the recorded camera images and joint positions become the training data for an ACT policy.

## What I built

- The arm itself, assembled from 3D printed parts and configured.
- The teleoperation setup with a leader arm, used to collect the demonstrations.
- The training and evaluation of the policy on the real arm, with a single top camera.

## Limits

The policy was fragile. Changes in object placement or lighting were enough to affect it.

## What I want to investigate next

My other manipulation projects rely on predefined motions, which are repeatable but limited to the cases I planned for. This project showed the opposite trade: behavior learned from data, but sensitive to conditions outside that data. I want to study how learned policies can handle more variation.
