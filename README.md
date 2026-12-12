# Apello

Blender add-on: move the active child's local transforms onto its parent and
zero the child, without anything moving in the world.

Typical use: a camera parented to an empty, dollied along the empty's local Z.
After aiming the camera (e.g. walk navigation), run Apello so the empty takes
the camera's rotation and the camera's local Z points along its view again.

## Use

Select the child, then **Object > Apply > Child Transforms to Parent**
(also in the right-click menu). The redo panel has options for Location,
Rotation (default), Scale and keeping the parent's other children in place.

The child's parent inverse is reset to identity so its local axes are exactly
the parent's. With auto-keying on, both objects get keyframed.

## Build / test

```
blender --command extension build --source-dir apello --output-dir dist
blender -b --factory-startup --python-exit-code 1 --python tests/test_apello.py
```

Install `dist/apello-<version>.zip` via Edit > Preferences > Get Extensions >
Install from Disk.
