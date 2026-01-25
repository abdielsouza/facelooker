from .ipc_reader import IPCReader
import dearpygui.dearpygui as dpg

class Dashboard:
    yaw_text: str | int = "0.0"
    pitch_text: str | int = "0.0"
    pose_text: str | int = "unknown"

    @classmethod
    def render(cls):
        dpg.create_context()

        with dpg.window(label="FaceLooker Dashboard", width=420, height=240, no_title_bar=True, no_collapse=True, pos=(0,0), no_resize=True):
            cls.yaw_text = dpg.add_text("Yaw: 0.0")
            cls.pitch_text = dpg.add_text("Pitch: 0.0")
            cls.pose_text = dpg.add_text("Pose: unknown")

            dpg.set_frame_callback(1, cls.update_ui)

            dpg.create_viewport(title="FaceLooker", width=420, height=240, resizable=False)
            dpg.setup_dearpygui()
            dpg.show_viewport()
            dpg.start_dearpygui()
            dpg.destroy_context()
    
    @classmethod
    def update_ui(cls):
        data = IPCReader.get_state()

        dpg.set_value(cls.yaw_text, f"Yaw: {data["yaw"]:.2f}")
        dpg.set_value(cls.pitch_text, f"Pitch: {data["pitch"]:.2f}")
        dpg.set_value(cls.pose_text, f"Pose: {data["face_pose"]}")

        dpg.set_frame_callback(dpg.get_frame_count() + 1, cls.update_ui)

if __name__ == '__main__':
    Dashboard.render()