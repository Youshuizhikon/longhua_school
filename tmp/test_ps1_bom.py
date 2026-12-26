import sys, types
sys.modules.setdefault("bpy", types.ModuleType("bpy"))
sys.path.insert(0, r"F:\codexworkspace\longhua_school\scripts")
import env_check
print(env_check._ps1_bom(r"F:\codexworkspace\longhua_school\scripts"))
