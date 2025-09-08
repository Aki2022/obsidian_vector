#!/bin/bash
# @raycast.schemaVersion 1
# @raycast.title Vector
# @raycast.mode silent
# @raycast.icon 🔍
# @raycast.argument1 { "type": "dropdown", "placeholder": "default: update", "optional": true, "data": [{"title": "Update", "value": "update"}, {"title": "Initialize", "value": "init"}, {"title": "Search", "value": "search"}] }
# @raycast.argument2 { "type": "text", "placeholder": "Search query", "optional": true }

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"

# Parse arguments
COMMAND="${1:-update}"
QUERY="${2:-}"

cd "$PROJECT_DIR"

# Handle different commands appropriately
if [ "$COMMAND" = "search" ]; then
    # Search needs immediate output, use exec
    if command -v uv &> /dev/null; then
        exec uv run python "$SCRIPT_DIR/background_vector.py" "$COMMAND" ${QUERY:+"$QUERY"}
    else
        exec python3 "$SCRIPT_DIR/background_vector.py" "$COMMAND" ${QUERY:+"$QUERY"}
    fi
else
    # Update and init run in background
    if command -v uv &> /dev/null; then
        nohup bash -c "source '$PROJECT_DIR/.env' 2>/dev/null; if uv run python '$SCRIPT_DIR/background_vector.py' '$COMMAND'; then STATUS='success'; else STATUS='failed'; fi; source '$SCRIPT_DIR/background_slack.sh' 2>/dev/null && send_slack_notification \"\$STATUS\" \"vector.sh $COMMAND\" '' '' '' '' '' ''" >/dev/null 2>&1 &
    else
        nohup bash -c "source '$PROJECT_DIR/.env' 2>/dev/null; if python3 '$SCRIPT_DIR/background_vector.py' '$COMMAND'; then STATUS='success'; else STATUS='failed'; fi; source '$SCRIPT_DIR/background_slack.sh' 2>/dev/null && send_slack_notification \"\$STATUS\" \"vector.sh $COMMAND\" '' '' '' '' '' ''" >/dev/null 2>&1 &
    fi
    echo "Vector $COMMAND started in background"
fi