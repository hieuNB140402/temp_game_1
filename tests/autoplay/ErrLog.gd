extends Logger
## Collects every engine / script error and warning the game raises while the autoplay bot runs (thread-safe),
## grouped by message and place, with the first script backtrace of each.

var _mutex := Mutex.new()
var entries: Dictionary = {}   # key -> {"count", "type", "first_t", "bt"}
var now_s: float = 0.0          # set by the bot each frame (game time) for the report
var context: Callable = Callable()   # returns the bot's recent actions


func _log_error(function: String, file: String, line: int, code: String, rationale: String, _editor_notify: bool, error_type: int, script_backtraces: Array[ScriptBacktrace]) -> void:
	var msg: String = rationale if not rationale.is_empty() else code
	if msg.contains("resources still in use at exit") or msg.contains("ObjectDB instances leaked"):
		return
	var kind: String = ["ERROR", "WARNING", "SCRIPT", "SHADER"][clampi(error_type, 0, 3)]
	var key: String = "%s | %s | %s:%d %s()" % [kind, msg, file.get_file(), line, function]
	var bt: String = ""
	for b: ScriptBacktrace in script_backtraces:
		bt += b.format(2, 4)
	_mutex.lock()
	if entries.has(key):
		entries[key]["count"] = int(entries[key]["count"]) + 1
	else:
		entries[key] = {"count": 1, "type": kind, "first_t": now_s, "bt": bt, "ctx": str(context.call()) if context.is_valid() else ""}
	_mutex.unlock()


func _log_message(_message: String, _error: bool) -> void:
	pass


func snapshot() -> Dictionary:
	_mutex.lock()
	var d: Dictionary = entries.duplicate(true)
	_mutex.unlock()
	return d
