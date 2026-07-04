import random
import time
import math
import customtkinter as ctk
import display_settings as ds
class ScreensaverController:
    def __init__(self, parent_app, monitor_index: int = 1):
        self.parent = parent_app
        self.monitor_index = monitor_index
        self.window = None
        self.canvas = None
        self._animating = False
        self._anim_type = None
        self._speed = 3
        self._width = 0
        self._height = 0
        self._state = {}
    def start_animation(self, anim_type: str, speed: int = 3):
        if self.window is not None:
            self.stop_animation()
        info = ds.get_monitor_info(self.monitor_index)
        if not info:
            print(f"[Screensaver] Could not find info for monitor {self.monitor_index}")
            return False
        x = info.get("position_x", 0)
        y = info.get("position_y", 0)
        w = info.get("width", 1920)
        h = info.get("height", 1080)
        self.window = ctk.CTkToplevel(self.parent)
        self.window.title("Screensaver")
        self.window.geometry(f"{w}x{h}+{x}+{y}")
        self.window.overrideredirect(True)
        self.window.attributes("-topmost", True)
        self.window.configure(fg_color="#000000")
        self.window.bind("<Button-1>", lambda e: self.stop_animation())
        self.window.bind("<Escape>", lambda e: self.stop_animation())
        self.canvas = ctk.CTkCanvas(
            self.window, 
            width=w, 
            height=h, 
            bg="#000000", 
            highlightthickness=0
        )
        self.canvas.pack(fill="both", expand=True)
        self._width = w
        self._height = h
        self._anim_type = anim_type
        self._speed = speed
        self._state = {}
        self._init_animation()
        self._animating = True
        self._update_loop()
        return True
    def stop_animation(self):
        self._animating = False
        if self.window:
            try:
                self.window.destroy()
            except:
                pass
            self.window = None
            self.canvas = None
    def is_running(self) -> bool:
        return self.window is not None
    def _init_animation(self):
        if self._anim_type == "Matrix Digital Rain":
            font_size = max(16, int(self._width * 0.015))
            columns = self._width // font_size
            drops = []
            chars = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789$+-*/=%\"'#&_(),.;:?!"
            trail_length = 6
            for col in range(columns):
                x = col * font_size
                y_offset = random.uniform(-self._height, 0)
                speed = random.uniform(3, 10) + self._speed
                texts = []
                for i in range(trail_length):
                    color = "#00FF41" if i == 0 else f"#00{max(10, 255 - i*40):02X}00"
                    t_id = self.canvas.create_text(
                        x, y_offset - (i * font_size), 
                        text=random.choice(chars), 
                        fill=color, 
                        font=("Consolas", font_size)
                    )
                    texts.append(t_id)
                drops.append({"y": y_offset, "speed": speed, "texts": texts})
            self._state = {"mode": "matrix", "drops": drops, "font_size": font_size, "chars": chars, "trail": trail_length}
        elif self._anim_type in ["3D Rotating Sphere", "3D Rotating Cube", "3D Rotating Pyramid", "3D Rotating Torus"]:
            shape = self._create_shape_data(self._anim_type.replace("3D Rotating ", ""), scale=1.0)
            self._setup_shape_lines(shape)
            shape["x"], shape["y"], shape["z"] = 0.0, 0.0, 0.0
            shape["dx"], shape["dy"], shape["dz"] = 0.0, 0.0, 0.0
            shape["dax"] = self._speed * 0.005
            shape["day"] = self._speed * 0.007
            shape["daz"] = self._speed * 0.003
            self._state = {
                "mode": "3d",
                "shapes": [shape],
                "fov": max(self._width, self._height) * 1.5,
                "cx": self._width / 2,
                "cy": self._height / 2
            }
        elif self._anim_type == "3D Shape Swarm":
            shape_types = ["Sphere", "Cube", "Pyramid", "Torus"]
            shapes = []
            for _ in range(8):  
                stype = random.choice(shape_types)
                shape = self._create_shape_data(stype, scale=0.4)
                self._setup_shape_lines(shape)
                shape["x"] = random.uniform(-self._width*0.4, self._width*0.4)
                shape["y"] = random.uniform(-self._height*0.4, self._height*0.4)
                shape["z"] = random.uniform(-self._width*0.3, self._width*0.3)
                speed_mult = self._speed * 1.5
                shape["dx"] = random.uniform(-1, 1) * speed_mult
                shape["dy"] = random.uniform(-1, 1) * speed_mult
                shape["dz"] = random.uniform(-1, 1) * speed_mult
                rot_mult = self._speed * 0.01
                shape["dax"] = random.uniform(-1, 1) * rot_mult
                shape["day"] = random.uniform(-1, 1) * rot_mult
                shape["daz"] = random.uniform(-1, 1) * rot_mult
                shapes.append(shape)
            self._state = {
                "mode": "3d",
                "shapes": shapes,
                "fov": max(self._width, self._height) * 1.5,
                "cx": self._width / 2,
                "cy": self._height / 2
            }
    def _create_shape_data(self, shape_type: str, scale: float):
        nodes = []
        edges = []
        color = "#FFFFFF"
        width = 2
        capstyle = "round"
        base_size = min(self._width, self._height) * 0.35 * scale
        if shape_type == "Sphere":
            rings = 10
            segments = 10
            color = "#00D4FF"
            for i in range(rings + 1):
                phi = math.pi * i / rings
                for j in range(segments):
                    theta = 2 * math.pi * j / segments
                    x = base_size * math.sin(phi) * math.cos(theta)
                    y = base_size * math.cos(phi)
                    z = base_size * math.sin(phi) * math.sin(theta)
                    nodes.append([x, y, z])
            for i in range(rings):
                for j in range(segments):
                    idx = i * segments + j
                    next_j = idx + 1 if j < segments - 1 else i * segments
                    next_i = idx + segments
                    edges.append((idx, next_j))
                    if i < rings:
                        edges.append((idx, next_i))
        elif shape_type == "Cube":
            s = base_size * 0.7
            color = "#3FB950"
            width = max(2, int(4 * scale))
            nodes = [
                [-s, -s, -s], [s, -s, -s], [s, s, -s], [-s, s, -s],
                [-s, -s, s], [s, -s, s], [s, s, s], [-s, s, s]
            ]
            edges = [
                (0,1), (1,2), (2,3), (3,0),
                (4,5), (5,6), (6,7), (7,4),
                (0,4), (1,5), (2,6), (3,7)
            ]
        elif shape_type == "Pyramid":
            s = base_size
            color = "#FF5733"
            width = max(2, int(4 * scale))
            nodes = [
                [-s, -s, -s], [s, -s, -s], [0, -s, s], [0, s, 0]
            ]
            edges = [
                (0,1), (1,2), (2,0), (0,3), (1,3), (2,3)
            ]
        elif shape_type == "Torus":
            color = "#F033FF"
            R = base_size * 0.7
            r = base_size * 0.3
            segments_main = 14
            segments_tube = 7
            for i in range(segments_main):
                theta = i * 2 * math.pi / segments_main
                for j in range(segments_tube):
                    phi = j * 2 * math.pi / segments_tube
                    x = (R + r * math.cos(phi)) * math.cos(theta)
                    y = (R + r * math.cos(phi)) * math.sin(theta)
                    z = r * math.sin(phi)
                    nodes.append([x, y, z])
            for i in range(segments_main):
                for j in range(segments_tube):
                    idx = i * segments_tube + j
                    next_j = i * segments_tube + ((j + 1) % segments_tube)
                    next_i = ((i + 1) % segments_main) * segments_tube + j
                    edges.append((idx, next_j))
                    edges.append((idx, next_i))
        return {
            "type": shape_type,
            "nodes": nodes,
            "edges": edges,
            "color": color,
            "width": width,
            "capstyle": capstyle,
            "angle_x": random.uniform(0, math.pi*2),
            "angle_y": random.uniform(0, math.pi*2),
            "angle_z": random.uniform(0, math.pi*2),
            "line_ids": []
        }
    def _setup_shape_lines(self, shape):
        for _ in shape["edges"]:
            line_id = self.canvas.create_line(0,0,0,0, fill=shape["color"], width=shape["width"], capstyle=shape["capstyle"])
            shape["line_ids"].append(line_id)
    def _update_loop(self):
        if not self._animating or not self.window or not self.canvas:
            return
        try:
            if self._state.get("mode") == "matrix":
                self._update_matrix()
            elif self._state.get("mode") == "3d":
                self._update_3d_engine()
            self.parent.after(16, self._update_loop)
        except Exception as e:
            print(f"[Screensaver] Animation error: {e}")
            self.stop_animation()
    def _update_matrix(self):
        st = self._state
        fs = st["font_size"]
        for drop in st["drops"]:
            drop["y"] += drop["speed"]
            if random.random() > 0.7:
                self.canvas.itemconfig(drop["texts"][0], text=random.choice(st["chars"]))
            for i, t_id in enumerate(drop["texts"]):
                y_pos = drop["y"] - (i * fs)
                self.canvas.coords(t_id, self.canvas.coords(t_id)[0], y_pos)
            if drop["y"] - (st["trail"] * fs) > self._height and random.random() > 0.95:
                drop["y"] = 0
                for i, t_id in enumerate(drop["texts"]):
                    self.canvas.coords(t_id, self.canvas.coords(t_id)[0], 0 - (i * fs))
    def _update_3d_engine(self):
        st = self._state
        cx, cy, fov = st["cx"], st["cy"], st["fov"]
        for shape in st["shapes"]:
            shape["angle_x"] += shape["dax"]
            shape["angle_y"] += shape["day"]
            shape["angle_z"] += shape["daz"]
            shape["x"] += shape["dx"]
            shape["y"] += shape["dy"]
            shape["z"] += shape["dz"]
            limit_x = self._width * 0.45
            limit_y = self._height * 0.45
            limit_z = self._width * 0.4
            if shape["x"] > limit_x or shape["x"] < -limit_x: shape["dx"] *= -1
            if shape["y"] > limit_y or shape["y"] < -limit_y: shape["dy"] *= -1
            if shape["z"] > limit_z or shape["z"] < -limit_z: shape["dz"] *= -1
            ax, ay, az = shape["angle_x"], shape["angle_y"], shape["angle_z"]
            cx_rot, sx_rot = math.cos(ax), math.sin(ax)
            cy_rot, sy_rot = math.cos(ay), math.sin(ay)
            cz_rot, sz_rot = math.cos(az), math.sin(az)
            projected = []
            for nx, ny, nz in shape["nodes"]:
                xy = cx_rot * ny - sx_rot * nz
                xz = sx_rot * ny + cx_rot * nz
                yx = cy_rot * nx + sy_rot * xz
                yz = cy_rot * xz - sy_rot * nx
                zx = cz_rot * yx - sz_rot * xy
                zy = sz_rot * yx + cz_rot * xy
                wx = zx + shape["x"]
                wy = zy + shape["y"]
                wz = yz + shape["z"]
                distance = fov
                z_final = wz + distance
                if z_final > 0:
                    scale = fov / z_final
                    screen_x = cx + wx * scale
                    screen_y = cy + wy * scale
                    projected.append((screen_x, screen_y))
                else:
                    projected.append((0, 0))
            for i, edge in enumerate(shape["edges"]):
                p1 = projected[edge[0]]
                p2 = projected[edge[1]]
                self.canvas.coords(shape["line_ids"][i], p1[0], p1[1], p2[0], p2[1])