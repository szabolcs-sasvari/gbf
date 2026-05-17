# Setup guide

### Check python version
```bash
python3 --version
```

### Create venv
```bash 
python3 -m venv .venv
```

### Activate venv
```bash
source .venv/bin/activate
```

### Intall dependencies
```bash
python3 -m pip install --upgrade pip
python3 -m pip install bumble pytest pytest-asyncio
```

### Run project
```bash
bash run.sh
```

### Troubleshoot - if missing, install bt stick (TP-Link UB500) fw
```bash
bumble-rtk-fw-download --source linux-kernel
```
