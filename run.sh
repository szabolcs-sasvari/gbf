source .venv/bin/activate

pytest

mkdir -p logs
TIMESTAMP=$(date +"%d-%m-%Y_%H-%M-%S")
LOG_FILE="logs/cli_${TIMESTAMP}.log"

CLI_ARG_BUMBLE_DEVICE_CONFIG="cfg/classic.json"
CLI_ARG_SOURCE_BLUETOOTH_DEVICE_CONFIG="usb:0" 
CLI_ARG_SINK_BLUETOOTH_DEVICE_ADDRESS="3C:78:95:78:7E:20"
CLI_INPUT_DATA_PATH="data/sample.sbc"

if [ -z "$CLI_INPUT_DATA_PATH" ]
then
    echo "Error: empty input data path!"
    exit 1
fi

sudo PYTHONPATH=src .venv/bin/python3 -u -m main \
"$CLI_ARG_BUMBLE_DEVICE_CONFIG" \
"$CLI_ARG_SOURCE_BLUETOOTH_DEVICE_CONFIG" \
"$CLI_ARG_SINK_BLUETOOTH_DEVICE_ADDRESS" \
"$CLI_INPUT_DATA_PATH" \
2>&1 | \
tee /dev/tty | \
perl -pe 's/\x1b\[[0-9;]*[a-zA-Z]//g' > "$LOG_FILE"
