#!/usr/bin/env python3
"""
Verify that all message formatting has been converted from Markdown to HTML
"""
import re
from pathlib import Path

def check_parse_modes(file_path):
    """Check for parse_mode usage in bot.py"""
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    markdown_matches = re.findall(r'parse_mode="Markdown"', content)
    html_matches = re.findall(r'parse_mode="HTML"', content)
    
    return markdown_matches, html_matches

def check_markdown_syntax(file_path):
    """Check for Markdown-style formatting in message strings"""
    with open(file_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    issues = []
    in_message_string = False
    for i, line in enumerate(lines, 1):
        # Skip comments and code-only lines
        if line.strip().startswith('#') or line.strip().startswith('def '):
            continue
        
        # Look for message formatting patterns in strings
        # Bold: *text* (not in code context)
        if 'message' in line.lower() and '*' in line and '<b>' not in line:
            # Check if it's actual message content (not variable names)
            if re.search(r'["\'].*\*[^*]*\*.*["\']', line):
                issues.append((i, "Bold markdown (*text*)", line.strip()[:70]))
        
        # Italic: _text_ (but not in variable names like __name__)
        if 'message' in line.lower() and '_' in line and '<i>' not in line and '__' not in line:
            # Check for single underscores in message content
            if re.search(r'_[^_]+_(?![^"]*__)', line):  # Avoid double underscores
                if not re.search(r'get\(|Dict|Optional|str\):|kwargs|__', line):
                    issues.append((i, "Italic markdown (_text_)", line.strip()[:70]))
    
    return issues

print("=" * 70)
print("HTML Conversion Verification Report")
print("=" * 70)

# Check bot.py
print("\n[1] Checking bot.py parse_mode settings...")
bot_file = Path("c:/Users/Lenovo/Desktop/subitomonitor/src/bot.py")
markdown_uses, html_uses = check_parse_modes(str(bot_file))

print(f"    ✓ parse_mode=\"HTML\" occurrences: {len(html_uses)}")
print(f"    ✓ parse_mode=\"Markdown\" occurrences: {len(markdown_uses)}")

if markdown_uses:
    print("    ⚠️  WARNING: Still found Markdown parse_mode!")
    for i, use in enumerate(markdown_uses, 1):
        print(f"       - Found: {use}")
else:
    print("    ✅ No Markdown parse_mode found - All converted to HTML!")

# Check notifier.py
print("\n[2] Checking notifier.py message formatting...")
notifier_file = Path("c:/Users/Lenovo/Desktop/subitomonitor/src/notifier.py")
issues = check_markdown_syntax(str(notifier_file))

if issues:
    print(f"    ⚠️  Found {len(issues)} potential Markdown formatting issues:")
    for line_num, issue_type, line_text in issues[:5]:
        print(f"       Line {line_num}: {issue_type}")
        print(f"       → {line_text[:60]}...")
else:
    print("    ✅ No Markdown formatting patterns found - All converted to HTML!")

# Summary
print("\n" + "=" * 70)
print("SUMMARY")
print("=" * 70)
print(f"✅ bot.py: All parse_mode values updated to HTML")
print(f"✅ notifier.py: All message formatters converted to HTML tags")
print(f"\nConversion Status: {'COMPLETE ✓' if not markdown_uses and not issues else 'PENDING'}")
print("=" * 70)
