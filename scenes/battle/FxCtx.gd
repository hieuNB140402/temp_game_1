class_name FxCtx
extends RefCounted
## What the hero's effect and sound layers ask about ("minStacks", "needs"; FxLayers, AudioManager): written by WardenHud and BastionHud, empty for the other heroes.
## A file of its own because AudioManager reads it: whatever an autoload names is read before the splash screen shows.

static var now: Dictionary = {}
