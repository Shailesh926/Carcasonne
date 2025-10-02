import arcade
import arcade.gui

SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 720
SCREEN_TITLE = "Carcassonne UI Template"
TILE_SIZE = 128

class GameView(arcade.View):
    def __init__(self):
        super().__init__()
        arcade.set_background_color(arcade.color.DARK_SLATE_GRAY)

        self.placed_tiles_list = arcade.SpriteList()
        self.held_tile_list = arcade.SpriteList()

        self.camera = arcade.camera.Camera2D(window=self.window)

        self.ui_manager = arcade.gui.UIManager(self.window)
        self._setup_ui()
        
        self.held_tile = None
        self.draw_new_tile()

    def _setup_ui(self):
        box = arcade.gui.UIBoxLayout(vertical=False)
        draw_button = arcade.gui.UIFlatButton(text="Draw Tile", width=200)
        box.add(draw_button.with_padding(right=20))
        draw_button.on_click = self.on_click_draw_button
        self.ui_manager.add(
            arcade.gui.UIAnchorLayout(
                anchor_x="center_x",
                anchor_y="bottom",
                child=box
            ).with_padding(bottom=20)
        )

        blue_style = {
            "normal": {
                "bg_color": arcade.color.DODGER_BLUE,
                "border_color": arcade.color.WHITE,
                "border_width": 2,
                "font_color": arcade.color.WHITE,
            },
            "hover": {
                "bg_color": arcade.color.ROYAL_BLUE,
                "border_color": arcade.color.WHITE,
                "border_width": 2,
            },
            "press": {
                "bg_color": arcade.color.NAVY_BLUE,
                "border_color": arcade.color.WHITE,
                "border_width": 2,
            }
        }

        haha_button = arcade.gui.UIFlatButton(text="haha", width=150, style=blue_style)

        @haha_button.event("on_click")
        def on_click_haha_button(event):
            print("Haha button clicked!")

        self.ui_manager.add(
            arcade.gui.UIAnchorLayout(
                anchor_x="right",
                anchor_y="top",
                child=haha_button
            ).with_padding(top=20, right=20)
        )

    def on_click_draw_button(self, event):
        print("Draw Tile button clicked!")
        self.draw_new_tile()
        
    def draw_new_tile(self):
        self.held_tile = arcade.SpriteSolidColor(TILE_SIZE, TILE_SIZE, arcade.color.CORNFLOWER_BLUE)
        self.held_tile.position = (0, 0)
        self.held_tile.my_color = arcade.color.CORNFLOWER_BLUE

        self.held_tile_list.clear()
        self.held_tile_list.append(self.held_tile)

    def on_draw(self):
        self.clear()
        
        self.camera.use()
        self.placed_tiles_list.draw()
        self.held_tile_list.draw()

        self.window.default_camera.use()
        self.ui_manager.draw()
        arcade.Text("Right-click and drag to pan", 10, self.window.height - 25, arcade.color.WHITE, 14).draw()
        arcade.Text("Press 'R' to rotate", 10, self.window.height - 50, arcade.color.WHITE, 14).draw()
        arcade.Text("Left-click to place tile", 10, self.window.height - 75, arcade.color.WHITE, 14).draw()

    def on_mouse_motion(self, x, y, dx, dy):
        if self.held_tile:
            world_x, world_y, _ = self.camera.unproject((x, y))

            snapped_x = round(world_x / TILE_SIZE) * TILE_SIZE
            snapped_y = round(world_y / TILE_SIZE) * TILE_SIZE
            
            self.held_tile.position = (snapped_x, snapped_y)

    def on_mouse_drag(self, x, y, dx, dy, buttons, modifiers):
        if buttons == arcade.MOUSE_BUTTON_RIGHT:
            pos = self.camera.position
            new_pos = (pos.x - dx, pos.y - dy)
            self.camera.position=new_pos

    def on_mouse_press(self, x, y, button, modifiers):
        if self.ui_manager.on_mouse_press(x, y, button, modifiers):
            return

        if button == arcade.MOUSE_BUTTON_LEFT and self.held_tile:
            new_tile = arcade.SpriteSolidColor(TILE_SIZE, TILE_SIZE, self.held_tile.my_color)
            new_tile.position = self.held_tile.position
            new_tile.angle = self.held_tile.angle

            self.placed_tiles_list.append(new_tile)

    def on_key_press(self, key, modifiers):
        if key == arcade.key.R and self.held_tile:
            self.held_tile.angle += 90

    def on_show_view(self):
        arcade.set_background_color(arcade.color.DARK_SLATE_GRAY)
        self.ui_manager.enable()

    def on_hide_view(self):
        self.ui_manager.disable()

def main():
    window = arcade.Window(SCREEN_WIDTH, SCREEN_HEIGHT, SCREEN_TITLE, resizable=True)
    game_view = GameView()
    window.show_view(game_view)
    arcade.run()

if __name__ == "__main__":
    main()