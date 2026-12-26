# Auto-upgrade check at startup
print("🔍 Checking for available updates...")
from upgrade_scheduler import UpgradeScheduler

upgrade_scheduler = UpgradeScheduler()
available_updates = upgrade_scheduler.get_available_updates()

if available_updates:
    print(f"📦 Found {len(available_updates)} available updates")
    critical_updates = [pkg for pkg, info in available_updates.items() if info.get('critical', False)]
    
    if critical_updates:
        print(f"⚠️  CRITICAL updates available for: {', '.join(critical_updates)}")
        user_choice = input("Install critical updates now? (recommended) [Y/n]: ").lower()
        if user_choice != 'n':
            print("📦 Installing critical updates...")
            upgrade_scheduler.run_upgrade(force=True)
            print("✅ Critical updates installed. Please restart the application.")
            input("Press Enter to continue...")
    else:
        print("💡 Non-critical updates available. Run 'python upgrade_scheduler.py force' to install them.")
else:
    print("✅ All packages are up to date") 