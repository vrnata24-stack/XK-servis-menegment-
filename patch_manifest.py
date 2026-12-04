import os
import glob

# 1. Patch AndroidManifest.xml with Android 12+ Bluetooth permissions
manifest_path = "android/app/src/main/AndroidManifest.xml"
with open(manifest_path, "r", encoding="utf-8") as f:
    xml = f.read()

perms = """    <uses-permission android:name="android.permission.BLUETOOTH" android:maxSdkVersion="30" />
    <uses-permission android:name="android.permission.BLUETOOTH_ADMIN" android:maxSdkVersion="30" />
    <uses-permission android:name="android.permission.BLUETOOTH_CONNECT" />
    <uses-permission android:name="android.permission.BLUETOOTH_SCAN" android:usesPermissionFlags="neverForLocation" />
    <uses-permission android:name="android.permission.ACCESS_FINE_LOCATION" />
    <uses-permission android:name="android.permission.ACCESS_COARSE_LOCATION" />
"""

if "BLUETOOTH_CONNECT" not in xml:
    xml = xml.replace("<application", perms + "\n    <application", 1)

with open(manifest_path, "w", encoding="utf-8") as f:
    f.write(xml)
print("AndroidManifest.xml patched with Android 12+ Bluetooth permissions.")

# 2. Patch MainActivity.java to keep screen awake (FLAG_KEEP_SCREEN_ON) while app is open
main_activities = glob.glob("android/app/src/main/java/**/MainActivity.java", recursive=True)
for ma_path in main_activities:
    with open(ma_path, "r", encoding="utf-8") as f:
        java = f.read()
    if "FLAG_KEEP_SCREEN_ON" not in java:
        imports = "import android.os.Bundle;\nimport android.view.WindowManager;\n"
        java = java.replace("import com.getcapacitor.BridgeActivity;", imports + "import com.getcapacitor.BridgeActivity;", 1)
        body = """public class MainActivity extends BridgeActivity {
    @Override
    public void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
    }
}"""
        if "public class MainActivity extends BridgeActivity {}" in java:
            java = java.replace("public class MainActivity extends BridgeActivity {}", body, 1)
        else:
            java = java.replace("public class MainActivity extends BridgeActivity {", body[:-1], 1)
        with open(ma_path, "w", encoding="utf-8") as f:
            f.write(java)
        print(f"Patched {ma_path} with FLAG_KEEP_SCREEN_ON.")
