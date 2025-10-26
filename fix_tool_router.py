import re

with open("tool-router/main.py", "r") as f:
    content = f.read()

# Fix the session.get() call
old = """    TOOL_ROUTER_URL = session.get('url', '')
except Exception as e:
    sys.stderr.write(f"Error creating Tool Router session: {e}\\n")
    TOOL_ROUTER_URL = None"""

new = """    # session is an object, not a dict - use getattr
    TOOL_ROUTER_URL = getattr(session, 'url', '') if session else ''
except Exception as e:
    sys.stderr.write(f"Error creating Tool Router session: {e}\\n")
    sys.stderr.flush()
    TOOL_ROUTER_URL = None"""

content = content.replace(old, new)

with open("tool-router/main.py", "w") as f:
    f.write(content)

print("✅ Fixed tool-router main.py")
