# How to use metrics system

## What is that?

Tha dashboard for metrics is a development feature that allows the developer to
get some metrics from the Facelooker process execution to view how the face
recognition is working and help to find bugs.

## How to use it?

To run the metrics dashboard, you must access the root folder for this project,
open 3 different terminal sessions and **run these commands in order**:

1. Section 1:
```bash
source venv/bin/activate
python facelooker/metrics/ipc_server.py
```

2. Section 2:
```bash
source venv/bin/activate
python facelooker/metrics/dashboard.py
```

3. Section 3:
```bash
source venv/bin/activate
python example.py
```

With all these scripts running, you get the results from the dashboard at realtime.