from pathlib import Path

ui_path = Path("mgba-android/src/platform/android/android-ui.c")
source = ui_path.read_text()

# Inicia baserom.gba diretamente antes de criar a janela do seletor.
scan_anchor = "\t_scanRoms(&list, appDir, sizeof(appDir));\n"
auto_start = (
    "\t_scanRoms(&list, appDir, sizeof(appDir));\n"
    "\tsize_t preferred;\n"
    "\tfor (preferred = 0; preferred < list.count; ++preferred) {\n"
    "\t\tif (strcasecmp(list.entries[preferred].name, \"baserom.gba\") == 0) {\n"
    "\t\t\tchar* selectedRom = strdup(list.entries[preferred].path);\n"
    "\t\t\t_freeRoms(&list);\n"
    "\t\t\treturn selectedRom;\n"
    "\t\t}\n"
    "\t}\n"
)
if source.count(scan_anchor) != 1:
    raise SystemExit("Nao encontrei a varredura das ROMs em mAndroidPickRom.")
source = source.replace(scan_anchor, auto_start, 1)

old = "\tint selected = 0;\n\tint scroll = 0;"
new = (
    "\tint selected = 0;\n"
    "\tsize_t preferred;\n"
    "\tfor (preferred = 0; preferred < list.count; ++preferred) {\n"
    "\t\tif (strcasecmp(list.entries[preferred].name, \"baserom.gba\") == 0) {\n"
    "\t\t\tselected = (int) preferred;\n"
    "\t\t\tbreak;\n"
    "\t\t}\n"
    "\t}\n"
    "\tint scroll = 0;"
)
if source.count(old) != 1:
    raise SystemExit("Seletor mudou: nao encontrei o indice selecionado.")
source = source.replace(old, new, 1)

old = "\t\t\t\tcase SDLK_RETURN:\n"
if source.count(old) != 1:
    raise SystemExit("Nao encontrei a confirmacao do seletor.")
source = source.replace(old, "\t\t\t\tcase SDLK_x: // GBA A: confirmar ROM e pular no Kirby.\n" + old, 1)

for old, new in [
    ('"mGBA Android"', '"Kirby Android"'),
    ('SDL_CreateWindow("mGBA"', 'SDL_CreateWindow("Kirby: Nightmare in Dream Land"'),
    ('"Android/data/com.gitsnup.mgbaandroid/files"', '"Android/data/com.suker.kirbyandroid/files"')
]:
    if source.count(old) != 1:
        raise SystemExit("Texto mGBA esperado nao encontrado: " + old)
    source = source.replace(old, new, 1)

anchor = "static void _pushKey(SDL_Keycode key, bool down) {"
helper = (
    "static bool _externalControllerConnected(void) {\n"
    "\treturn SDL_NumJoysticks() > 0;\n"
    "}\n\n"
)
if source.count(anchor) != 1:
    raise SystemExit("Nao encontrei o ponto de deteccao do controle.")
source = source.replace(anchor, helper + anchor, 1)

old_reset = (
    "void mAndroidOverlayReset(void) {\n"
    "\tint i;\n"
    "\tfor (i = 0; i < MAX_TOUCHES; ++i) {\n"
    "\t\toverlay.touches[i].id = 0;\n"
    "\t}\n"
    "}"
)
new_reset = (
    "void mAndroidOverlayReset(void) {\n"
    "\tint i;\n"
    "\tfor (i = 0; i < MAX_TOUCHES; ++i) {\n"
    "\t\tif (overlay.touches[i].id) {\n"
    "\t\t\t_pushKey(overlay.touches[i].key, false);\n"
    "\t\t}\n"
    "\t\toverlay.touches[i].id = 0;\n"
    "\t}\n"
    "}"
)
if source.count(old_reset) != 1:
    raise SystemExit("Reset do overlay mudou; sem sobrescrever.")
source = source.replace(old_reset, new_reset, 1)

anchor = "void mAndroidOverlayHandleEvent(const SDL_Event* event) {"
if source.count(anchor) != 1:
    raise SystemExit("Nao encontrei o manipulador de toque.")
source = source.replace(
    anchor,
    anchor + "\n\tif (_externalControllerConnected()) {\n"
    "\t\tmAndroidOverlayReset();\n\t\treturn;\n\t}\n",
    1
)

toggle_start = "static const SDL_Rect* _toggleRect(void) {"
toggle_end = "void mAndroidOverlaySetWindow(SDL_Window* window) {"
if source.count(toggle_start) != 1 or source.count(toggle_end) != 1:
    raise SystemExit("Toggle antigo do overlay nao encontrado.")
a = source.index(toggle_start)
b = source.index(toggle_end, a)
source = source[:a] + source[b:]

old_toggle = (
    "\t\tconst SDL_Rect* toggle = _toggleRect();\n"
    "\t\tif (x >= toggle->x && x < toggle->x + toggle->w && y >= toggle->y && y < toggle->y + toggle->h) {\n"
    "\t\t\toverlay.hidden = !overlay.hidden;\n"
    "\t\t\treturn;\n"
    "\t\t}\n"
)
if source.count(old_toggle) != 1:
    raise SystemExit("Area de toque do toggle antigo nao encontrada.")
source = source.replace(old_toggle, "", 1)

draw_start = "void mAndroidOverlayDraw(SDL_Renderer* renderer, const SDL_Rect* view) {"
if source.count(draw_start) != 1:
    raise SystemExit("Funcao de desenho do overlay nao encontrada.")

draw = r"""
static void _drawCircleOutline(SDL_Renderer* renderer, int cx, int cy, int radius) {
	int x = radius, y = 0, err = 0;
	while (x >= y) {
		SDL_RenderDrawPoint(renderer, cx + x, cy + y);
		SDL_RenderDrawPoint(renderer, cx + y, cy + x);
		SDL_RenderDrawPoint(renderer, cx - y, cy + x);
		SDL_RenderDrawPoint(renderer, cx - x, cy + y);
		SDL_RenderDrawPoint(renderer, cx - x, cy - y);
		SDL_RenderDrawPoint(renderer, cx - y, cy - x);
		SDL_RenderDrawPoint(renderer, cx + y, cy - x);
		SDL_RenderDrawPoint(renderer, cx + x, cy - y);
		if (err <= 0) { ++y; err += 2 * y + 1; }
		if (err > 0) { --x; err -= 2 * x + 1; }
	}
}

static void _drawOutlinedRect(SDL_Renderer* renderer, const SDL_Rect* rect) {
	SDL_Rect r = *rect;
	int i;
	for (i = 0; i < 3; ++i) {
		SDL_RenderDrawRect(renderer, &r);
		++r.x; ++r.y; r.w -= 2; r.h -= 2;
		if (r.w <= 0 || r.h <= 0) break;
	}
}

static void _drawDpad(SDL_Renderer* renderer, const struct OverlayButton* buttons) {
	int cell = buttons[0].rect.w;
	int cx = buttons[0].rect.x + cell / 2;
	int cy = buttons[0].rect.y + cell * 3 / 2;
	SDL_Rect vertical = {cx - cell / 2, cy - cell * 3 / 2, cell, cell * 3};
	SDL_Rect horizontal = {cx - cell * 3 / 2, cy - cell / 2, cell * 3, cell};
	SDL_Point outline[] = {
		{cx - cell / 2, cy - cell * 3 / 2},
		{cx + cell / 2, cy - cell * 3 / 2},
		{cx + cell / 2, cy - cell / 2},
		{cx + cell * 3 / 2, cy - cell / 2},
		{cx + cell * 3 / 2, cy + cell / 2},
		{cx + cell / 2, cy + cell / 2},
		{cx + cell / 2, cy + cell * 3 / 2},
		{cx - cell / 2, cy + cell * 3 / 2},
		{cx - cell / 2, cy + cell / 2},
		{cx - cell * 3 / 2, cy + cell / 2},
		{cx - cell * 3 / 2, cy - cell / 2},
		{cx - cell / 2, cy - cell / 2},
		{cx - cell / 2, cy - cell * 3 / 2}
	};
	SDL_SetRenderDrawColor(renderer, 205, 210, 225, 42);
	SDL_RenderFillRect(renderer, &vertical);
	SDL_RenderFillRect(renderer, &horizontal);
	SDL_SetRenderDrawColor(renderer, 225, 230, 242, 185);
	SDL_RenderDrawLines(renderer, outline, (int) (sizeof(outline) / sizeof(outline[0])));
	SDL_SetRenderDrawColor(renderer, 235, 238, 248, 210);
	SDL_RenderDrawLine(renderer, cx, cy - cell * 5 / 4, cx - cell / 6, cy - cell);
	SDL_RenderDrawLine(renderer, cx, cy - cell * 5 / 4, cx + cell / 6, cy - cell);
	SDL_RenderDrawLine(renderer, cx, cy + cell * 5 / 4, cx - cell / 6, cy + cell);
	SDL_RenderDrawLine(renderer, cx, cy + cell * 5 / 4, cx + cell / 6, cy + cell);
	SDL_RenderDrawLine(renderer, cx - cell * 5 / 4, cy, cx - cell, cy - cell / 6);
	SDL_RenderDrawLine(renderer, cx - cell * 5 / 4, cy, cx - cell, cy + cell / 6);
	SDL_RenderDrawLine(renderer, cx + cell * 5 / 4, cy, cx + cell, cy - cell / 6);
	SDL_RenderDrawLine(renderer, cx + cell * 5 / 4, cy, cx + cell, cy + cell / 6);
}

void mAndroidOverlayDraw(SDL_Renderer* renderer, const SDL_Rect* view) {
	if (!overlay.window) return;
	if (_externalControllerConnected()) {
		mAndroidOverlayReset();
		return;
	}
	struct OverlayButton buttons[12];
	int n = _layout(view, buttons);
	int w, h;
	SDL_GetWindowSize(overlay.window, &w, &h);
	SDL_SetRenderDrawBlendMode(renderer, SDL_BLENDMODE_BLEND);
	if (n >= 4) _drawDpad(renderer, buttons);

	SDL_SetRenderDrawColor(renderer, 225, 230, 242, 175);
	int i;
	for (i = 4; i < n; ++i) {
		const SDL_Rect* r = &buttons[i].rect;
		if (i == 4 || i == 5) {
			int radius = (r->w < r->h ? r->w : r->h) / 2 - 2;
			int cx = r->x + r->w / 2;
			int cy = r->y + r->h / 2;
			_drawCircleOutline(renderer, cx, cy, radius);
			_drawCircleOutline(renderer, cx, cy, radius - 2);
		} else {
			_drawOutlinedRect(renderer, r);
		}
	}

	SDL_Surface* surf = _makeSurface(w, h);
	if (!surf) return;
	Uint32 white = SDL_MapRGBA(surf->format, 0xE8, 0xEA, 0xF0, 0xD8);
	for (i = 4; i < n; ++i) {
		int scale = (i == 4 || i == 5) ? 3 : 1;
		int textW = (int) strlen(buttons[i].label) * 8 * scale;
		int textH = 8 * scale;
		int tx = buttons[i].rect.x + (buttons[i].rect.w - textW) / 2;
		int ty = buttons[i].rect.y + (buttons[i].rect.h - textH) / 2;
		_blitText(surf, buttons[i].label, tx, ty, scale, white);
	}
	SDL_Texture* tex = SDL_CreateTextureFromSurface(renderer, surf);
	SDL_FreeSurface(surf);
	if (tex) {
		SDL_SetTextureBlendMode(tex, SDL_BLENDMODE_BLEND);
		SDL_RenderCopy(renderer, tex, NULL, NULL);
		SDL_DestroyTexture(tex);
	}
}
"""
source = source[:source.index(draw_start)] + draw
ui_path.write_text(source)
print("mGBA patch 0.3.2 aplicado.")
