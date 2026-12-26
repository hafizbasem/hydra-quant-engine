#!/usr/bin/env python3
"""
Fix for BinanceClient missing attributes
Created: July 16, 2025
"""

import os
import sys

def fix_binance_client():
    """Add missing attributes to BinanceClient"""
    
    # Read the current binance_client.py
    binance_file = "core/binance_client.py"
    
    if not os.path.exists(binance_file):
        print(f"Error: {binance_file} not found!")
        return False
    
    with open(binance_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Check if attributes already exist
    if "self.active_bots" in content and "def get_all_bots_status" in content:
        print("BinanceClient already has the required attributes!")
        return True
    
    # Find the __init__ method
    init_index = content.find("def __init__(self")
    if init_index == -1:
        print("Error: Could not find __init__ method!")
        return False
    
    # Find the end of __init__ method
    # Look for the next method definition or class end
    next_def = content.find("\n    def ", init_index + 1)
    if next_def == -1:
        next_def = len(content)
    
    # Add active_bots initialization before the end of __init__
    init_end = content.rfind("\n", init_index, next_def)
    
    # Add the missing attribute
    if "self.active_bots" not in content:
        addition = "\n        self.active_bots = {}  # Dictionary to store active bots"
        content = content[:init_end] + addition + content[init_end:]
        print("✓ Added self.active_bots attribute")
    
    # Add the missing method at the end of the class
    if "def get_all_bots_status" not in content:
        # Find the last method in the class
        class_end = content.rfind("\n\n")
        if class_end == -1:
            class_end = len(content)
        
        method_code = '''
    
    def get_all_bots_status(self):
        """Get status of all active bots"""
        try:
            bot_status = []
            for bot_id, bot_info in self.active_bots.items():
                status = {
                    'bot_id': bot_id,
                    'symbol': bot_info.get('symbol', 'Unknown'),
                    'status': bot_info.get('status', 'Active'),
                    'profit': bot_info.get('profit', 0.0),
                    'created_at': bot_info.get('created_at', 'Unknown')
                }
                bot_status.append(status)
            return bot_status
        except Exception as e:
            self.logger.error(f"Error getting bot status: {e}")
            return []
'''
        content = content[:class_end] + method_code + content[class_end:]
        print("✓ Added get_all_bots_status() method")
    
    # Write the fixed content back
    with open(binance_file, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print("\n✅ BinanceClient has been fixed!")
    print("The bot should now run without errors.")
    return True

if __name__ == "__main__":
    print("Fixing BinanceClient missing attributes...")
    if fix_binance_client():
        print("\nYou can now restart the bot and it should work properly!")
    else:
        print("\nFailed to fix BinanceClient. Please check the errors above.") 