extends CanvasLayer
## HUD cinematográfico, construido por completo en _ready(). Texto suelto con sombra
## (HudStyle) e iconos vectoriales (VectorIcons): sin cajas de fondo.
##
## Arriba a la derecha:
##   $1,250  ★★            ← dinero (player_money_changed) y estrellas (wanted_level_changed)
##   ▰ PISTOLA 9MM  10 / 87 ← arma y munición (weapon_changed / ammo_updated). Un toque
##                           aquí abre WeaponWheel (res://ui/weapon_wheel.gd).
##   Las estrellas solo aparecen con búsqueda o con una a medio llenar. La barra fina de
##   debajo es el avance hacia la siguiente o, en rojo, el de un arresto. Parpadean
##   mientras evades.
## Abajo a la izquierda: minimapa (res://ui/minimap.gd)
##   y, sobre él, la barra de salud segmentada (player_health_changed).
## Arriba al centro: misión (título, objetivo y temporizador; señales mission_*). Al
##   terminar muestra unos segundos el resultado.
## Abajo al centro: subtítulos (EventBus.subtitle_requested) y, encima, el aviso de
##   interactuar (res://ui/interaction_prompt.gd).
## Pausa con Esc o Start: res://ui/pause_menu.gd.
## Centro: retícula (con arma de fuego y a pie) y aviso "¡ARRESTADO!" / "¡HERIDO!"
##   con la fianza (player_busted).
##
## Valores iniciales: salud, dinero y estrellas se leen de GameManager; el arma
## llega por la señal weapon_changed que WeaponSystem emite (diferida) al iniciar.
## Todo usa MOUSE_FILTER_IGNORE salvo WeaponSlot (STOP), que solo ocupa su renglón.
##
## Árbol creado en tiempo de ejecución (no crear a mano):
##   HUD (CanvasLayer)
##   └── Root (Control, pantalla completa)
##       ├── SafeArea (Control, sin la muesca ni el indicador de inicio)
##       │   ├── StatusPanel (VBoxContainer, arriba a la derecha)
##       │   │   ├── TopRow (HBoxContainer) → MoneyLabel (Label), WantedStars (WantedStars)
##       │   │   └── WeaponSlot (HBoxContainer, STOP) → WeaponIcon (WeaponIcon), WeaponLabel, AmmoLabel (Label)
##       │   ├── MissionPanel (VBoxContainer, arriba al centro)
##       │   │   ├── MissionTitle (Label)
##       │   │   └── MissionRow (HBoxContainer) → MissionObjective, MissionTimer (Label)
##       │   ├── SubtitlePanel (MarginContainer, abajo al centro) → SubtitleLabel (Label)
##       │   ├── HealthBar (HealthBar, sobre el minimapa)
##       │   ├── Minimap (Minimap, abajo a la izquierda)
##       │   └── InteractionPrompt (InteractionPrompt, abajo al centro)
##       ├── BustedBanner (VBoxContainer, centro) → BustedTitle, BustedDetail (Label)
##       ├── Crosshair (Crosshair, centro)
##       ├── WeaponWheel (WeaponWheel, pantalla completa, oculta)
##       └── PauseMenu (PauseMenu, pantalla completa, oculto)
##   └── SoundDirector (SoundDirector: motores, golpes y ambiente)

const CANVAS_LAYER_INDEX: int = 20
const SCREEN_MARGIN: Vector2 = Vector2(24.0, 14.0)
const MONEY_FONT_SIZE: int = 32
const WEAPON_FONT_SIZE: int = 19
const WEAPON_ICON_SIZE: Vector2 = Vector2(30.0, 24.0)
## Alto táctil del renglón del arma (44 pt en un iPhone).
const WEAPON_SLOT_HEIGHT: float = 44.0
const WANTED_BLINK_INTERVAL: float = 0.3
const WANTED_BLINK_ALPHA: float = 0.25
const MISSION_PANEL_TOP_OFFSET: float = 14.0
const MISSION_RESULT_TIME: float = 3.5
const LOW_TIME_SECONDS: int = 10
const BUSTED_BANNER_TIME: float = 3.0
## Margen del minimapa con la esquina inferior izquierda. Con los controles táctiles sube
## para dejar libre el sitio del pulgar.
const MINIMAP_OFFSET: Vector2 = Vector2(24.0, 26.0)
const MINIMAP_TOUCH_BOTTOM: float = 226.0
const PROMPT_BOTTOM_MARGIN: float = 118.0
const HEALTH_BAR_HEIGHT: float = 5.0
const HEALTH_BAR_GAP: float = 10.0
const SUBTITLE_WIDTH: float = 460.0
const SUBTITLE_BOTTOM_MARGIN: float = 30.0

var _safe_area: Control
var _money_label: Label
var _minimap: Minimap
var _health_bar: HealthBar
var _weapon_slot: HBoxContainer
var _weapon_icon: WeaponIcon
var _weapon_label: Label
var _ammo_label: Label
var _crosshair: Crosshair
var _weapon_wheel: WeaponWheel
var _weapon_index: int = WeaponSystem.WeaponId.UNARMED
var _is_driving: bool = false
var _wanted_panel: WantedStars
var _wanted_stars: int = 0
var _is_evading: bool = false
var _blink_timer: float = 0.0
var _subtitle_panel: MarginContainer
var _subtitle_label: Label
var _subtitle_timer: float = 0.0
var _mission_panel: VBoxContainer
var _mission_title: Label
var _mission_objective: Label
var _mission_timer: Label
var _mission_result_timer: float = 0.0
var _busted_banner: VBoxContainer
var _busted_title: Label
var _busted_detail: Label
var _busted_timer: float = 0.0


func _ready() -> void:
	layer = CANVAS_LAYER_INDEX
	_build_ui()
	_on_viewport_resized()
	get_viewport().size_changed.connect(_on_viewport_resized)

	_set_money(GameManager.money)
	_set_health(GameManager.health, GameManager.max_health)
	_set_weapon(WeaponSystem.WeaponId.UNARMED, WeaponSystem.get_display_name(WeaponSystem.WeaponId.UNARMED), 0, 0)

	EventBus.player_money_changed.connect(_set_money)
	EventBus.player_health_changed.connect(_set_health)
	EventBus.weapon_changed.connect(_set_weapon)
	EventBus.ammo_updated.connect(_on_ammo_updated)
	EventBus.player_entered_vehicle.connect(_on_player_entered_vehicle)
	EventBus.player_exited_vehicle.connect(_on_player_exited_vehicle)
	EventBus.wanted_level_changed.connect(_set_wanted)
	EventBus.mission_started.connect(_on_mission_started)
	EventBus.mission_objective_changed.connect(_on_mission_objective_changed)
	EventBus.mission_timer_updated.connect(_on_mission_timer_updated)
	EventBus.mission_completed.connect(_on_mission_completed)
	EventBus.mission_failed.connect(_on_mission_failed)
	EventBus.player_busted.connect(_on_player_busted)
	EventBus.subtitle_requested.connect(_on_subtitle_requested)
	EventBus.touch_controls_toggled.connect(_place_minimap)
	_set_wanted(GameManager.wanted_stars, GameManager.get_star_progress(), GameManager.is_evading())


## Solo hay trabajo por frame con estrellas (parpadeo y barra de arresto) o con
## avisos temporales en pantalla; si no, se desactiva.
func _process(delta: float) -> void:
	if _wanted_stars > 0:
		_wanted_panel.advance(delta, GameManager.get_arrest_progress())
		if _is_evading:
			_blink_timer -= delta
			if _blink_timer <= 0.0:
				_blink_timer = WANTED_BLINK_INTERVAL
				_wanted_panel.modulate.a = WANTED_BLINK_ALPHA if _wanted_panel.modulate.a > 0.5 else 1.0
	if _mission_result_timer > 0.0:
		_mission_result_timer -= delta
		if _mission_result_timer <= 0.0:
			_mission_panel.visible = false
	if _busted_timer > 0.0:
		_busted_timer -= delta
		if _busted_timer <= 0.0:
			_busted_banner.visible = false
	if _subtitle_timer > 0.0:
		_subtitle_timer -= delta
		if _subtitle_timer <= 0.0:
			_subtitle_panel.visible = false
	_update_processing()


func _update_processing() -> void:
	set_process(_wanted_stars > 0 or _subtitle_timer > 0.0 or _mission_result_timer > 0.0 or _busted_timer > 0.0)


func _build_ui() -> void:
	var root: Control = _create_layer("Root")
	add_child(root)
	root.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_safe_area = _create_layer("SafeArea")
	root.add_child(_safe_area)

	_build_status_panel()
	_build_mission_panel()
	_build_subtitle_panel()
	_build_minimap()
	_build_busted_banner(root)

	_crosshair = Crosshair.new()
	_crosshair.name = "Crosshair"
	_crosshair.mouse_filter = Control.MOUSE_FILTER_IGNORE
	root.add_child(_crosshair)
	_crosshair.set_anchors_and_offsets_preset(Control.PRESET_CENTER)

	_weapon_wheel = WeaponWheel.new()
	_weapon_wheel.name = "WeaponWheel"
	root.add_child(_weapon_wheel)

	var pause_menu: PauseMenu = PauseMenu.new()
	pause_menu.name = "PauseMenu"
	root.add_child(pause_menu)

	var sound: SoundDirector = SoundDirector.new()
	sound.name = "SoundDirector"
	add_child(sound)


func _create_layer(node_name: String) -> Control:
	var layer_control: Control = Control.new()
	layer_control.name = node_name
	layer_control.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return layer_control


func _on_viewport_resized() -> void:
	HudStyle.apply_safe_area(_safe_area)


func _build_status_panel() -> void:
	var status_panel: VBoxContainer = VBoxContainer.new()
	status_panel.name = "StatusPanel"
	status_panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	status_panel.add_theme_constant_override(&"separation", -6)
	_safe_area.add_child(status_panel)
	status_panel.anchor_left = 1.0
	status_panel.anchor_right = 1.0
	status_panel.offset_left = -SCREEN_MARGIN.x
	status_panel.offset_right = -SCREEN_MARGIN.x
	status_panel.offset_top = SCREEN_MARGIN.y
	status_panel.grow_horizontal = Control.GROW_DIRECTION_BEGIN

	var top_row: HBoxContainer = HBoxContainer.new()
	top_row.name = "TopRow"
	top_row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	top_row.alignment = BoxContainer.ALIGNMENT_END
	top_row.add_theme_constant_override(&"separation", 16)
	status_panel.add_child(top_row)
	_money_label = HudStyle.create_label("MoneyLabel", MONEY_FONT_SIZE, HudStyle.MONEY_COLOR)
	top_row.add_child(_money_label)
	_wanted_panel = WantedStars.new()
	_wanted_panel.name = "WantedStars"
	_wanted_panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_wanted_panel.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	top_row.add_child(_wanted_panel)

	_weapon_slot = HBoxContainer.new()
	_weapon_slot.name = "WeaponSlot"
	_weapon_slot.mouse_filter = Control.MOUSE_FILTER_STOP
	_weapon_slot.custom_minimum_size = Vector2(0.0, WEAPON_SLOT_HEIGHT)
	_weapon_slot.size_flags_horizontal = Control.SIZE_SHRINK_END
	_weapon_slot.add_theme_constant_override(&"separation", 9)
	_weapon_slot.gui_input.connect(_on_weapon_slot_gui_input)
	status_panel.add_child(_weapon_slot)
	_weapon_icon = WeaponIcon.new()
	_weapon_icon.name = "WeaponIcon"
	_weapon_icon.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_weapon_icon.custom_minimum_size = WEAPON_ICON_SIZE
	_weapon_icon.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	_weapon_slot.add_child(_weapon_icon)
	_weapon_label = HudStyle.create_label("WeaponLabel", WEAPON_FONT_SIZE, HudStyle.TEXT_COLOR)
	_ammo_label = HudStyle.create_label("AmmoLabel", WEAPON_FONT_SIZE, HudStyle.MUTED_COLOR)
	for label: Label in [_weapon_label, _ammo_label]:
		label.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		_weapon_slot.add_child(label)


func _build_minimap() -> void:
	_minimap = Minimap.new()
	_minimap.name = "Minimap"
	_safe_area.add_child(_minimap)
	_health_bar = HealthBar.new()
	_health_bar.name = "HealthBar"
	_health_bar.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_safe_area.add_child(_health_bar)
	_place_minimap(false)

	var prompt: InteractionPrompt = InteractionPrompt.new()
	prompt.name = "InteractionPrompt"
	_safe_area.add_child(prompt)
	prompt.anchor_left = 0.5
	prompt.anchor_right = 0.5
	prompt.anchor_top = 1.0
	prompt.anchor_bottom = 1.0
	prompt.offset_top = -PROMPT_BOTTOM_MARGIN
	prompt.offset_bottom = -PROMPT_BOTTOM_MARGIN


func _place_minimap(is_touch_visible: bool) -> void:
	var diameter: float = Minimap.RADIUS * 2.0
	var bottom: float = MINIMAP_TOUCH_BOTTOM if is_touch_visible else MINIMAP_OFFSET.y
	_place_bottom_left(_minimap, bottom, Vector2(diameter, diameter))
	_place_bottom_left(_health_bar, bottom + diameter + HEALTH_BAR_GAP, Vector2(diameter, HEALTH_BAR_HEIGHT))


func _place_bottom_left(control: Control, bottom: float, control_size: Vector2) -> void:
	control.anchor_top = 1.0
	control.anchor_bottom = 1.0
	control.offset_left = MINIMAP_OFFSET.x
	control.offset_right = MINIMAP_OFFSET.x + control_size.x
	control.offset_top = -bottom - control_size.y
	control.offset_bottom = -bottom


func _build_mission_panel() -> void:
	_mission_panel = VBoxContainer.new()
	_mission_panel.name = "MissionPanel"
	_mission_panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_mission_panel.add_theme_constant_override(&"separation", -2)
	_mission_panel.visible = false
	_safe_area.add_child(_mission_panel)
	_mission_panel.anchor_left = 0.5
	_mission_panel.anchor_right = 0.5
	_mission_panel.offset_top = MISSION_PANEL_TOP_OFFSET
	_mission_panel.grow_horizontal = Control.GROW_DIRECTION_BOTH

	_mission_title = HudStyle.create_label("MissionTitle", 15, HudStyle.ACCENT_COLOR)
	_mission_title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_mission_panel.add_child(_mission_title)
	var row: HBoxContainer = HBoxContainer.new()
	row.name = "MissionRow"
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	row.add_theme_constant_override(&"separation", 12)
	_mission_panel.add_child(row)
	_mission_objective = HudStyle.create_label("MissionObjective", 20, HudStyle.TEXT_COLOR)
	_mission_timer = HudStyle.create_label("MissionTimer", 20, HudStyle.TEXT_COLOR)
	row.add_child(_mission_objective)
	row.add_child(_mission_timer)


func _build_busted_banner(root: Control) -> void:
	_busted_banner = VBoxContainer.new()
	_busted_banner.name = "BustedBanner"
	_busted_banner.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_busted_banner.visible = false
	root.add_child(_busted_banner)
	_busted_banner.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
	_busted_banner.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_busted_banner.grow_vertical = Control.GROW_DIRECTION_BOTH
	_busted_title = HudStyle.create_label("BustedTitle", 68, HudStyle.DANGER_COLOR)
	_busted_detail = HudStyle.create_label("BustedDetail", 22, HudStyle.TEXT_COLOR)
	for label: Label in [_busted_title, _busted_detail]:
		label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		_busted_banner.add_child(label)


func _build_subtitle_panel() -> void:
	_subtitle_panel = MarginContainer.new()
	_subtitle_panel.name = "SubtitlePanel"
	_subtitle_panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_subtitle_panel.visible = false
	_safe_area.add_child(_subtitle_panel)
	# Entre el joystick y los botones; crece hacia arriba si ocupa dos líneas.
	_subtitle_panel.anchor_left = 0.5
	_subtitle_panel.anchor_right = 0.5
	_subtitle_panel.anchor_top = 1.0
	_subtitle_panel.anchor_bottom = 1.0
	_subtitle_panel.offset_top = -SUBTITLE_BOTTOM_MARGIN
	_subtitle_panel.offset_bottom = -SUBTITLE_BOTTOM_MARGIN
	_subtitle_panel.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_subtitle_panel.grow_vertical = Control.GROW_DIRECTION_BEGIN

	_subtitle_label = HudStyle.create_label("SubtitleLabel", 20, HudStyle.TEXT_COLOR)
	_subtitle_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_subtitle_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_subtitle_label.custom_minimum_size = Vector2(SUBTITLE_WIDTH, 0.0)
	_subtitle_panel.add_child(_subtitle_label)


func _set_money(amount: int) -> void:
	_money_label.text = "$" + _group_thousands(amount)


## 12500 → "12,500".
func _group_thousands(amount: int) -> String:
	var digits: String = str(amount)
	var grouped: String = ""
	while digits.length() > 3:
		grouped = "," + digits.right(3) + grouped
		digits = digits.left(-3)
	return digits + grouped


func _set_health(current: float, max_hp: float) -> void:
	_health_bar.set_ratio(clampf(current / max_hp, 0.0, 1.0) if max_hp > 0.0 else 0.0)


func _set_weapon(weapon_slot: int, weapon_name: String, clip_ammo: int, reserve_ammo: int) -> void:
	_weapon_index = weapon_slot
	_weapon_icon.set_icon(VectorIcons.get_weapon_icon(weapon_slot))
	_weapon_label.text = weapon_name.to_upper()
	_ammo_label.visible = weapon_slot != WeaponSystem.WeaponId.UNARMED
	_on_ammo_updated(clip_ammo, reserve_ammo)
	_update_crosshair()


func _on_ammo_updated(clip_ammo: int, reserve_ammo: int) -> void:
	_ammo_label.text = "%d / %d" % [clip_ammo, reserve_ammo]


func _update_crosshair() -> void:
	_crosshair.visible = _weapon_index != WeaponSystem.WeaponId.UNARMED and not _is_driving


func _on_weapon_slot_gui_input(event: InputEvent) -> void:
	_weapon_wheel.handle_trigger_input(event, _weapon_slot)


func _set_wanted(stars: int, star_progress: float, is_evading: bool) -> void:
	# El avance llega a menudo: no debe reiniciar el parpadeo de la evasión.
	if stars != _wanted_stars or is_evading != _is_evading:
		_wanted_panel.modulate.a = 1.0
		_blink_timer = WANTED_BLINK_INTERVAL
	_wanted_stars = stars
	_is_evading = is_evading
	_wanted_panel.set_wanted(stars, star_progress, is_evading)
	_wanted_panel.visible = stars > 0 or star_progress > 0.0
	_update_processing()


func _on_mission_started(title: String, objective_text: String) -> void:
	_mission_result_timer = 0.0
	_mission_title.text = title.to_upper()
	_mission_title.add_theme_color_override("font_color", HudStyle.ACCENT_COLOR)
	_mission_title.visible = true
	_mission_objective.text = objective_text
	_mission_timer.text = ""
	_mission_panel.visible = true
	_update_processing()


func _on_mission_objective_changed(objective_text: String) -> void:
	_mission_objective.text = objective_text


func _on_mission_timer_updated(seconds_left: int) -> void:
	if seconds_left < 0:
		_mission_timer.text = ""
		return
	_mission_timer.text = "%d:%02d" % [floori(seconds_left / 60.0), seconds_left % 60]
	_mission_timer.add_theme_color_override(
		"font_color", HudStyle.DANGER_COLOR if seconds_left <= LOW_TIME_SECONDS else HudStyle.TEXT_COLOR
	)


func _on_mission_completed(reward: int) -> void:
	_show_mission_result("ENCARGO COMPLETADO", "+$%d" % reward, HudStyle.GOOD_COLOR)


func _on_mission_failed(reason: String) -> void:
	_show_mission_result("MISIÓN FALLIDA", reason, HudStyle.DANGER_COLOR)


func _show_mission_result(title: String, detail: String, color: Color) -> void:
	_mission_title.text = title
	_mission_title.add_theme_color_override("font_color", color)
	_mission_objective.text = detail
	_mission_timer.text = ""
	_mission_panel.visible = true
	_mission_result_timer = MISSION_RESULT_TIME
	_update_processing()


func _on_subtitle_requested(text: String, duration: float) -> void:
	_subtitle_label.text = text
	_subtitle_panel.visible = true
	_subtitle_panel.reset_size()
	_subtitle_timer = duration
	_update_processing()


func _on_player_busted(reason: String, fine: int) -> void:
	_busted_title.text = reason
	_busted_detail.text = "-$%d de fianza" % fine if fine > 0 else "Sin dinero para la fianza"
	_busted_banner.visible = true
	_busted_timer = BUSTED_BANNER_TIME
	_update_processing()


func _on_player_entered_vehicle(_vehicle: Node3D) -> void:
	_is_driving = true
	_update_crosshair()


func _on_player_exited_vehicle(_vehicle: Node3D) -> void:
	_is_driving = false
	_update_crosshair()


# ---------------------------------------------------------------------------
# Retícula: punto central y cuatro marcas cortas con contorno oscuro.
# ---------------------------------------------------------------------------
class Crosshair extends Control:
	const GAP: float = 5.0
	const TICK_LENGTH: float = 6.0
	const LINE_WIDTH: float = 1.5
	const DOT_RADIUS: float = 1.5
	const LINE_COLOR: Color = Color(1.0, 1.0, 1.0, 0.85)
	const SHADOW_COLOR: Color = Color(0.0, 0.0, 0.0, 0.55)

	func _draw() -> void:
		var batch: ShapeBatch = ShapeBatch.new()
		_add_shape(batch, SHADOW_COLOR, LINE_WIDTH + 1.5, DOT_RADIUS + 0.75)
		_add_shape(batch, LINE_COLOR, LINE_WIDTH, DOT_RADIUS)
		batch.flush(self)

	func _add_shape(batch: ShapeBatch, color: Color, width: float, dot_radius: float) -> void:
		batch.add_disc(Vector2.ZERO, dot_radius, color)
		for direction: Vector2 in [Vector2.UP, Vector2.DOWN, Vector2.LEFT, Vector2.RIGHT]:
			batch.add_line(direction * GAP, direction * (GAP + TICK_LENGTH), width, color)


# ---------------------------------------------------------------------------
# Nivel de búsqueda: estrellas de cinco puntas dibujadas como polígonos y, debajo, una
# barra fina con el avance hacia la siguiente estrella (o, en rojo, el de un arresto).
# ---------------------------------------------------------------------------
class WantedStars extends Control:
	const POINTS: int = 5
	const INNER_RATIO: float = 0.42
	const STAR_RADIUS: float = 12.0
	const STAR_SPACING: float = 28.0
	const BAR_GAP: float = 4.0
	const BAR_HEIGHT: float = 2.0
	const FLASH_INTERVAL: float = 0.45
	const CALM_COLOR: Color = Color(0.97, 0.97, 0.95, 1.0)
	## Tinte de sirena mientras te persiguen.
	const RED_TINT: Color = Color(1.0, 0.62, 0.6, 1.0)
	const BLUE_TINT: Color = Color(0.64, 0.78, 1.0, 1.0)
	const EMPTY_COLOR: Color = Color(0.97, 0.97, 0.95, 0.4)
	const BAR_BACK_COLOR: Color = Color(0.0, 0.0, 0.0, 0.45)
	const ARREST_COLOR: Color = Color(0.85, 0.31, 0.28, 1.0)

	var stars: int = 0
	var star_progress: float = 0.0
	var arrest_progress: float = 0.0

	var _is_chased: bool = false
	var _flash_timer: float = 0.0
	var _is_flash_swapped: bool = false

	func _init() -> void:
		custom_minimum_size = Vector2(STAR_SPACING * _get_slot_count(), STAR_RADIUS * 2.0 + BAR_GAP + BAR_HEIGHT)

	func set_wanted(new_stars: int, new_progress: float, is_evading: bool) -> void:
		stars = new_stars
		star_progress = new_progress
		_is_chased = stars > 0 and not is_evading
		if stars == 0:
			arrest_progress = 0.0
		custom_minimum_size.x = STAR_SPACING * _get_slot_count()
		queue_redraw()

	## Una vez por frame con estrellas; solo redibuja si cambia algo.
	func advance(delta: float, new_arrest_progress: float) -> void:
		if not is_equal_approx(new_arrest_progress, arrest_progress):
			arrest_progress = new_arrest_progress
			queue_redraw()
		_flash_timer -= delta
		if _flash_timer <= 0.0:
			_flash_timer = FLASH_INTERVAL
			_is_flash_swapped = not _is_flash_swapped
			if _is_chased:
				queue_redraw()

	func _get_slot_count() -> int:
		return maxi(GameManager.MAX_TIER, stars)

	func _draw() -> void:
		var batch: ShapeBatch = ShapeBatch.new()
		for index: int in _get_slot_count():
			var star: PackedVector2Array = _build_star(Vector2(STAR_SPACING * (index + 0.5), STAR_RADIUS))
			if index < stars:
				var color: Color = CALM_COLOR
				if _is_chased:
					color = RED_TINT if (index % 2 == 0) != _is_flash_swapped else BLUE_TINT
				batch.add_polygon(_shifted(star, Vector2(HudStyle.SHADOW_OFFSET)), HudStyle.SHADOW_COLOR)
				batch.add_polygon(star, color)
			else:
				batch.add_outline(_shifted(star, Vector2.ONE), 1.5, BAR_BACK_COLOR)
				batch.add_outline(star, 1.25, EMPTY_COLOR)
		var is_arresting: bool = arrest_progress > 0.0
		var progress: float = arrest_progress if is_arresting else star_progress
		if progress > 0.0:
			var inset: float = STAR_SPACING * 0.5 - STAR_RADIUS
			var bar: Rect2 = Rect2(
				inset, STAR_RADIUS * 2.0 + BAR_GAP, STAR_SPACING * _get_slot_count() - inset * 2.0, BAR_HEIGHT
			)
			batch.add_rect(bar, BAR_BACK_COLOR)
			bar.size.x *= clampf(progress, 0.0, 1.0)
			batch.add_rect(bar, ARREST_COLOR if is_arresting else CALM_COLOR)
		batch.flush(self)

	func _build_star(center: Vector2) -> PackedVector2Array:
		var polygon: PackedVector2Array = PackedVector2Array()
		for index: int in POINTS * 2:
			var radius: float = STAR_RADIUS if index % 2 == 0 else STAR_RADIUS * INNER_RATIO
			polygon.append(center + Vector2.from_angle(-PI * 0.5 + PI * index / POINTS) * radius)
		return polygon

	func _shifted(polygon: PackedVector2Array, offset: Vector2) -> PackedVector2Array:
		return Transform2D(0.0, offset) * polygon


# ---------------------------------------------------------------------------
# Salud: línea fina partida en segmentos rectos. Verde, ámbar y rojo según lo que queda.
# ---------------------------------------------------------------------------
class HealthBar extends Control:
	const SEGMENTS: int = 10
	const SEGMENT_GAP: float = 2.0
	const WARNING_RATIO: float = 0.6
	const DANGER_RATIO: float = 0.3
	const BACK_COLOR: Color = Color(0.0, 0.0, 0.0, 0.45)

	var ratio: float = 1.0

	func set_ratio(new_ratio: float) -> void:
		if not is_equal_approx(new_ratio, ratio):
			ratio = new_ratio
			queue_redraw()

	func _draw() -> void:
		var color: Color = HudStyle.GOOD_COLOR
		if ratio <= DANGER_RATIO:
			color = HudStyle.DANGER_COLOR
		elif ratio <= WARNING_RATIO:
			color = HudStyle.WARNING_COLOR
		var batch: ShapeBatch = ShapeBatch.new()
		var segment_width: float = (size.x - SEGMENT_GAP * (SEGMENTS - 1)) / SEGMENTS
		for index: int in SEGMENTS:
			var segment: Rect2 = Rect2(index * (segment_width + SEGMENT_GAP), 0.0, segment_width, size.y)
			batch.add_rect(segment, BACK_COLOR)
			segment.size.x *= clampf(ratio * SEGMENTS - index, 0.0, 1.0)
			if segment.size.x > 0.0:
				batch.add_rect(segment, color)
		batch.flush(self)


# ---------------------------------------------------------------------------
# Silueta del arma equipada, junto a su nombre.
# ---------------------------------------------------------------------------
class WeaponIcon extends Control:
	var _icon: VectorIcons.Icon = VectorIcons.Icon.FIST

	func set_icon(icon: VectorIcons.Icon) -> void:
		_icon = icon
		queue_redraw()

	func _draw() -> void:
		var extent: float = size.x * 0.5
		if _icon == VectorIcons.Icon.FIST:
			extent = size.y * 0.5
		var batch: ShapeBatch = ShapeBatch.new()
		VectorIcons.add(batch, _icon, size * 0.5 + Vector2(HudStyle.SHADOW_OFFSET), extent, HudStyle.SHADOW_COLOR)
		VectorIcons.add(batch, _icon, size * 0.5, extent, HudStyle.TEXT_COLOR)
		batch.flush(self)
