class_name FightState
extends RefCounted
## The three states of a fight the autoloads listen for, as BattleFSM.State numbers them (test_boot compares them). Naming BattleFSM in an autoload would have
## the code of the whole battle read before the splash screen shows.

const BATTLE_INIT: int = 0
const BATTLE_VICTORY: int = 9
const BATTLE_DEFEAT: int = 10
