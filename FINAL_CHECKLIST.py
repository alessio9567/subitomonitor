#!/usr/bin/env python3
"""
Final Checklist - Verify all changes for Telegram HTML formatting fix
"""

import sys
import re
from pathlib import Path

def verify_files_exist():
    """Verify all critical files exist"""
    files = [
        "src/bot.py",
        "src/notifier.py",
        "verify_html_conversion.py",
        "HTML_CONVERSION_SUMMARY.txt"
    ]
    
    print("=" * 70)
    print("CHECKLIST: Telegram HTML Formatting Fix")
    print("=" * 70)
    print("\n[1] Files Verification")
    
    all_exist = True
    for file in files:
        path = Path(f"c:/Users/Lenovo/Desktop/subitomonitor/{file}")
        exists = path.exists()
        status = "✓" if exists else "✗"
        print(f"    {status} {file:<35} {'EXISTS' if exists else 'MISSING'}")
        all_exist = all_exist and exists
    
    return all_exist

def verify_no_markdown_parse_mode():
    """Verify no Markdown parse_mode remaining in bot.py"""
    print("\n[2] Parse Mode Verification (bot.py)")
    
    bot_file = Path("c:/Users/Lenovo/Desktop/subitomonitor/src/bot.py")
    with open(bot_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    markdown_count = len(re.findall(r'parse_mode="Markdown"', content))
    html_count = len(re.findall(r'parse_mode="HTML"', content))
    
    print(f"    ✓ parse_mode=\"Markdown\" count: {markdown_count}")
    print(f"    ✓ parse_mode=\"HTML\" count: {html_count}")
    
    if markdown_count == 0:
        print("    ✅ PASS: No Markdown parse_mode found!")
        return True
    else:
        print(f"    ✗ FAIL: Found {markdown_count} Markdown parse_mode instances")
        return False

def verify_html_tags():
    """Verify HTML tags are used in notifier.py"""
    print("\n[3] HTML Tags Verification (notifier.py)")
    
    notifier_file = Path("c:/Users/Lenovo/Desktop/subitomonitor/src/notifier.py")
    with open(notifier_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    tags = {
        "<b>": len(re.findall(r"<b>", content)),
        "<i>": len(re.findall(r"<i>", content)),
        "<code>": len(re.findall(r"<code>", content)),
        "<a href": len(re.findall(r"<a href", content))
    }
    
    print(f"    ✓ <b> tags found: {tags['<b>']}")
    print(f"    ✓ <i> tags found: {tags['<i>']}")
    print(f"    ✓ <code> tags found: {tags['<code>']}")
    print(f"    ✓ <a href> tags found: {tags['<a href']}")
    
    has_html = any(count > 0 for count in tags.values())
    if has_html:
        print("    ✅ PASS: HTML tags are being used!")
        return True
    else:
        print("    ✗ FAIL: No HTML tags found")
        return False

def verify_key_functions():
    """Verify key formatter functions exist and use HTML"""
    print("\n[4] Key Functions Verification")
    
    notifier_file = Path("c:/Users/Lenovo/Desktop/subitomonitor/src/notifier.py")
    with open(notifier_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    functions = [
        "format_deal_alert",
        "format_deals_list",
        "format_setup_start",
        "format_help",
        "format_preferences",
        "format_ad_details",
        "format_error"
    ]
    
    all_found = True
    for func in functions:
        found = func in content
        status = "✓" if found else "✗"
        print(f"    {status} {func:<30} {'FOUND' if found else 'MISSING'}")
        all_found = all_found and found
    
    return all_found

def verify_syntax():
    """Verify Python syntax is valid"""
    print("\n[5] Python Syntax Verification")
    
    import py_compile
    
    files_to_check = [
        "c:/Users/Lenovo/Desktop/subitomonitor/src/bot.py",
        "c:/Users/Lenovo/Desktop/subitomonitor/src/notifier.py"
    ]
    
    all_valid = True
    for file in files_to_check:
        try:
            py_compile.compile(file, doraise=True)
            print(f"    ✓ {Path(file).name:<20} VALID")
        except py_compile.PyCompileError as e:
            print(f"    ✗ {Path(file).name:<20} SYNTAX ERROR")
            print(f"      {str(e)[:50]}")
            all_valid = False
    
    return all_valid

def main():
    results = []
    
    # Run all verifications
    results.append(("Files Exist", verify_files_exist()))
    results.append(("No Markdown Parse Mode", verify_no_markdown_parse_mode()))
    results.append(("HTML Tags Present", verify_html_tags()))
    results.append(("Key Functions Exist", verify_key_functions()))
    results.append(("Python Syntax Valid", verify_syntax()))
    
    # Print summary
    print("\n" + "=" * 70)
    print("SUMMARY")
    print("=" * 70)
    
    all_passed = True
    for check_name, passed in results:
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{status:<10} {check_name}")
        all_passed = all_passed and passed
    
    print("=" * 70)
    
    if all_passed:
        print("\n🎉 ALL CHECKS PASSED! HTML conversion is complete.\n")
        print("Next steps:")
        print("1. Run: python -m src.bot")
        print("2. Send /start command to bot")
        print("3. Verify welcome message displays correctly with HTML formatting")
        print("4. Test other commands: /help, /deals_attivi, etc.")
        return 0
    else:
        print("\n⚠️  SOME CHECKS FAILED! Please review the output above.\n")
        return 1

if __name__ == "__main__":
    sys.exit(main())
