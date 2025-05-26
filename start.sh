#!/bin/bash

cd web
python3 -u server.py &

cd /
python3 -u main.py
