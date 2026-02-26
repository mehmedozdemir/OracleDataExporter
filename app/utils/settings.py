import json
import os
import ctypes
import base64

# Simple obfuscation for saved passwords (not highly secure, but prevents plain text viewing)
def _obfuscate(text: str) -> str:
    return base64.b64encode(text.encode('utf-8')).decode('utf-8')

def _deobfuscate(encoded_text: str) -> str:
    try:
        return base64.b64decode(encoded_text.encode('utf-8')).decode('utf-8')
    except Exception:
        return ""

class SettingsManager:
    """Manages application settings and saved Oracle connections."""
    def __init__(self):
        # Save settings in the user's AppData directory or project directory
        app_data = os.getenv('APPDATA')
        if app_data:
            self.settings_dir = os.path.join(app_data, "OracleDataExporter")
        else:
            self.settings_dir = os.path.join(os.path.dirname(__file__), "..", "..", "data")
            
        os.makedirs(self.settings_dir, exist_ok=True)
        self.settings_file = os.path.join(self.settings_dir, "connections.json")
        self.connections = self.load_connections()

    def load_connections(self) -> dict:
        if not os.path.exists(self.settings_file):
            return {}
        try:
            with open(self.settings_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                
            # Deobfuscate passwords
            for k, v in data.items():
                if "password" in v:
                    v["password"] = _deobfuscate(v["password"])
            return data
        except Exception as e:
            print(f"Error loading connections: {e}")
            return {}

    def save_connections(self, connections: dict):
        try:
            # Create a copy to obfuscate passwords before saving
            save_data = {}
            for k, v in connections.items():
                conn_copy = v.copy()
                if "password" in conn_copy:
                    conn_copy["password"] = _obfuscate(conn_copy["password"])
                save_data[k] = conn_copy
                
            with open(self.settings_file, 'w', encoding='utf-8') as f:
                json.dump(save_data, f, indent=4)
        except Exception as e:
            print(f"Error saving connections: {e}")

    def add_connection(self, name: str, details: dict):
        self.connections[name] = details
        self.save_connections(self.connections)

    def delete_connection(self, name: str):
        if name in self.connections:
            del self.connections[name]
            self.save_connections(self.connections)

    def get_connection(self, name: str) -> dict:
        return self.connections.get(name)
