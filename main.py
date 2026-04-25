import os
import shutil
from core.app import BridgeScaleApp
from config import AppConfig

def migrate_config_files():
    """Migrate old config files to new backup folder location"""
    print("🔄 Checking for configuration files to migrate...")
    
    # List of old config files in root directory
    old_files = [
        "scale_config.json",
        "network_backup_config.json",
        "system_settings.json",
        "scale_calibration.json"
    ]
    
    # Ensure backup folder exists
    if not os.path.exists(AppConfig.BACKUP_FOLDER):
        os.makedirs(AppConfig.BACKUP_FOLDER)
        print(f"✅ Created backup folder: {AppConfig.BACKUP_FOLDER}")
    
    migrated_count = 0
    
    # Check each old file
    for filename in old_files:
        old_path = filename
        new_path = os.path.join(AppConfig.BACKUP_FOLDER, filename)
        
        # If old file exists and new file doesn't exist, migrate it
        if os.path.exists(old_path) and not os.path.exists(new_path):
            try:
                shutil.copy2(old_path, new_path)
                print(f"✅ Migrated: {filename} → {AppConfig.BACKUP_FOLDER}/")
                migrated_count += 1
                
                # Optional: Rename old file as backup (comment out if you want to keep)
                # os.rename(old_path, old_path + ".old")
                
            except Exception as e:
                print(f"❌ Failed to migrate {filename}: {e}")
        
        # If both exist, leave as is
        elif os.path.exists(old_path) and os.path.exists(new_path):
            print(f"ℹ️ {filename} already exists in backup folder, skipping")
    
    if migrated_count > 0:
        print(f"✅ Migrated {migrated_count} configuration file(s) to {AppConfig.BACKUP_FOLDER}/")
    else:
        print("✅ No files needed migration")
    
    # Create empty config files if needed
    for filename in old_files:
        new_path = os.path.join(AppConfig.BACKUP_FOLDER, filename)
        if not os.path.exists(new_path):
            try:
                with open(new_path, 'w') as f:
                    if filename == "scale_config.json":
                        import json
                        json.dump(AppConfig.SCALE_CONFIG, f, indent=4)
                    else:
                        f.write("{}")
                print(f"✅ Created default: {filename}")
            except Exception as e:
                print(f"❌ Failed to create {filename}: {e}")

def main():
    """Main application entry point"""
    print("🚀 Starting Professional Bridge Scale Application...")
    print("⚖️ Arduino Uno Scale Integration Enabled")
    print("🔐 Admin Access Control Enabled")
    
    # Ensure required folders exist
    AppConfig.ensure_folders()
    
    # Migrate old config files to new location
    migrate_config_files()
    
    print("📊 Date-wise Reports Enabled")
    
    app = BridgeScaleApp()
    app.run()

if __name__ == "__main__":
    main()